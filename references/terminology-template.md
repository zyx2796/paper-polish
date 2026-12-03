# 术语表字段说明与样例（Terminology Table）

## 字段

| 字段 | 含义 | 必填 |
|---|---|---|
| `term` | 术语（或缩写/同义表达）原文 | 是 |
| `final` | 最终统一写法 | 是 |
| `first_at` | 首次出现位置（段号/句号） | 是 |
| `unified` | 是否已全篇统一（true/false） | 是 |
| `note` | 冲突或特例说明 | 否 |

## 抽取规则

1. 领域术语：出现 ≥2 次，或虽 1 次但属关键概念（标题/摘要/结论中）。
2. 缩写：首现展开形式与缩写并存时，登记 `final = 缩写 (全称)`；后续只用缩写。
3. 同义混用（如 `efficiency` 与 `performance` 指同一量）：登记为一行，`final` 取原文多数派，`note` 说明"原文混用，已按多数统一"。
4. 大小写/连字符：`state-of-the-art` 与 `state of the art` 若混用，统一为一种并记录。

## 样例（仅示意，非正式案例）

```json
[
  {"term": "state of the art", "final": "state-of-the-art", "first_at": "§1 ¶1", "unified": true,
   "note": "原文 3 处连字符、2 处空格，按多数统一为连字符"},
  {"term": "thermal enhancement factor (TEF)", "final": "TEF (thermal enhancement factor)", "first_at": "§1 ¶2", "unified": true},
  {"term": "performance / efficiency", "final": "efficiency", "first_at": "§2 ¶1", "unified": false,
   "note": "原文混用，需人工确认二者是否同一量纲"}
]
```

## 注意事项

- 术语表是"冻结"结果：后续所有改动必须回查本表，不得新造译名/写法。
- 若原文术语本就不一致，**不擅自判断哪个对**，以多数派为准并在 `uncertainties` 提示人工确认。
