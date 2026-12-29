# ReproPilot 诊断：企业投资回归与论文数值的差异

日期：2026-12-29 · 案例：通用汽车（General Motors）年度投资回归
参考论文：Kleiber & Zeileis (2010), *The Grunfeld Data at 50*, §3 "Replication", 第 8 页
（DOI: 10.1111/j.1468-0475.2010.00513.x）

## 结论（先看这一段）

1. **数据与模型没有问题。** ReproPilot `inspect_panel` 检查 `examples/management_case/grunfeld.csv`：
   220 行、11 家企业、1935–1954 年、`duplicate_firm_years = 0`、`nonfinite_values = 0`。
   取 General Motors 的 20 个年度观测（1935–1954），以 `invest` 为因变量，对 `value`、`capital` 做含截距 OLS：

   `invest = −149.782453 + 0.119280833·value + 0.371444807·capital`，R² = 0.921354021。

2. **和论文作者的"重算值"比：差异只是三位小数的舍入。**
   论文第 8 页给出 0.119 / 0.371 / 0.921；本次结果的绝对差为
   0.000281 / 0.000445 / 0.000354，全部 < 0.0005（三位小数舍入的半单位）。
   ReproPilot `compare_results` 三项均 `pass`。把本次估计四舍五入到三位小数，正好是
   0.119 / 0.371 / 0.921。**这不是实质差异。**

3. **和论文同一页引用的 Grunfeld (1958) 原始报告值比：对不上，而且不是舍入能解释的。**
   原始报告值是 value = 0.116、capital = 0.4（论文按 0.400 理解）、R² = 0.919。
   绝对差 0.003281 / 0.028555 / 0.002354，分别是 0.0005 容差的
   6.6 倍 / 57.1 倍 / 4.7 倍；`compare_results` 三项均 `fail`。
   论文自己的判断是：这不是数值计算问题，而更可能是 Grunfeld 当年使用的 GM 数据与论文所附数据
   不同（"wrong inputs or unacknowledged data revisions"），具体原因已不可考
   （"probably lost to antiquity"）。

4. **所以 `management-evidence.json` 的 `status: pass` 有一个参照系。**
   它的 `comparison.*.reference` 是论文作者的**重算值**（0.119 / 0.371 / 0.921），
   不是 Grunfeld 的**原始报告值**（0.116 / 0.400 / 0.919）。
   `pass` 只说明"这份 statsmodels Grunfeld 数据 + 这个 GM OLS 设定能复算出作者的重算值"，
   不能读成"复现了 Grunfeld 原始论文的数字"。原始 GM 数字的差异是论文明确记载、未能解释的
   数据版本问题。

## 数值对照

### 对照 A：论文作者的重算值（`management-evidence.json` 采用的参照）

| 指标 | 本次估计 | 论文重算值 | 绝对差 | 容差 0.0005 | 状态 |
|---|---:|---:|---:|---:|:---:|
| 市场价值系数 value | 0.119280833 | 0.119 | 0.000280833 | 通过 | pass |
| 资本存量系数 capital | 0.371444807 | 0.371 | 0.000444807 | 通过 | pass |
| R² | 0.921354021 | 0.921 | 0.000354021 | 通过 | pass |

`compare_results(reference={value:0.119, capital:0.371, r_squared:0.921}, atol=0.0005)` → 三项 pass。
（相对差：+0.236% / +0.120% / +0.038%。）

### 对照 B：Grunfeld (1958) 的原始报告值（论文第 8 页引用）

| 指标 | 本次估计 | Grunfeld 原始值 | 绝对差 | 相对差 | 相当于容差的 | 状态 |
|---|---:|---:|---:|---:|---:|:---:|
| 市场价值系数 value | 0.119280833 | 0.116 | 0.003280833 | +2.83% | 6.6× | fail |
| 资本存量系数 capital | 0.371444807 | 0.400 | 0.028555193 | −7.14% | 57.1× | fail |
| R² | 0.921354021 | 0.919 | 0.002354021 | +0.26% | 4.7× | fail |

`compare_results(reference={value:0.116, capital:0.400, r_squared:0.919}, atol=0.0005)` → 三项 fail。
这三个差值远超三位小数舍入能解释的范围（最大 0.0005）。注意论文原文把 capital 的
"0.4" 视作 "0.400"，因为 Grunfeld 其余数字都保留三位小数。

## 论文如何解释这个差异（原文证据）

论文第 8 页（`inspect_paper` 返回，`page=8, offset=0`；引文连字已规范化为普通拉丁字母）：

> "the only problem is General Motors, for which the coefficients on capital and value are
> given as 0.4 and 0.116 (we take the former to mean 0.400 as all other values are rounded
> to three digits by Grunfeld), whereas our computations suggest 0.371 and 0.119. Also,
> Grunfeld's R2 is 0.919 while we obtain 0.921."

> "In view of the excellent agreement of all other estimates numerical problems are unlikely.
> Instead, the following observation suggests that the problem is more severe."

> "there are differences in the data, be they wrong inputs or unacknowledged data revisions.
> The explanation for these remaining discrepancies is probably lost to antiquity."

论文第 9 页（`page=9`）进一步用 GM 参与的六企业加总回归不可复现作为旁证：

> "Griliches and Wallace (1965) reproduce Grunfeld's estimates for six firms, they also add
> an aggregate relation based on these six firms. This aggregate relation is again not
> reproducible, since their subset includes GM this would seem to support our hypothesis
> that, for this corporation, Grunfeld used data that differed from those given in his thesis."

据此可以把"差异"分三层，不要混在一起：

| 差异来源 | 量级 | 判断 |
|---|---:|---|
| 本次估计 vs 作者重算值 | ≤ 0.000445 | 三位小数舍入，属正常 |
| 本次估计 vs Grunfeld 原始 GM 值 | 0.0024–0.0286 | 不是舍入；论文判为数据版本不同，原因不明 |
| 其它企业 / 全文其它结果 | 未复算 | 本案例只覆盖 GM 的这一个 OLS，不外推 |

## 证据链（ReproPilot 工具返回）

| 证据 | 工具与输入 | 证据 ID | SHA-256 |
|---|---|---|---|
| 面板数据 | `inspect_panel` → `examples/management_case/grunfeld.csv` | `ff67d8e184c13718642268b14ba6a0ddf9866b4519aed030ba062b5cb2b77f1c` | `6f6ca138e645eeee6ff3e54fe5b9b498f7ddb5c484237d2a8489c524b3c94098` |
| 回归证据 JSON | `inspect_regression` → `outputs/management-evidence.json` | `6dfccb3d4f1f5914e4f287b4be36f90445f0fe0ab50b5b59587ba023d1720f7a` | `93bde43bfd7dc52e8f67214a6a516750b675490f05f99c88c73df24f45636634` |
| 论文第 8 页 | `inspect_paper` → `work/management/grunfeld-data-at-50.pdf` page=8, chars=3000 | `d0a1fe3c66fb2cfa02d29c9f63749e0a52778306d9797b2fe79b59b8afa964f8` | `e5c4a6f68ff3fd260b8a32b7e4584c411ecdf4709b065d8a7fe7e1d172ec35b1`（整份 PDF） |
| 论文第 9 页 | `inspect_paper` page=9 | `fe6292ffb4b45d01757a089e63aa0b337f1b263513b34e832d3df83b93d3e23b` | 同上 |

对照 A（作者重算值，atol=0.0005，pass）的 `comparison` 证据 ID：
`56ead19d363cdfe11ab09b27fbf25143e37afbff36f2dd7d69a5dbdb53df1a22`（value）、
`fb1e05f4809fd13ff9fed185ae88d107559b7cbda7c0f873d502c8f689b16d43`（capital）、
`43d1ba8a1654f0dee3b8c2bf9fece32f8d8cb666d4d35f5b35079e3ea61a54f8`（r_squared）。

对照 B（Grunfeld 原始值，atol=0.0005，fail）的 `comparison` 证据 ID：
`9946baf0ac4effca2792867bb283bf982aa37c0d078f00588faa2fe7276e754c`（value）、
`ac7dfb5b096d0627328a2d6ccb687e5c87aada06af69e55e5859a919e6fed80a`（capital）、
`5a07ba7ebd5478d42519e76e0a643f6b1a6259dc78a0a2d27b9fd03255527f39`（r_squared）。

其它核查：

- `inspect_repo(examples/management_case)`：`analyze.py` SHA-256
  `523ab7411fccc395241018eb74504e5c4feeb4e3a921d15f24efae821f616c27`，
  与 `management-evidence.json` 的 `script_sha256` 相同；`render.py` SHA-256
  `7a2c051461878e44e590acb927bf72ef0b4a40211dc54b795baf0f9e20aca452`；
  repo snapshot `78ee24fa7857b22bbe11e8852b68bda0faa9ee2ca0c7b912ff5e52af6c0f454f`。
- 数据来源核验：`examples/management_case/grunfeld.csv` 与 statsmodels v0.14.5
  上游 `statsmodels/datasets/grunfeld/grunfeld.csv` 逐字节相同（同一 SHA-256）。
- 独立复核：statsmodels 0.14.5 的 OLS 给出相同系数
  （const −149.7825，value 0.1193，capital 0.3714，R² 0.9214；value SE 0.0258、p≈0.00025，
  capital SE 0.0371、p≈1.5e−8，N=20）。这是辅助核对，不是 ReproPilot 证据。
- `check_env` 只给出宿主观测（Python 3.13.5、macOS、docker_cli 可用），`status: unknown`，
  按 ReproPilot 语义它不是复现结论。

## 边界

- `compare_results` 只管数值，不管协议；ReproPilot 自带警告：
  "Confirm dataset, split, seed, units and evaluation protocol before claiming reproduction."
  本案例已核对：同一份数据（哈希一致）、同一子样本（GM 1935–1954，20 个观测）、
  同一模型（含截距 OLS）、同一变量单位（1947 年价百万美元）。
- 只核对了 GM 的 3 个数值（两个斜率 + R²）；论文其余企业、其它模型与结论未复算。
- 系数是样本内条件关联，不能作因果解读。
- 论文记录了 Grunfeld 数据多个流传版本的转写错误（涉及 US、AR）；本案例使用的是
  statsmodels 0.14.5 的 11 企业完整版本。数据版本本身就是该论文的核心议题。
- "原始 GM 数值为何不同"没有可验证的答案；论文亦只给出数据差异的假设，并称原因失传。
