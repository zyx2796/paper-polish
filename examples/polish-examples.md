# 润色示例（标注为示例，非正式案例）

> 以下每一组均为**示意**，用于说明输出格式与最小编辑原则，不冒充正式评测案例结果。

## 示例 1：语法硬错误（type=grammar）

- 原文：`The results of the experiment suggests that the method are effective.`
- 改文：`The results of the experiment suggest that the method is effective.`
- 类型：grammar
- 理由：主谓一致（results→suggest；method→is），未改动任何实义词与数值。

## 示例 2：限定强度守恒（type=register，未越级）

- 原文：`The data may indicate a trend toward improvement.`
- 改文：`The data may indicate a trend toward improvement.`
- 类型：no-change
- 理由：句子无语法错误且 `may` 为等级 2 限定词，改写会改变主张强度，故保留。

## 示例 3：口语化修正（type=register）

- 原文：`This is a really important finding.`
- 改文：`This finding is important.`
- 类型：register
- 理由：删除口语强化词 `really`，保持中性学术语气；未改变"重要"这一评价。

## 示例 4：术语统一（type=terminology）

- 原文：`The model was trained using stochastic gradient descent. The SGD optimizer converged quickly.`
- 改文（第二句）：`The SGD optimizer converged quickly.`（无改动，但术语表登记 SGD）
- 术语表：`term=SGD, final=SGD (stochastic gradient descent), first_at=§1 ¶2, unified=true`
- 类型：terminology
- 理由：首现缩写未展开，已在首现处补全为 `stochastic gradient descent (SGD)`。

## 示例 5：数值保护（type=format）

- 原文：`The error rate was 0. 03.`
- 改文：`The error rate was 0.03.`
- 类型：format
- 理由：仅删除多余空格，未改数值。
