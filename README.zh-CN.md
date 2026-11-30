<p align="center">
  <img src="docs/banner.png" alt="CleanYourMail — 你的收件箱，减去噪音" width="100%">
</p>

<p align="center">
  <a href="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml"><img src="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml/badge.svg" alt="测试"></a>
  <img src="https://img.shields.io/badge/license-MIT-b9f36a?labelColor=08110d" alt="MIT">
  <img src="https://img.shields.io/badge/python-3.12%2B-b9f36a?labelColor=08110d" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/windows-10%2F11%20x64-b9f36a?labelColor=08110d" alt="Windows 10/11 x64">
  <img src="https://img.shields.io/badge/local--by--default-opt%20in%20feedback-b9f36a?labelColor=08110d" alt="默认本地，可选反馈">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.pt-BR.md">Português (BR)</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.ja.md">日本語</a> ·
  <b>简体中文</b> ·
  <a href="README.zh-TW.md">繁體中文</a> ·
  <a href="README.ko.md">한국어</a>
</p>

# CleanYourMail 应用

**你的收件箱，减去噪音——一款原生 Windows 应用。** CleanYourMail 应用是 CleanYourMail CLI 的 PySide6 前端。它会引导你连接邮箱、选择要清理的内容、审阅可撤销的计划并撤销操作。

没有浏览器，没有本地服务器，没有账号，没有遥测，不读取邮件正文，也不会永久删除。应用自身只会访问公开的 GitHub 发布源（用于更新）和反馈 Worker（仅在你按下发送并同意后）。

> **状态：** `0.7.0` 是当前 Windows 早期 MVP 版本。它捆绑冻结的 CleanYourMail CLI `2.0.1` sidecar，不再有 365 天限制，会扫描整个收件箱，并按最大的 5 个发件人为一批处理。自动更新依然保留：已安装的应用会检查公开的 GitHub 发布页，校验安装程序的 SHA-256，并在一次确认后安装。Gmail 可用；Outlook.com 和 Hotmail 通过 Microsoft Graph 使用；Microsoft 365 视条件而定。见[提供商状态](#provider-status)。

## 下载

[适用于 Windows 10/11 x64 的 CleanYourMail 应用 0.7.0](https://github.com/jparedesDS/cleanyourmail-app/releases/latest) 是每用户安装程序，捆绑固定版本的 CleanYourMail CLI `2.0.1` sidecar，无需管理员权限。

0.7.0 安装程序未进行代码签名。首次启动时，Windows SmartScreen 可能显示“未知发布者”警告：请选择**更多信息**，再选择**仍要运行**，并将随版本发布的 SHA-256 与 `CleanYourMail-Setup-0.7.0.exe` 进行比对：

```powershell
Get-FileHash .\CleanYourMail-Setup-0.7.0.exe -Algorithm SHA256
```

发布页还提供 `.sha256` 文件，格式为 `HASH  filename`。

## 自动更新

已安装的应用最多每六小时检查一次[公开的 GitHub 发布页](https://github.com/jparedesDS/cleanyourmail-app/releases/latest)，顶栏的 **Updates** 按钮可随时手动检查。该请求会向 GitHub 说明应用版本和你的 IP；不会发送账号、邮箱或令牌数据。

有新版本时，横幅会提供 **Install update** 和 **Later**。**Install update** 会请求一次确认。随后应用通过 HTTPS 下载完全匹配的 `CleanYourMail-Setup-<version>.exe` 及其 `.sha256`，在执行任何内容前校验 SHA-256，关闭应用，为当前用户静默安装并重新打开新版本。

更新失败不会循环，也不会在应用仍在运行时安装。自动检查失败时不会显示任何内容；按下 **Updates** 可手动检查。手动检查失败时会显示本地化消息和 **Open GitHub**。如果发布缺少有效的安装程序或校验和，横幅会显示 **Open GitHub** 而不是 **Install update**。下载、验证或哈希失败时会显示本地化错误，可用 **Install update** 重试，也可用 **Open GitHub** 打开发布页。如果更新助手无法启动，应用会保持打开，横幅会提供 **Open GitHub**。如果安装程序已启动但失败，助手会重新打开旧版应用；不会保存失败横幅，因此请用 **Updates** 重试或手动打开发布页。

0.7.0 安装程序未进行代码签名，因此更新时 SmartScreen 可能像手动运行安装程序一样发出警告：请选择**更多信息**，再选择**仍要运行**。SHA-256 证明下载完整，不证明发布者身份；代码签名是下一步安全措施。如果无法自动安装（例如从源代码运行），同一流程会提供发布页，供你手动安装。

Gmail 可通过应用专用密码和两步验证使用。Outlook.com 和 Hotmail 可通过 Microsoft 登录（Microsoft Graph）使用。Microsoft 365 工作或学校账户在贵组织允许的情况下可能可用。如果不允许，应用会显示一条可转发给 IT 管理员的消息。macOS 和 Linux 不在 0.7.0 的支持范围内。

## 为什么做这个应用

CleanYourMail CLI 是引擎，也是唯一事实来源。它已经负责 IMAP 访问、分类、计划、可撤销的移动和撤销日志。它缺少的是一条捷径，让不想使用终端或编辑 TOML 文件的人也能完成操作。

这个应用在不重复实现引擎的前提下补上了这条路：

- 选择提供商并连接，无需手写配置文件。
- 用复选框和单选按钮选择分类和模式。
- 在发生任何更改之前扫描、阅读报告并检查计划。
- 只有在明确审阅后才应用，然后从同一窗口撤销。
- 所有界面都可使用英语或西班牙语。

应用本身从不实现 IMAP、计划、移动、撤销或退订。它调用冻结的 CleanYourMail CLI sidecar 并呈现结果，因此只有一套安全模型和一套规则。

## 截图

<p align="center">
  <img src="docs/images/app-provider.png" alt="选择提供商并输入邮箱地址" width="49%">
  <img src="docs/images/app-review.png" alt="在应用更改前审阅计划" width="49%">
</p>

<p align="center"><em>合成演示数据。选择服务商，并在应用前审阅方案。</em></p>

## 要求

- 安装程序需要 Windows 10/11 x64。
- 仅从源码运行时需要 Python **3.12+**。
- CleanYourMail CLI `2.0.1` sidecar。安装程序已捆绑；开发时，请将 `CYM_CLI` 指向具有相同 JSON 契约的已构建 `cym-cli.exe`。应用不会直接运行 `mail.py`。

## 开发

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
python -m cleanyourmail_app --version
```

`python -m cleanyourmail_app --version` 会输出 `CleanYourMail app 0.7.0`。

运行测试：

```bash
python -m pytest -q
```

测试套件使用模拟 CLI 测试夹具，从不需要真实邮箱、凭据或网络访问。

## 应用功能

1. **欢迎 / 提供商。** 选择 Gmail、Outlook / Microsoft 365、Yahoo、iCloud、Fastmail、Proton Bridge 或自定义 IMAP，并输入邮箱地址。
2. **连接。** Gmail 使用引导式应用专用密码流程，Outlook.com、Hotmail 和 Microsoft 365 使用 Microsoft 登录（Graph），其余提供商提供各自的应用专用密码帮助。应用绝不会要求输入常规密码。
3. **偏好设置。** 要清理的分类、文件夹或归档、保护项、限制和语言。默认限制遵循 CLI 2.0：移动 500 封，每组 200 封。文件夹名称跟随应用的语言。
4. **按批审阅并清理。** 每一批是最大的 5 个发件人。按发件人列出的表格会显示哪些邮件会移动、哪些保留以及原因。一次确认后，整批邮件会被应用。扫描覆盖整个收件箱。
5. **检查。** 查看你的文件夹，然后继续，或撤销该批。**继续处理下一批**会重复第 4 步和第 5 步，直到没有剩余。
6. **退订。** 每个经过核对的批次之后都会提供。先进行试运行，并警告退订无法撤销。发送是可选的，且事先会确认；选择**不，谢谢**即可跳过。手动链接仅以文本显示。在 Outlook（Graph）上，通过邮件退订已关闭。
7. **完成。** 新邮件规则：Gmail 的 XML 导出文件，或 Sieve 文件（Fastmail、Proton、自定义）；Outlook、Yahoo 和 iCloud 提供手动步骤。收尾页面按批显示一行撤销，并提醒你删除应用专用密码或 Microsoft 访问权限。

再次启动应用时，会根据 CLI 的 `status --json` 回到正确的步骤。CLI 错误会以通俗易懂的英文或西班牙文消息显示。在 Microsoft 365 上，如果同意被阻止，会显示一条可转发给 IT 的消息，并附上应用 ID。

## 反馈

反馈是**可选且手动**的。点击应用顶栏中的**反馈**按钮，或使用[网站表单](https://cleanyourmail.org/#feedback)。应用不会在后台收集任何反馈数据；在你点击**发送**并接受同意声明之前，表单不会发送任何内容。唯一的自动网络请求是上文所述的更新检查。

- 应用会预填一份**可编辑的清单**，包含应用和 sidecar 版本、Windows 版本、提供商名称、文件夹/归档模式、所选分类和语言。
- 不想分享的内容可以修改或删除。请**不要**在消息或清单中填写密码、令牌、邮箱地址、邮件主题、消息 ID 或文件路径。
- 可选的联系方式字段是唯一可以留下 Discord 账号、GitHub 用户名或邮箱地址的地方。它从来不是必填项。
- 请求会发送到 Cloudflare Worker（`cleanyourmail-feedback`），由它校验后转发到私有 Discord 频道。Discord webhook 是 Cloudflare 机密，绝不会随应用或网站发布。
- **没有账号、没有遥测、没有分析，也没有崩溃报告。** Worker 不存储消息正文，并会按经过加盐处理的 IP 实施短时频率限制。

<a id="provider-status"></a>

## 提供商状态

| 提供商 | 应用内方式 | 状态 |
|---|---|---|
| Gmail | 应用专用密码 + 两步验证 | 通过，已用 CLI 2.0.1 验证 |
| Outlook.com / Hotmail | Microsoft 登录（Graph） | 可用；通过邮件退订已关闭 |
| Microsoft 365 | Microsoft 登录（Graph） | 视条件而定：贵组织允许时可能可用；未做实际环境验证 |
| Yahoo, iCloud | 应用专用密码 | 已有文档，未做实际环境验证 |
| Fastmail | 应用专用密码 | 已有文档，未做冒烟测试 |
| Proton Bridge | Bridge 密码 | 已有文档，未做冒烟测试 |
| 自定义 IMAP | 主机；固定端口 993，启用 TLS | 已有文档，未做冒烟测试 |

应用会如实报告这些状态。它不会声称 Microsoft 365、Yahoo 或 iCloud 已通过验证。

## 安全模型

- **默认本地，可选反馈除外。** 没有账号、云端、遥测或正文访问。应用自身只发起两类请求：公开的 GitHub 发布检查（仅版本和 IP；最多每六小时一次，或按下 **Updates** 时）以及按下发送并同意后的反馈 POST。邮件网络访问由 sidecar 负责。
- **更新经过验证。** 安装程序通过 HTTPS 从 GitHub 发布页下载，使用公开的 SHA-256 校验，并且只在一次确认后执行。0.7.0 安装程序未进行代码签名，因此 SmartScreen 可能发出警告；SHA-256 证明完整性，不证明发布者。
- **仅通过 CLI。** 应用无法添加 CLI 不具备的能力。
- **命令行参数中不含机密。** 应用专用密码会写入 CLI 的 `password_file`；应用绝不会将其作为命令行参数传递。
- **应用设置中不存储机密。** 机密绝不会进入 QSettings、日志、错误对话框或测试输出。
- **先审阅。** 没有经过审阅的计划就不会写入；撤销始终只需点击一次。
- **不永久删除。** 移动和归档均可撤销。
- **退订是可选的，并且需要确认。** 经过核对的批次之后，应用会先试运行，并警告无法撤销。你确认之前不会发送任何内容，选择**不，谢谢**即可跳过。
- **英语和西班牙语都是完整支持的语言。** 所有字符串都位于 `i18n/*.json`。

见 [SECURITY.md](SECURITY.md) 了解如何报告漏洞。

## 项目结构

| 路径 | 说明 |
|---|---|
| `src/cleanyourmail_app/` | 原生应用包。 |
| `src/cleanyourmail_app/version.py` | 应用版本的唯一来源。 |
| `src/cleanyourmail_app/__main__.py` | `python -m cleanyourmail_app` 入口点。 |
| `src/cleanyourmail_app/app.py` | 构建本地服务并打开向导。 |
| `src/cleanyourmail_app/ui/` | PySide6 窗口、页面、控件、主题和资源。 |
| `src/cleanyourmail_app/domain/` | 提供商目录、设置、偏好设置和计划模型。 |
| `src/cleanyourmail_app/services/` | sidecar 客户端（`cli.py`）、配置（`config.py`）、机密（`secrets.py`）、OAuth（`oauth.py`）和设置（`settings.py`）。 |
| `src/cleanyourmail_app/i18n/` | 英语和西班牙语字符串。 |
| `scripts/` | sidecar/应用构建和安装程序冒烟测试。 |
| `packaging/` | Inno Setup 脚本和图标。 |
| `tests/` | 使用模拟 CLI 测试夹具的 pytest 和 pytest-qt 套件。 |
| `docs/superpowers/specs/` | 设计文档（0.3.0 应用、0.4.0 反馈）。 |
| `docs/superpowers/plans/` | 逐项任务的实现计划。 |

## 链接

- 应用版本发布：<https://github.com/jparedesDS/cleanyourmail-app/releases/latest>
- Skill 与 CLI：<https://github.com/jparedesDS/cleanyourmail>
- 网站：<https://cleanyourmail.org/>
- 安全模型：<https://github.com/jparedesDS/cleanyourmail/blob/master/docs/SAFETY.md>

## ❤️ 支持

如果这个项目对你有帮助，可以通过 Ko-fi 或 Buy Me a Coffee 支持我的工作 ☕

<a href="https://ko-fi.com/jparedesds" target="_blank"><img src="https://storage.ko-fi.com/cdn/kofi2.png?v=6" alt="Support me on Ko-fi" width="222"/></a> <a href="https://buymeacoffee.com/jparedesds" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="200"/></a>

## 许可证

MIT。见 [LICENSE](LICENSE)。

---

<div align="center">
  <sub>Built and maintained by <a href="https://jparedesds.com/">jparedesDS.com</a> · <a href="https://huggingface.co/jparedesDS">Hugging Face</a> · <a href="https://github.com/jparedesDS">GitHub</a></sub>
</div>
