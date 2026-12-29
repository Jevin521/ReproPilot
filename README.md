# ReproPilot

面向管理学实证研究的 DeepSeek Harness 插件原型。检查企业面板数据，核对回归结果，并保留数据与论文来源。

## 先看案例

- [企业投资回归诊断](outputs/management-diagnosis.md) · [案例说明](outputs/management-case.md)
- [案例页面](outputs/management-case.html)（下载后用浏览器打开）
- [真实 Harness 调用记录](outputs/management-workflow.json)
- [产品需求文档](ReproPilot-PRD.md) · [一页产品说明](product-brief.md)

案例使用 Grunfeld 数据中的通用汽车样本。随附脚本计算 OLS，插件检查数据并读取回归报告，模型解释结果。当前覆盖选定的回归数值。

## 本地运行案例

需要 Python 3.11+。在仓库根目录运行

```bash
python3 examples/management_case/analyze.py
python3 examples/management_case/render.py
```

案例脚本使用 Python 标准库。结果写入 `outputs/`。

## 安装 Harness 插件

需要 Python 3.11+、Node.js（^24.22.3 或 >=26.13.1）、npm 和 pnpm。以下使用本项目验证时的 Harness CLI 0.3.0-rc.4。Harness 处于开发预览期，升级可能不兼容。

先安装 CLI 和 pnpm，在仓库根目录运行

```bash
npm install -g pnpm@11.25.0 @deepseek-ai/dsh@0.3.0-rc.4
dsh --version
pnpm --version
```

然后构建插件并安装到独立 profile

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ./python
npm --prefix packages/harness-plugin ci
npm --prefix packages/harness-plugin run build
npm --prefix packages/harness-plugin test
dsh --profile repropilot-submission --from-default-profile web --dump-config > /dev/null
dsh plugin --profile repropilot-submission add "$PWD/packages/harness-plugin"
dsh --profile repropilot-submission --dump-config
export REPROPILOT_PYTHON="$PWD/.venv/bin/python"
dsh --profile repropilot-submission
```

初始化会重置同名自定义 profile。已有同名配置时，请将命令中的 profile 名称统一换成新名称。上述命令适用于 macOS 和 Linux。Windows 用户可使用虚拟环境中的 `Scripts/python.exe` 并设置对应环境变量。

Web 界面默认地址为 http://127.0.0.1:3080 。使用真实模型需自行配置 DeepSeek API Key。请在本机设置 `DEEPSEEK_API_KEY`，并在 Harness 中选择对应模型。不要将密钥写入仓库。

在 Harness 对话中输入

> 请用 ReproPilot 检查 examples/management_case/grunfeld.csv，再读取 outputs/management-evidence.json，解释通用汽车的回归结果和论文数值差异，并列出证据来源。

[安装验证记录](outputs/install-validation.md)包含本次独立目录验证的版本和步骤。

## 验证范围

- [管理学模型调用](outputs/management-workflow.json)记录了真实 DeepSeek 经 Harness 调用面板检查和回归报告读取。
- [健康检查](outputs/real-model-validation.json)记录了单独的模型工具调用。
- [Docker 验证](outputs/docker-validation.json)与 [容器结果](outputs/container-case.json)来自独立 Iris 示例，覆盖可信本地脚本的正常退出和超时。
- 完整论文自动复现及同学试用反馈尚未完成。外部代码执行需要用户在独立终端审阅并授权具体计划。

## 官方参考

- [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness)
- [插件工具开发](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/user/develop/basic/tool.md)
- [插件打包与安装](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/user/develop/basic/publish.md)
