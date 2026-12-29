# 安装验证记录

在 macOS 的独立临时目录中，从提交文件副本安装 Python 依赖、构建插件并使用单独的 DSH_HOME 配置 Harness。

| 项目 | 结果 |
|---|---|
| Node.js 24.22.3、Harness CLI 0.3.0-rc.4、pnpm 11.25.0 | 版本命令成功 |
| Python 虚拟环境与可编辑安装 | 成功 |
| npm ci、插件构建与 smoke 测试 | 成功 |
| 新建 profile、安装本地插件 | 成功 |
| dump-config | 包含 dsh-repropilot |
| Harness Web 启动 | 成功，监听本机地址 |
| 案例脚本与页面生成 | 成功，数值对照通过 |

此轮验证覆盖安装和启动。真实模型调用另见 [管理学调用记录](management-workflow.json)。尚未在其他操作系统或全新物理机器上验证。
