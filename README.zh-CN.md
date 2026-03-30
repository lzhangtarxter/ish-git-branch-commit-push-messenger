# Azure DevOps Ticket Git 助手

语言: [English](README.md) | 中文 | [Deutsch](README.de.md)

轻量 Flet 桌面工具，用于把 Azure DevOps Ticket 信息快速转换成常用 Git 文本，减少手工拼接。

## 功能

- 输入 `Ticket ID` 和 `Ticket 标题`
- 支持粘贴 Azure DevOps Ticket URL 自动提取 Ticket ID
- 可通过 PAT 自动读取 Ticket 标题
- 内置中文、English、Deutsch，默认跟随系统语言，也可手动切换
- 支持记住登录信息，保存最近 URL、PAT 和相关设置
- 提供“测试连接”按钮验证 Azure DevOps API 是否可访问
- 自动生成 Branch、Commit Message、Push 命令
- 所有输出支持一键复制

## Branch 规则

- 去掉特殊字符，保留中英文、数字、空格、下划线和连字符
- 把空格替换为下划线
- 连续下划线折叠为一个

## 环境要求

- Python 3.10+
- Pipenv 或 pip

## 本地运行

使用 Pipenv：

```bash
pipenv install
pipenv run python main.py
```

使用 pip：

```bash
pip install flet
python main.py
```

## Azure DevOps 自动读取说明

- 程序支持从 URL 提取 Ticket ID
- 若要自动读取标题，通常需要 Azure DevOps 的 PAT
- 勾选“记住登录信息”后，会把最近 URL、PAT 和设置保存到本地用户目录配置文件
- 若在企业 VPN 或证书拦截环境下运行，可填写 `CA 证书路径`
- 默认支持关闭 SSL 校验以兼容受限环境，但更建议配置 CA 证书并开启校验
- 可启用 HTTP 调试日志，在终端查看请求和响应信息

> 建议仅为 PAT 分配最小必要权限，例如 Work Items 读取权限。

## 打包

Flet 打包：

```bash
pip install flet
flet build macos -v
flet build windows -v
```

PyInstaller 打包：

```bash
pip install pyinstaller
pyinstaller --windowed --name TicketGitHelper main.py
```

产物通常位于：

- `build/macos/`
- `build/windows/`
- `dist/TicketGitHelper.app`
- `dist/TicketGitHelper.exe`
