# 管理学案例 · 企业投资回归结果核对

## 研究问题

企业的市场价值和资本存量与年度投资有怎样的关系？本案例选取通用汽车的年度数据，复算 Kleiber 与 Zeileis 在 The Grunfeld Data at 50 中报告的部分回归结果。

## 数据与设定

数据来自 statsmodels 0.14.5 的 Grunfeld 公开数据版本，包含 11 家企业的 220 个年度观测。选择通用汽车 1935–1954 年的 20 个观测。以总投资为因变量，市场价值与资本存量为解释变量，使用含截距的普通最小二乘回归。金额以 1947 年价格计，单位为百万美元。

## 结果

| 指标 | 论文报告的重算值 | 本次计算 |
|---|---:|---:|
| 市场价值系数 | 0.119 | 0.119281 |
| 资本存量系数 | 0.371 | 0.371445 |
| R² | 0.921 | 0.921354 |

论文数值保留三位小数。三项绝对差均小于 0.0005。结果支持这组数据和模型能够复算论文报告的这部分数值。系数描述关联，因果解释需要额外的研究设计。

注意：上表的「论文重算值」是 Kleiber 与 Zeileis 自己重算的 GM 结果（0.119 / 0.371 / 0.921），不是 Grunfeld (1958) 原始论文报告的值（0.116 / 0.400 / 0.919）。它与本次估计的差异超出舍入范围，论文把它归为数据差异。详见 [诊断报告](management-diagnosis.md) 与 [诊断证据](management-diagnosis.json)。

## 产品演示

在 Harness 中调用 repropilot，先使用 inspect_panel 检查 examples/management_case/grunfeld.csv，再使用 inspect_regression 读取 outputs/management-evidence.json。让模型解释变量、样本范围、系数差异和证据来源。

## 复现步骤

在项目根目录运行

~~~bash
python3 examples/management_case/analyze.py
python3 examples/management_case/render.py
~~~

脚本使用 Python 标准库。生成的证据和页面分别见 [证据 JSON](management-evidence.json) 与 [案例页面](management-case.html)。

## 来源

- [Kleiber 与 Zeileis，The Grunfeld Data at 50](https://www.zeileis.org/papers/Kleiber%2BZeileis-2010.pdf)，2010 年，第 3 节，印刷页 8。
- [论文 DOI](https://doi.org/10.1111/j.1468-0475.2010.00513.x)
- [statsmodels 数据说明](https://www.statsmodels.org/stable/datasets/generated/grunfeld.html)
- [固定版本的数据文件](https://github.com/statsmodels/statsmodels/blob/v0.14.5/statsmodels/datasets/grunfeld/grunfeld.csv)

## 适用范围

论文讨论了数据版本差异。本案例使用 statsmodels 的 11 家企业版本，对照论文作者重算的通用汽车系数与 R²。样本选择和舍入会影响数值对照。完整论文包含其他企业和研究的复现讨论。

## Harness 演示记录

真实 DeepSeek 通过 Harness 调用了 inspect_panel 和 inspect_regression，两项工具均成功返回。记录见 [management-workflow.json](management-workflow.json)。

在 Harness 中可输入以下问题。

> 请用 ReproPilot 检查 examples/management_case/grunfeld.csv 的企业面板数据，再读取 outputs/management-evidence.json。解释通用汽车回归的变量、样本范围、与论文报告值的差异，并列出证据来源。
