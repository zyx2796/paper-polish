# paper-polish · 学术语言润色 Skill（阅读写作02）

围绕真实学术文本开发的可被 Agent 调用的 Skill。核心纪律：**改得对、说得像、没改坏、讲得清**——最小编辑 + 逐句留痕 + 术语冻结 + 限定强度守恒 + **确定性核验**。

## 用途

- 润色期刊论文、学位论文、基金申请书、英文摘要、审稿回复。
- 最小编辑 + 逐句留痕 + 术语冻结 + 限定强度守恒，不整段重写、不改变作者主张。
- 中英双语支持（强度词表、量词/限定词、引用/图表指向双语覆盖）。

## 与基础 Agent 的差异（确定性工程保障）

| 评分关注 | 本 Skill 的机制 |
|-|-|
| 讲得清（逐句留痕） | `edits[]` 强制逐句覆盖：未改动的句子也必须有 `type: no-change` 条目，否则 `verify_edits.py` 报 `coverage_gap` 警告——"没改坏"可被机器证明 |
| 没改坏（语义守恒） | `src/verify_edits.py` 六类硬错误机器拦截：数值被改（`number_altered`）、引用/图表指向被改（`reference_altered`）、公式被改（`math_altered`）、主张强度升级（`hedge_upgrade`，双语 5 级词表判定）、改动原文句不逐字（`edit_quote_mismatch`）、改文未出现在输出（`revised_not_in_output`） |
| 术语全篇统一 | 术语冻结表 + `term_table_missing` 检查（final 写法必须出现在润色全文）；量词/限定词变化（`quantifier_shift`）列为警告待人工确认 |
| 改得对/说得像 | 六类受控修改标签（grammar/usage/register/terminology/clarity/format）+ references/ 语域速查与强度表 |

## 调用方式

加载 Skill 后，Agent 按 SKILL.md 七步流程：读输入分类 → 术语抽取冻结 → 分句最小编辑 → 限定强度守恒 → 回读校验 → **运行 `src/verify_edits.py` 确定性核验** → 输出 result.json。

```bash
# 核验（对 result.json 草稿跑机器检查，硬错误非零退出）
python3 src/verify_edits.py original.txt result.json --out qa_report.json --strict
# 自检（文件盘点 + frontmatter 校验）
python3 src/reproduce.py
```

## 输出契约

`/app/output/result.json` 必含：`case_id`、`register`、`language`、`status`、`status_reason`、`polished_text`、`edits[]`（location/original/revised/type/reason）、`terminology[]`、`hedge_changes[]`、`uncertainties`。

## 核验器实测（zyx2796 复算记录，2026-12-03）

对同一源文（英文 8 句学术段落 + 中文 4 句段落）构造 9 组对抗草稿，`verify_edits.py` 全部按设计判定：

| 对抗场景 | 判定 | 检查项 |
|-|-|-|
| `suggests…can` → `demonstrates`（强度 3→5） | ❌ 硬错误 | hedge_upgrade |
| `37.5%` → `39.5%` | ❌ 硬错误 | number_altered |
| `[12]` → `[13]` | ❌ 硬错误 | reference_altered + number_altered |
| 改文句未出现在润色全文 | ❌ 硬错误 | revised_not_in_output |
| 漏掉一句 edit 条目 | ⚠️ 警告 | coverage_gap |
| `these models` → `some models`（量词收窄） | ⚠️ 警告 | quantifier_shift |
| 公式 `\lambda_1 = 0.01` → `0.1` | ❌ 硬错误 | math_altered |
| `status: partial` 无 status_reason | ❌ 硬错误 | contract_missing |
| 诚实最小润色（仅改搭配，其余 no-change） | ✅ 通过 | — |
| 中文「提示/可能」→「证明/必然」 | ❌ 硬错误 | hedge_upgrade（双语词表） |

## 依赖

- 无强制第三方依赖（核验器与自检均为纯标准库）。
- `environment/resources.yaml` 有完整声明。

## 限制

- 本 Skill 只做语言层编辑，不做研究内容判断；"这句话是否科学正确"交给用户。
- 强度词表是启发式判定（覆盖常见学术 hedge 标记），边界情形以人工复核为准。
