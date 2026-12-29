# ReproPilot 管理学案例提交包

## 快速查看

打开 `outputs/management-case.html` 查看案例页面。案例说明与证据位于同一目录。建议先阅读 `product-brief.md`。

## 重新生成案例

在解压后的项目根目录运行

```bash
python3 examples/management_case/analyze.py
python3 examples/management_case/render.py
```

脚本使用 Python 标准库。数据来自 statsmodels 0.14.5 的公开 Grunfeld 数据集。

## 安装 Harness 插件

准备 Python 3.11+、Node.js 和 pnpm。所用 Harness CLI 版本为 0.3.0-rc.4，Node 需满足其版本要求（^24.22.3 或 >=26.13.1）。安装 Harness CLI 后，在项目根目录运行

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ./python
npm --prefix packages/harness-plugin ci
npm --prefix packages/harness-plugin run build
dsh --profile repropilot-submission --from-default-profile web --dump-config > /dev/null
dsh plugin --profile repropilot-submission add "$PWD/packages/harness-plugin"
export REPROPILOT_PYTHON="$PWD/.venv/bin/python"
dsh --profile repropilot-submission
```

初始化会重置同名自定义 profile，已有同名配置时请换一个名称。使用真实模型需在启动终端设置自己的 DEEPSEEK_API_KEY。密钥由使用者自行配置。

在 Harness 中输入

> 请用 ReproPilot 检查 examples/management_case/grunfeld.csv，再读取 outputs/management-evidence.json，解释通用汽车的回归结果和论文数值差异。

## 已验证范围

真实 DeepSeek 通过 Harness 调用了企业面板数据检查与回归报告读取工具。记录见 outputs/management-workflow.json。回归由随附脚本计算，参考值来自论文第 3 节第 8 页。此案例覆盖通用汽车的部分结果。完整研究复现和同学试用反馈仍待补充。

Docker 验证记录来自独立 Iris 演示，见 outputs/docker-validation.json 和 outputs/container-case.json。容器执行需用户审阅并授权具体计划。
