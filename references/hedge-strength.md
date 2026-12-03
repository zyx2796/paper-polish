# 限定词 / 程度词强度分级与守恒规则（Hedge Strength Conservation）

本表是「没改坏」检查的判定依据。润色时，改后句子的主张强度**不得高于**原文（除非有明确的外部证据并记入 `hedge_changes`），也不得无故降低（降低同样是改变主张，需记录）。

## 强度分级（1 最弱 → 5 最强）

### 等级 5 · 强断言（fact / proof）
- 中文：证明、证实、必然、恒为、总是、确定、不可能
- English：prove, demonstrate, establish, necessarily, always, is (unqualified), cannot, impossible

### 等级 4 · 较强（evidence-based claim）
- 中文：表明、显示、显著、强烈支持、一致地
- English：show, indicate, reveal, significantly, strongly support, consistently

### 等级 3 · 中等（tentative / associative）
- 中文：提示、支持、与……相关、倾向于、一般认为
- English：suggest, support, is associated/correlated with, tend to, is generally thought

### 等级 2 · 较弱（possibility）
- 中文：可能、似乎、或许、大概、在某些条件下
- English：may, might, could, appear, seem, plausibly, under certain conditions

### 等级 1 · 最弱（open / unknown）
- 中文：尚不清楚、有待研究、初步、需要进一步验证、目前尚无定论
- English：remains unclear, warrants further study, preliminary, has not been established, is not yet known

## 守恒规则（逐条执行）

1. **相关 ≠ 因果**：`associated with / correlated with / linked to` 不得改为 `causes / leads to / is responsible for`。反向（因果→相关）也需记录。
2. **升级禁止**：`suggest` → `demonstrate`、`may` → `will`、`possible` → `confirmed` 一律禁止，除非该改动的唯一来源是原文中本已存在的更强表述（此时在 reason 中引用原句）。
3. **降级需记录**：`demonstrate` → `suggest` 等弱化改动必须记入 `hedge_changes` 并说明理由（如原文数据只支持相关、且作者已在别处弱化）。
4. **否定范围**：`not all / few / rarely / only if / unless / except` 的否定范围必须等价保留；"A not caused by B" 不得改成 "B causes A"。
5. **量词**：`some / most / all / a subset of / at least / up to` 必须保留原量级，不得扩大或缩小。
6. **条件与限定**：`under X`、`in vitro`、`for n = 3`、`assuming Y` 等限定条件必须保留。
7. **数值与单位**：数字、单位、显著性（`p < 0.05`、置信区间）**一字不改**；格式修正须在 reason 写明"仅格式，未改数值"。
8. **引用与图表**：`[12]`、`(Smith, 2020)`、`Fig. 2`、`Table 1`、`图 3` 指向不可变。

## 判定冲突时的优先级

数值/引用/图表 > 否定与量词 > 因果方向 > 强度等级 > 措辞风格。
即：任何"让文本更漂亮"的改动，一旦与左侧更高优先级对象冲突，一律放弃该改动。
