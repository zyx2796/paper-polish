---
name: weekly-skill
description: >-
  Use when the user asks to polish, edit, revise, or improve academic text in
  English or Chinese — journal manuscripts, theses, grant proposals, abstracts,
  or referee responses. Produces a minimal-edit revision with a sentence-level
  change log (原文/改文/修改类型/理由), a frozen terminology table, and an
  explicit hedge-strength conservation check, instead of a silent full rewrite.
  Do NOT use for content questions, translation as the primary goal, or
  requests to generate new findings from scratch.
---

# 学术语言润色（Academic Language Polishing）

本 Skill 的目标是**在不动作者主张的前提下**，把学术文本改得「改得对、说得像、没改坏、讲得清」。核心纪律是**最小编辑 + 逐句留痕 + 语义守恒**：只改需要改的地方，每一处改动都要能被第三方复核。

## 何时使用 / 何时不用

**使用**：润色、改写、审校、修改语法/句式/术语/语气；目标产物是"润色后的完整文本 + 修改说明"。

**不用**：纯内容问答、整篇翻译（那是翻译 Skill 的职责）、从零生成新的研究发现。若输入是"翻译 + 润色"混合任务，先翻译再进入本流程，并在修改记录中区分两类操作。

## 强制流程（按顺序执行，不可跳过）

### 第 0 步：读输入与分类
先识别并显式记录（写进输出）：
1. **体裁/文体**（register）：期刊论文 / 学位论文 / 基金申请书 / 审稿回复 / 英文摘要 / 会议论文 之一，未知则标注"目标文体不明"。
2. **语言方向**：英文润色、中文润色、或中英双语对照润色。
3. **输入形态**：纯文本 / Markdown / LaTeX 源码 / 混排。识别公式（`$...$`、`$$...$$`、`\begin{...}`）、引用编号（`[12]`、`(Smith, 2020)`）、图表指向（Fig. 1、Table 2、图 1）和参考文献块，这些是**保护对象**。

### 第 1 步：抽取并冻结术语表
通读全文，抽取并登记：
- 领域术语（含首次出现形式）
- 缩写与全称（首现是否已展开）
- 大小写与连字符写法（如 `state-of-the-art` vs `state of the art`）
- 同一概念的同义表达（如 "efficiency / performance / effectiveness" 是否指向同一量）

输出一份**术语表**：`术语 | 最终统一写法 | 首现位置 | 是否已统一`。后续所有改动都必须引用这张表；发现原文术语不一致时，以**原文主体用法的多数派**为准，并在术语表里标注"已按多数用法统一，原第 N 段另有 `X`"。

### 第 2 步：分句最小编辑（第一通道：改写）
**逐句**处理，不是逐段重写。对每个句子：
- 无语法/搭配/语气错误 → 标记 `无改动`，原样保留。
- 有硬错误 → 只改错误处，保留句子其余部分的措辞与信息结构。
- 修改类型只能从下表选一个（可并列）：`grammar`（语法/句法）、`usage`（用词/搭配）、`register`（语气/语域）、`terminology`（术语统一）、`clarity`（长句切分/冗余）、`format`（标点/格式）。

**禁止**：把"能读懂"的句子为了"更地道"而整体重写；禁止把被动改主动、把名词化改动词化等风格性改动当作错误处理——除非它确实造成歧义或违反目标语域。

### 第 3 步：限定强度守恒检查（第二通道：审校）
对**每一句被改过的句子**，执行一次"强度守恒"检查。按下面的强度等级表判断原文主张的强度，并确认改后未越级：

| 等级 | 中文典型词 | English typical markers |
|---|---|---|
| 5 强断言 | 证明、证实、必然、总是 | prove, demonstrate, always, necessarily, is |
| 4 较强 | 表明、显著、强烈支持 | show, indicate, significantly, strongly suggest |
| 3 中等 | 提示、支持、相关于 | suggest, support, is associated/correlated with |
| 2 较弱 | 可能、似乎、或许 | may, might, could, appears, seems |
| 1 最弱 | 尚不清楚、有待研究、初步 | remains unclear, warrants further study, preliminary |

规则：
- **相关性 ≠ 因果性**：原文用 `associated with` 不得改成 `causes/leads to`；原文 `suggest` 不得升级为 `demonstrate`。
- 否定范围、条件句（`only if`、`unless`、`under X`）、量词（`some/all/most`）必须原样保留或等价表达。
- 数据、单位、数值、显著性水平（`p < 0.05`）、引用编号、图表编号**一字不改**；若为修正格式而必须动，必须在理由中写"仅格式，未改数值"。
- 若某处修改改变了主张强度（哪怕合理），必须记入 `hedge_changes` 并说明理由，否则视为违规。

### 第 4 步：回读校验
把改后全文**通读一遍**（可对关键句做一次反向核对：改后句是否还表达原文那句话的全部约束条件）。重点核对：术语是否与第 1 步术语表一致、公式是否完整、引用是否对上、段落顺序是否未变。

### 第 5 步：运行确定性核验（verify_edits.py）
写入 result.json 之前，先运行确定性核验脚本对草稿做机器检查：
```bash
python3 "$SKILL_DIR/src/verify_edits.py" original.txt /app/output/result.json --out /app/work/qa_report.json --strict
```
脚本核验六类硬错误：`edit_quote_mismatch`（改动说明的原文句不是源文逐字句）、`revised_not_in_output`（改文不在润色全文中）、`number_altered`（数值被改且 reason 未声明"仅格式"）、`reference_altered`（引用编号/图表指向被改）、`math_altered`（公式内容被改）、`hedge_upgrade`（主张强度被升级）。并输出四类警告：`coverage_gap`（源文句子缺少对应 edit 条目——必须为未改句子补 `type: no-change` 条目）、`hedge_change_unrecorded` / `hedge_downgrade`（强度变化未记录）、`quantifier_shift`（量词/限定词变化）、`term_table_missing`（术语表 final 写法未在输出出现）。
若 `all_passed` 为 `false`，按 `errors[]` 逐条修复并重跑至通过；警告逐条核对后在 `uncertainties` 里写明处置（保留/修正/请人工确认）。

### 第 6 步：按输出契约产出结果
严格按下方 `result.json` 契约输出。**每一步都先写运行状态，再写结果**；允许部分完成，但要标明已完成到哪一步、哪一步受阻。

## 输出契约（result.json）

每个案例输出一个 `result.json`，字段如下（缺一不可）：

```json
{
  "case_id": "<原始 case_id，原样回填>",
  "register": "<journal|thesis|grant|referee-response|abstract|conference|unknown>",
  "language": "<en|zh|bilingual>",
  "status": "<success|partial|unable>",
  "status_reason": "<简短说明，unable/partial 时必填>",
  "polished_text": "<润色后的完整文本，Markdown/LaTeX 结构保持>",
  "edits": [
    {
      "location": "<段号或句号定位，如 §3 ¶2 sent.4>",
      "original": "<原文原句>",
      "revised": "<改后句子；无改动则同 original>",
      "type": "<grammar|usage|register|terminology|clarity|format|no-change>",
      "reason": "<为什么改，一句话>"
    }
  ],
  "terminology": [
    {"term": "<术语>", "final": "<最终写法>", "first_at": "<首现位置>", "unified": true}
  ],
  "hedge_changes": [
    {"location": "<定位>", "from_level": 3, "to_level": 3, "note": "<若无变化此项留空数组>"}
  ],
  "uncertainties": ["<需要人工确认的事项；无则空数组>"]
}
```

**硬性要求**：
- `edits` 必须逐句覆盖全文，不能只列"改了的那几句"——没改的句子也要有 `type: no-change` 条目，否则无法证明"没改坏"。
- 每个 `edit` 必须给 `original` 与 `revised` 的**完整原句对照**，不允许只写"已润色"。
- 数值、单位、引用、公式被修改时，`reason` 里必须出现"仅格式，未改数值/未改内容"字样。

## 异常与边界处理

| 情况 | 处置 |
|---|---|
| 输入超长（约 >15000 词） | 分段处理，每段独立产出 edits，并在 status_reason 说明分段位置 |
| 编码混乱 / 乱码 | 标注 `status=unable`，定位乱码区段，不猜测改写 |
| 公式与正文混排 | 公式块原样保留，只处理外围叙述文字 |
| 术语表内部冲突 | 以多数派为准，在 `uncertainties` 里列出冲突点请人确认 |
| 目标文体不明 | 默认按"期刊论文"处理并在 register 标 `unknown`，提示可切换 |
| 材料不足（如只剩摘要） | 只处理可见部分，`uncertainties` 说明缺失 |

## 复用与维护

- 术语表每次运行后落盘到可读文本，供后续稿件复用。
- `references/hedge-strength.md` 是强度等级判定的唯一依据，修改它即全局生效。
- 本 Skill 只做语言层编辑，不做研究内容判断；遇到"这句话是否科学正确"的问题，交给用户，不擅自改结论。

详见随附资源：
- `references/hedge-strength.md` —— 限定词/程度词强度分级与守恒规则（详表）
- `references/register-guide.md` —— 五种文体的语气与语域速查
- `references/terminology-template.md` —— 术语表字段说明与样例
- `examples/polish-examples.md` —— 标注为示例的 原文→改文 对照（非正式案例）
