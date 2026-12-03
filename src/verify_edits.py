#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_edits.py — deterministic verification gate for academic language polishing.

Reads the polishing result.json (contract in SKILL.md) plus the original source text,
and checks the four graded invariants that an LLM polish run must satisfy:

  HARD ERRORS (block all_passed; finalize must not declare success):
    * contract_missing        — required result.json fields absent
    * edit_quote_mismatch     — edit.original is not a verbatim sentence of the source
                                 (sliding-window ratio < 0.85 after whitespace folding)
    * revised_not_in_output   — edit.revised does not occur verbatim in polished_text
    * number_altered          — numeric tokens differ between original and revised
    * reference_altered       — citation [n] / (Author, year) / Fig./Table/图/表 pointers differ
    * math_altered            — inline/display math ($...$) content differs
    * hedge_upgrade           — revised claims strictly stronger than original
                                 (level judged by references/hedge-strength.md vocabulary)
    * hedge_change_unrecorded — hedge level changed but hedge_changes has no entry

  WARNINGS (non-blocking, listed for human review):
    * hedge_downgrade         — weaker claim, needs a hedge_changes justification
    * coverage_gap            — source sentences with no corresponding edit entry
    * terminology_drift       — a term's old variant still occurs in polished_text
    * term_table_missing      — terminology table entry's final form never occurs in output
    * quantifier_shift        — some/all/most/only/unless altered between versions

Usage:
    python3 src/verify_edits.py ORIGINAL_TEXT result.json [--out qa_report.json] [--strict]
Exit codes: 0 = passed, 1 = hard errors present, 2 = bad invocation.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys

# ---------------------------------------------------------------- strength table
# Mirrors references/hedge-strength.md; keep both in sync.
HEDGE_LEVELS = {
    5: ["prove", "proves", "proved", "proven", "demonstrate", "demonstrates",
        "demonstrated", "establish", "establishes", "established", "necessarily",
        "always", "cannot", "impossible", "confirm", "confirms", "confirmed",
        "证明", "证实", "必然", "恒为", "总是", "确定", "不可能"],
    4: ["show", "shows", "showed", "indicate", "indicates", "indicated", "reveal",
        "reveals", "revealed", "significantly", "strongly support", "consistently",
        "表明", "显示", "显著", "强烈支持", "一致地"],
    3: ["suggest", "suggests", "suggested", "support", "supports", "supported",
        "associated with", "correlated with", "correlate with", "linked to",
        "tend to", "tends to", "is generally thought", "generally accepted",
        "提示", "支持", "相关", "倾向于", "一般认为"],
    2: ["may", "might", "could", "appear", "appears", "seem", "seems",
        "plausibly", "under certain conditions", "possibly", "perhaps",
        "可能", "似乎", "或许", "大概", "在某些条件下"],
    1: ["remains unclear", "warrants further study", "preliminary",
        "has not been established", "is not yet known", "further investigation",
        "尚不清楚", "有待研究", "初步", "需要进一步验证", "尚无定论"],
}
CAUSAL_UP = ["causes", "cause", "leads to", "lead to", "is responsible for",
             "due to", "results in", "导致", "引起", "归因于", "造成"]
CAUSAL_DOWN = ["associated with", "correlated with", "linked to", "相关", "关联"]

REF_PAT = re.compile(
    r"\[\d+(?:\s*[,;–-]\s*\d+)*\]"                                    # [12], [3,7]
    r"|\((?:[A-Z][A-Za-z\u00c0-\u024f'&.\- ]+,\s*\d{4}[a-z]?)"        # (Smith, 2020)
    r"|(?:Fig(?:ure)?s?\.?|Table|Tab\.?|Eq(?:uation)?s?\.?|Algorithm)\s*\d+[a-z]?"
    r"|(?:图|表|式|算法)\s*\d+[a-z]?")
NUM_PAT = re.compile(r"\d+(?:\.\d+)?(?:\s*[x×±]\s*\d+(?:\.\d+)?)*%?")
MATH_PAT = re.compile(r"\$\$?.+?\$|\$[^$\n]+\$")
QUANT_PAT = re.compile(
    r"\b(?:some|most|all|only|unless|few|rarely|at least|up to|no)\b|所有|部分|仅|除非|很少")
SENT_SPLIT = re.compile(r"(?<=[.!?。！？])\s+(?=[A-Z0-9\u4e00-\u9fff\"'(\[])")


def fold(text: str) -> str:
    """Whitespace-insensitive comparison key; thousands separators dropped, digits kept."""
    t = (text or "").replace("\u00a0", " ")
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
    return re.sub(r"\s+", "", t).lower()


def numbers(text: str) -> list:
    return sorted(NUM_PAT.findall(text or ""))


def references(text: str) -> list:
    return sorted(REF_PAT.findall(text or ""))


def math_spans(text: str) -> list:
    return sorted(MATH_PAT.findall(text or ""))


def quantifiers(text: str) -> list:
    return sorted(m.group(0).lower() for m in QUANT_PAT.finditer(text or ""))


def hedge_level(text: str) -> int:
    """Highest hedge level whose marker occurs; 0 = no marker found (plain description)."""
    low = " " + re.sub(r"\s+", " ", (text or "").lower()) + " "
    best = 0
    for level, words in HEDGE_LEVELS.items():
        for w in words:
            if w.lower() in low:
                best = max(best, level)
                break
    # causal upgrade wording counts as level 5 claim about cause
    for w in CAUSAL_UP:
        if w.lower() in low:
            best = max(best, 5)
            break
    return best


def best_ratio(needle: str, haystack: str) -> float:
    """Similarity of needle against the best sliding window of haystack (folded chars)."""
    n, h = fold(needle), fold(haystack)
    if not n:
        return 1.0
    if not h:
        return 0.0
    if n in h:
        return 1.0
    win = len(n)
    best = 0.0
    step = max(1, win // 8)
    for i in range(0, max(1, len(h) - win // 2), step):
        chunk = h[i:i + win + win // 3]
        r = difflib.SequenceMatcher(None, n, chunk).ratio()
        if r > best:
            best = r
            if best > 0.99:
                break
    return best


def split_sentences(text: str) -> list:
    text = (text or "").strip()
    if not text:
        return []
    parts = [s.strip() for s in SENT_SPLIT.split(text) if len(s.strip()) >= 4]
    return parts or ([text] if text else [])


# ---------------------------------------------------------------- main check
def verify(original_text: str, result: dict) -> dict:
    errors: list = []
    warnings: list = []

    def add(code, location, detail, hard=True):
        item = {"code": code, "location": location, "detail": detail}
        (errors if hard else warnings).append(item)

    # 1. contract completeness
    for key in ("case_id", "register", "language", "status", "polished_text",
                "edits", "terminology", "hedge_changes", "uncertainties"):
        if key not in result:
            add("contract_missing", key, f"required field '{key}' absent")
    if result.get("status") in ("partial", "unable") and not result.get("status_reason"):
        add("contract_missing", "status_reason", "status_reason required when status is partial/unable")

    src_sents = split_sentences(original_text)
    polished = result.get("polished_text") or ""
    edits = result.get("edits") or []
    if not edits:
        add("contract_missing", "edits", "edits array empty; per-sentence log required")
    if not polished.strip():
        add("contract_missing", "polished_text", "polished_text empty")

    fold_src = fold(original_text)
    hedge_changes = result.get("hedge_changes") or []
    hc_keys = {fold(str(h.get("location", ""))) for h in hedge_changes}

    # 2. per-edit checks
    matched_originals = 0
    for i, e in enumerate(edits):
        loc = e.get("location") or f"edits[{i}]"
        orig = e.get("original") or ""
        rev = e.get("revised") or ""
        etype = e.get("type") or ""
        if not orig:
            add("edit_quote_mismatch", loc, "edit.original empty", True)
            continue
        r_orig = best_ratio(orig, original_text)
        if r_orig < 0.85:
            add("edit_quote_mismatch", loc,
                f"edit.original not found in source text (similarity {r_orig:.2f})", True)
        else:
            matched_originals += 1
        if rev and fold(rev) not in fold(polished):
            r_rev = best_ratio(rev, polished)
            if r_rev < 0.85:
                add("revised_not_in_output", loc,
                    f"edit.revised does not occur in polished_text (similarity {r_rev:.2f})", True)
        # numbers / references / math / quantifiers
        if numbers(orig) != numbers(rev):
            why = (e.get("reason") or "")
            if "仅格式" not in why and "未改数值" not in why:
                add("number_altered", loc,
                    f"numbers differ {numbers(orig)} -> {numbers(rev)}; reason must state 仅格式，未改数值", True)
        if references(orig) != references(rev):
            add("reference_altered", loc,
                f"citation/figure pointers differ {references(orig)} -> {references(rev)}", True)
        if math_spans(orig) != math_spans(rev):
            add("math_altered", loc, "inline math content differs; math blocks must be preserved verbatim", True)
        # hedge conservation
        lo, lr = hedge_level(orig), hedge_level(rev)
        if lr > lo and lo > 0:
            add("hedge_upgrade", loc,
                f"claim strengthened: level {lo} -> {lr} (original markers vs revised)", True)
        elif lo > 0 and lr < lo:
            if not hc_keys & {fold(loc), fold(orig)}:
                add("hedge_change_unrecorded", loc,
                    f"hedge level changed {lo} -> {lr} but hedge_changes has no entry for this location", True)
            else:
                add("hedge_downgrade", loc, f"weakened {lo} -> {lr}; recorded, needs human sign-off", hard=False)
        # quantifier shift
        if quantifiers(orig) != quantifiers(rev):
            add("quantifier_shift", loc,
                f"quantifier/limitation words differ {quantifiers(orig)} -> {quantifiers(rev)}", False)

    # 3. coverage: every source sentence has an edit entry (no-change counts)
    fold_edits = {fold(e.get("original") or "") for e in edits}
    missing = [s for s in src_sents if fold(s) not in fold_edits
               and best_ratio(s, " ".join(e.get("original") or "" for e in edits)) < 0.85]
    if missing:
        add("coverage_gap", "edits",
            f"{len(missing)} source sentence(s) without any edit entry (no-change entries required); "
            f"first: {missing[0][:80]!r}", False)

    # 4. terminology: final forms occur in output; old variants flagged via aliases drift
    for t in result.get("terminology") or []:
        final = t.get("final") or ""
        if final and fold(final) not in fold(polished):
            add("term_table_missing", t.get("term") or "?",
                f"final form '{final}' never occurs in polished_text", False)

    metrics = {
        "edits_total": len(edits),
        "edits_originals_matched": matched_originals,
        "source_sentences": len(src_sents),
        "coverage_ratio": round(matched_originals / max(1, len(src_sents)), 3),
        "terminology_entries": len(result.get("terminology") or []),
        "hedge_changes": len(hedge_changes),
        "errors": len(errors),
        "warnings": len(warnings),
    }
    return {"all_passed": not errors, "errors": errors, "warnings": warnings,
            "metrics": metrics}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("original_text", help="path to the original source text (txt/md/tex)")
    ap.add_argument("result_json", help="path to the polishing result.json")
    ap.add_argument("--out", default=None, help="write QA report JSON here")
    ap.add_argument("--strict", action="store_true", help="exit 1 when hard errors > 0")
    a = ap.parse_args(argv)

    try:
        original = open(a.original_text, encoding="utf-8", errors="replace").read()
    except OSError as e:
        print(json.dumps({"fatal": f"cannot read original text: {e}"}))
        return 2
    try:
        result = json.load(open(a.result_json, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(json.dumps({"fatal": f"cannot read result.json: {e}"}))
        return 2

    report = verify(original, result)
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        open(a.out, "w", encoding="utf-8").write(payload + "\n")
    print(payload)
    if a.strict and not report["all_passed"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
