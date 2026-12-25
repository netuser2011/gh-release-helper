# GitHub Release 交互式下载助手

一个 GitHub Release 下载工具：不知道作者是谁也能用——只输入仓库名就能搜出候选仓库，选中后按后缀分组筛选资产，一键下载。终端里沿用 v1.2.0 的编号输入菜单（输入 1/2/3，不用鼠标点击），另有独立的桌面图形界面（PySide6）；并发分段与断点续传、多线路测速择优、下载完自动运行安装包或解压、更新说明全屏查看、程序自身也能一键升级，也能自动信任系统证书，开着代理工具照样用。

全部走 GitHub 官方 REST API，不解析网页 HTML。

[🌐 打开官网](https://netuser2011.github.io/gh-release-helper/)

[![CI](https://github.com/netuser2011/gh-release-helper/actions/workflows/ci.yml/badge.svg)](https://github.com/netuser2011/gh-release-helper/actions/workflows/ci.yml)

配套文档：[更新日志](CHANGELOG.md) · [参与贡献](CONTRIBUTING.md) · [安全说明](SECURITY.md) · [发布步骤](PUBLISHING.md)

```
GitHub Release 交互式下载助手  ·  搜索 · 收藏 · 一键下载
收藏 3 个     Token 已配置 · 本地 .github_token     证书 已信任系统证书     下载目录 C:\Users\me\Downloads

  1.  搜索仓库  —  按名字找项目，选一个看 Release 资产并下载
  2.  查看收藏  —  调出已存仓库的下载链接
  3.  添加收藏  —  把常用仓库存进收藏夹
  4.  检查更新  —  检查本程序 + 批量检查收藏仓库
  5.  配置 Token —  解除限流（存本地 .github_token）
  0.  退出      —  保存收藏并退出
```

## 功能特性

- **不知道作者也能找**：只输入仓库名关键词，按星标排序列出候选（作者/名字、星标、语言），选中进入仓库页后点「查看更新说明」即可全屏查看最新 Release 的 Markdown 正文，方向键滚动、ESC 返回，不跳浏览器。
- **收藏夹持久化**：以 `作者名/仓库名` 为键写入 `favorites.json`，附带星标、简介与上次看到的资产清单，重启后仍在；可删除，二次确认后列表与计数同步更新。
- **批量检查更新**：菜单选「检查更新」，先看本程序自己有没有新版本，再一次遍历全部收藏仓库的最新 Release，对比上次 tag 与最新版本，展示更新摘要；内置限流保护（无 Token 最多 40 个、超过 30 个先问一句、403/429 自动停止），终端与 GUI 走同一套规则。
- **程序自更新**：发现新版本后可以直接下载安装包——优先 `Setup.exe`，没有就退回便携 zip。终端里确认后走 `/VERYSILENT` 静默安装并写回 `version.txt`；GUI 走「下载后处理」，下载完问你一句再启动安装向导。每一步都要你确认，程序不会背着你替换自己。
- **三种下载方式，各做一件事**：终端下载到本地、唤起系统默认浏览器、只打印下载链接。终端里输编号选择，GUI 里点按钮即可。
- **下载后自动处理**：exe/msi 等安装包下载完询问是否直接运行；zip 下载完自动解压到同名文件夹并询问是否删除压缩包。
- **并发分段**：文件 ≥ 512 KB 且服务器支持 `Range` 时自动切成多段，用 asyncio 并发下载（默认 8 路，`GHR_THREADS` 可调 1-16），完成后按总字节数核对；并发被镜像/代理限制时自动回退单流。
- **断点续传**：网络中断或按 Ctrl+C 会保留 `.part` 和进度记录，下次重跑只补未完成的段；文件变化（ETag / 长度不符）则自动从头下载，不会串味。
- **多线路测速择优**：内置 1 条直连 + 6 个公共镜像的 HTTPS 白名单，自动并发探测各线路吞吐（排除首字节延迟，避免误判），挑最快的一条并在下载页展示线路评分；全都不通时逐条列出原因。镜像不接受临时输入，防止文件被第三方替换。
- **按类型筛选**：Release 资产先按 ZIP / EXE / MSI / TAR / APK 等后缀分组，目录里只列类型与文件数，选一种后再列该类型下的具体文件。
- **两套界面共享业务层**：桌面 GUI（PySide6，四标签三段式）与终端编号菜单（v1.2.0 的输入方式）各有入口，共用同一套下载/收藏/搜索逻辑。exe 双击进 GUI，源码终端进编号菜单；`--gui` 进图形界面，`--tui` / `--text` 进终端菜单。
- **终端菜单**：编号输入、回车确认，不依赖鼠标；更新说明用全屏翻页查看（↑/↓ 滚动、Q 返回），管道/CI 下自动降级为纯文本。旧的全屏 TUI（`tui.py`）仍留在仓库里，但不再是默认入口。
- **没资产也有出路**：某个 Release 没上传资产时，会列出 Release 发布页、GitHub 主页与作者官网供跳转；搜索选中仓库后也能先去网页看看再决定要不要下载。
- **代理工具免折腾**：启动时通过 `truststore` 直接信任操作系统证书存储（含 Watt Toolkit / SteamTools 等代理工具装的根证书），无需手动导出 PEM 或退出代理。已设置 `REQUESTS_CA_BUNDLE` 时不覆盖，注入失败则静默降级。代理工具爱往 `NO_PROXY` 里塞 `[::1]` 这类 IPv6 字面量，httpx 会因此报 `InvalidURL` 让下载全线失败——程序在构造下载客户端时临时剔除这类条目，构造完立刻还原环境变量，你不用改系统设置。
- **下载目录可选**：每次下载前可以选默认目录、仅本次换目录、换目录并永久记住，也可以一键恢复系统默认下载目录。
- **只复制链接**：也可以只打印下载链接，粘进浏览器或你惯用的任何下载工具都行。
- **一键解除限流**：菜单按 `5` 就跳到 GitHub 的 Token 创建页（链接已带 `public_repo` 权限参数），
  粘贴回来只写本地 `.github_token`；Token 不进源码、不进日志，保存后也不会再打印一遍。
- **终端友好**：编号菜单 + 全屏翻页看更新说明，表格与进度条用自研渲染（中英文、emoji 混排不错位），`NO_COLOR` 或管道输出时自动降级为纯文本。
- **异常明确**：网络不通、超时、SSL 被代理拦截、仓库不存在、没有 release、API 限流，分别给出可读提示而不是裸 traceback。
- **报错不会消失**：早期失败（Python 版本 / 缺依赖）写 `crash.log` 并等你按键；菜单里的错误会留在重画后的菜单顶部；未预料的崩溃打印完整 traceback 后落盘。
- **上手无门槛**：所有仓库名、作者名、文件类型、保存位置都在终端里选编号或输入，不需要记任何命令行参数。
- **GUI 自动更新（v2.1.0）**：设置页显示当前版本号与「检查更新」按钮，发现新版本弹窗提示并提供「立即下载 / 稍后下载」；GUI 版只更新 GUI 版，绝不会误装 TUI 版。
- **收藏夹一键更新（v2.1.0）**：收藏夹右下角按钮依次检查所有收藏仓库的最新 Release，实时进度、结果汇总并回写 tag 与资产缓存，沿用终端版限流保护。
- **TUI 功能全部回归 GUI（v2.1.0）**：三种下载方式（本地 / 浏览器 / 复制链接）、下载后处理（运行安装包 / 解压 zip / 删包）、查看更新说明、打开发布页、按类型筛选。
- **SHA-256 自动校验（v2.1.0）**：自动从 Release 正文或校验文件查哈希并验证；找不到可手动输入或跳过；不通过时拒绝自动运行/解压；设置里可一键关闭。
- **路径变量（v2.1.0）**：下载目录支持 `%APPDATA%` / `%USERPROFILE%` / `~`，配合「浏览...」按钮选位置。

## 环境要求

- **安装版 / 便携版**：无需安装 Python，直接运行即可
- **从源码运行**：Python 3.10 及以上，终端必需 `requests` / `httpx` / `truststore`，GUI 另需 `PySide6`（`textual` 只服务可选的全屏 TUI，可不装）

## 安装

### 方式一：安装版 / 便携版（推荐，Windows）

无需安装 Python，下载后双击运行安装向导即可。v2.0.0 起按界面拆成 **GUI / TUI 两个版本**，功能一致，只是默认入口不同：

| 版本 | 安装版 | 便携版 | 适合谁 |
| --- | --- | --- | --- |
| **GUI 版** | [GHDownloader-GUI-V2.1.0-Setup.exe](https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-GUI-V2.1.0-Setup.exe) | [GHDownloader-GUI-Windows-V2.1.0.zip](https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-GUI-Windows-V2.1.0.zip) | 双击进图形界面，鼠标点选 |
| **TUI 版** | [GHDownloader-TUI-V2.1.0-Setup.exe](https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-TUI-V2.1.0-Setup.exe) | [GHDownloader-TUI-Windows-V2.1.0.zip](https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-TUI-Windows-V2.1.0.zip) | 双击进终端编号菜单，键盘输 1/2/3 |

安装版自动创建桌面/开始菜单快捷方式，支持从「已安装的应用」卸载；便携版解压即用，删除目录即卸载。

命令行下载：

```bash
# GUI 版安装程序
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-GUI-V2.1.0-Setup.exe"

# TUI 版安装程序
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-TUI-V2.1.0-Setup.exe"
```

> 便携版解压后，`GH Downloader GUI.exe` / `GH Downloader TUI.exe` 与 `_internal/` 文件夹需保持在同一目录，不要单独移动 exe。

### 方式二：从源码运行（开发者 / 非 Windows）

```bash
git clone https://github.com/netuser2011/gh-release-helper
cd gh-release-helper
pip install -r requirements.txt
```

需要 Python 3.10+，终端菜单依赖 `requests` / `httpx` / `truststore`，GUI 另需 `PySide6`，见 `requirements.txt`。

## 使用

### 安装版 / 便携版

双击 `GH Downloader GUI.exe`（或快捷方式）即可进入**现代化图形界面**（PySide6），无需安装 Python；装的是 TUI 版则进终端编号菜单。GUI 窗口顶部四个标签：

- **精确下载**：填 `owner/repo`（每行一个，支持多个），扫描后列出该仓库所有 Release 资产，多仓库用下拉框切换。
- **模糊搜索**：只知道仓库名也能搜，按星标排序列出所有候选（作者+仓库名），每行右侧爱心可收藏/取消，双击查看文件列表。
- **收藏夹**：已收藏的仓库，双击查看缓存资产。
- **设置**：只取最新版 / 包含 Pre-release、配置 Token（密码输入不回显）、选下载目录、配置测速线路池。

每个功能页都是「上方输入 → 中间列表 → 底部进度条+开始下载」三段式。点「开始下载」时自动后台测速择优，结果不弹窗。想用终端版可以在 PowerShell 里运行命令（见下方）。

### 从源码运行

不想碰命令行的话，直接双击 `StartTUI.bat`（终端编号菜单）或 `StartGUI.bat`（图形界面）即可。
它们会先找到本机 Python，发现缺依赖时按 `requirements.txt` 自动装一次，之后任何报错都留在窗口里等你按键。

### 用 `ghd` 命令（推荐，像 nmap 一样直接加参数）

不用每次敲 `python main.py`。装一次后，任何目录直接 `ghd <参数>`：

```bash
ghd                          # 默认：终端文本菜单（v1.2.0 编号输入方式）
ghd --tui                    # 终端全屏 TUI（Textual）
ghd --gui                    # 图形界面（PySide6）
ghd --f 关键词                # 查找仓库，按星标列出候选
ghd --d user/repo            # 下载该仓库最新 Release 资产
ghd --help                   # 查看全部参数
```

**推荐用 pipx 安装**（隔离环境，自动注册 `ghd` 命令，不污染系统 Python）：

```bash
python -m pip install --user pipx
python -m pipx ensurepath          # 重开终端生效
pipx install gh-release-helper    # 发布到 PyPI 后；当前可从本地装：见下
```

PyPI 上架前，可从本地目录安装（换成你自己的路径）：

```bash
pipx install C:\path\to\gh-release-helper
```

想在 `ghd` 里开图形界面 / 全屏 TUI，按需补依赖：

```bash
pipx inject gh-release-helper PySide6   # --gui
pipx inject gh-release-helper textual   # --tui
```

**源码目录直接用**：项目自带 `ghd.cmd` 启动器，把项目目录加入 PATH 即可任意目录 `ghd <参数>`；或 `pip install -e .` 由 `pyproject.toml` 注册全局 `ghd` 命令。

所有参数分派都集中在 `ghd.py` 的 `main()` 里，各界面代码各归其位：
`main.py`（文本菜单）、`tui.py`（全屏 TUI）、`gui.py`（图形界面）、`cli.py`（查找/下载）。

> 说明：winget 包（`netuser2011.GHDownloader`）已提交 PR 但审核未通过，暂不可用；等审核通过后就能 `winget install netuser2011.GHDownloader` 一条命令安装。

### 进入交互界面（终端菜单 / GUI 两套）

不用 `ghd` 时，直接调脚本也一样：

```bash
python main.py            # 源码运行：进终端编号菜单（v1.2.0 输入方式）
python main.py --gui      # 进桌面 GUI 窗口（PySide6）
python main.py --tui      # 进终端全屏 TUI（Textual）
python main.py --text     # 进终端编号菜单
```

打包后的 exe 双击默认进 GUI；源码运行进终端编号菜单。`ghd` 与 `python main.py` 的 `--gui` / `--tui` / `--text` 行为一致，各界面共享同一套业务层、互不干扰。

### 命令行模式：直接打印下载链接

```bash
python cli.py files-community/Files
python cli.py cli/cli --ext exe msi zip      # 按扩展名筛选
python cli.py microsoft/vscode --no-latest   # 列出最近 5 个 release
```

### 跳过菜单，一步到位

```bash
python main.py files-community/Files   # 已知仓库，直接进资产页
python main.py files                   # 只知道名字，先搜索
```

## 下载说明

选完文件后，程序会问「下载到哪里」，四种选择都够用：

| 选项 | 作用 |
| --- | --- |
| 1 当前默认目录 | 直接用现有默认位置，路径会显示在选项里 |
| 2 换一个位置（仅本次） | 这次下到别处，不改变默认设置 |
| 3 换一个位置并记住 | 下完并把新目录写进 `config.json`，以后默认就是它 |
| 4 恢复系统默认下载目录 | 只有设置过默认目录时出现，一键撤销 |

- 路径输入支持 `~`（家目录）和相对路径（相对当前工作目录解析），不存在的目录会自动创建；创建失败则回退到默认目录并说明原因，不会中断下载。
- 优先级：环境变量 `GHR_DOWNLOAD_DIR` > `config.json` 里记住的目录 > 系统「下载」目录（`~/Downloads`）。临时改一次可以用环境变量：Windows `set GHR_DOWNLOAD_DIR=D:\Downloads`，PowerShell `$env:GHR_DOWNLOAD_DIR="D:\Downloads"`，Linux/macOS `export GHR_DOWNLOAD_DIR=~/Downloads`。
- 同名文件不会覆盖，自动加 `(1)`、`(2)` 后缀。
- 下载先写 `.part` 临时文件，校验字节数一致后再改名：单流与分段都支持断点续传，中途 Ctrl+C 或断流会**保留**进度，下次重跑接着下；只有链接失效、返回网页、字节数不符这类永久性失败才清掉临时文件，不会留下打不开的残文件。
- 线路可选「自动测速」或指定某条白名单线路；选本地下载时先测速再下载，选浏览器或只打印链接则不测速。
- 资产文件名会做净化，去掉路径分隔符与非法字符，避免恶意文件名造成的路径穿越。
- 不想要本地下载时，也可以只唤起浏览器，或只打印链接粘到别处。

## 环境变量与本地文件

程序不读任何配置文件之外的东西，能改行为的开关都在这里：

| 环境变量 | 作用 |
| --- | --- |
| `GITHUB_TOKEN` | Token 来源之一，优先级低于 `--token`、高于 `.github_token` |
| `GHR_DOWNLOAD_DIR` | 覆盖默认下载目录，优先级高于 `config.json` |
| `GHR_THREADS` | 分段下载并发数，默认 8，取值夹在 1-16，写非数字则回到默认 |
| `GHR_NO_TUI` | 兼容旧变量：设了它终端仍走编号菜单（管道 / CI 自动如此）；显式 `--gui` 不受影响 |
| `NO_COLOR` / `FORCE_COLOR` | 关闭 / 强制颜色，只认非零值；`NO_COLOR=0` 不算开启 |
| `REQUESTS_CA_BUNDLE` | 你手动指定证书时程序不覆盖，truststore 注入会让位 |

| 本地文件 | 内容 | 是否提交 |
| --- | --- | --- |
| `version.txt` | 当前版本号的唯一真相源（`V2.1.0`），源码里不写死版本 | 提交 |
| `favorites.json` | 收藏的仓库、星标、简介、上次看到的 tag 与资产清单 | 忽略 |
| `config.json` | 记住的下载目录 | 忽略 |
| `.github_token` | 本地 Token | 忽略 |
| `crash.log` | 报错与 traceback（不含 Token） | 忽略 |
| `<目标文件>.part` / `.part.meta` | 断点续传的临时数据，下载成功后自动清理 | 忽略 |

`favorites.json` 损坏时程序会把它备份成 `favorites.json.bak` 再重建，不会直接丢掉你的收藏。

## 系统证书与代理工具（自动处理）

如果本机开着 Watt Toolkit / SteamTools 之类的代理工具，它们会给 HTTPS 做中间人并把自签根证书装进 Windows 系统证书存储。默认只认 certifi 的 HTTP 库会因此报 `SSL 证书校验失败`。程序在每次启动时自动处理这件事：

- 通过 `truststore.inject_into_ssl()` 让 `requests` / `httpx` 直接信任**操作系统证书存储**（Windows / macOS / Linux），浏览器信任的站点本工具也信任；
- 不再导出或合并 PEM，也不再写 `~/.gh-release-helper/ca-bundle.pem`；
- 主菜单状态行显示「证书 已信任系统证书（truststore）」，一眼能看到是否生效；
- 若你已手动设置 `REQUESTS_CA_BUNDLE`，则不覆盖你的配置；注入失败时静默跳过，不影响程序使用。

不需要你手动导出证书或退出代理。注意：它信任的是**这台电脑系统里已受信任**的证书，安全性与浏览器一致；系统证书更新后自动生效，无需刷新 bundle。

## 配置 GitHub Token（可选，用于解除限流）

| 状态 | 未认证核心 API | Search API |
| --- | --- | --- |
| 无 Token | 60 次/小时 | 10 次/分钟 |
| 有 Token | 5000 次/小时 | 30 次/分钟 |

四种方式，任选其一（**不要把 Token 写进源码**）：

1. **菜单里按 `5`**（推荐）：程序会打印 Token 创建页地址并问你要不要直接用浏览器打开——
   链接已经带上 `scopes=public_repo`，进到页面点一下 Create 就行。把结果粘回终端，
   只写进本地 `.github_token`（POSIX 下权限收紧为仅当前用户可读写，Windows 由 ACL 决定；
   该文件已在 `.gitignore` 中），屏幕上不会把 Token 再打印一遍。首次启动没有 Token 时
   也会主动问这同一段话。
2. **只要地址，不想开菜单**：`python cli.py --token-url` 打印创建页链接后退出，
   不读也不写任何 Token，适合远程帮别人排障。
3. **环境变量**：`set GITHUB_TOKEN=ghp_xxx`（PowerShell 用 `$env:GITHUB_TOKEN="ghp_xxx"`）。
4. **命令行参数**：`python main.py --token ghp_xxx`。

优先级：`--token` > 环境变量 > `.github_token` 文件。

直接可点的地址（菜单里的 `5` 打开的就是第一条）：

- 经典 Token：<https://github.com/settings/tokens/new?scopes=public_repo&description=gh-release-helper>
- 细粒度 Token：<https://github.com/settings/personal-access-tokens/new>（只给 Public Repositories 的 Read-only 即可）
- 查看 / 撤销已发出的 Token：<https://github.com/settings/tokens>

公共仓库只需要 `public_repo` 这一个范围，不需要额外勾选权限；配好之后本次运行立刻生效，不用重启。

> ⚠️ Token 等同于你的 GitHub 密码。一旦不小心提交到仓库或被他人看到，请立刻在上面的页面撤销（revoke）并重新生成。

## 隐私说明

- 程序只向 `api.github.com` 和 `github.com` 发起请求，不会上传你的任何本地数据，也没有统计或埋点。
- 不会自己联网、也不会自己升级：只有你在菜单里选「检查更新」时才会查一次本程序的最新 Release。
  查到之后每一步都要你确认——下载问一次、运行安装包再问一次；跳过就只是文件躺在下载目录里。
  你从没点过「检查更新」，程序不会有任何自更新动作。
- 收藏夹（`favorites.json`）、下载目录偏好（`config.json`）、Token（`.github_token`）都只存在你自己机器上，且已写进 `.gitignore`，正常提交不会带上它们。
- 只用公开的读取接口，不会对你的仓库做任何写操作。
- 配置 Token 时程序只打开 `https://github.com/settings/tokens/new?...` 这个官方页面，
  链接里不含你的账号信息；你粘贴回来的 Token 只写进 `.github_token`，不会在屏幕上回显，
  也不会进 `crash.log`。
- 不想在这台机器上留 Token 时，删掉 `.github_token` 即可（菜单里按 `5` 会重新问一次），
  或者到 <https://github.com/settings/tokens> 直接撤销。

## 项目结构

```
gh-release-helper/
├── ghd.py            # ghd 命令入口：main() 集中参数分派（默认菜单/--tui/--gui/--f/--d）
├── ghd.cmd           # Windows 启动器：把项目目录加入 PATH 后即可任意目录直接 ghd <参数>
├── main.py           # 交互入口：exe 默认 gui.py，源码进编号文本菜单；--gui 进 GUI，--tui/--text 进终端菜单
├── gui.py            # PySide6 桌面 GUI：精确下载/模糊搜索/收藏夹/设置四标签，三段式布局，自动测速下载
├── tui.py            # 终端全屏 TUI（Textual），由 ghd --tui 进入（默认不进）
├── flow_common.py    # 两种入口共用：Token 三级来源、批量检查更新的限流循环（40/30 上限、配额预检、403/429 停批）
├── self_update.py    # 本程序更新：查最新 Release、挑安装包、确认后才下载
├── post_download.py  # 下载后处理：启动安装包、解压 zip、删包
├── cli.py            # 命令行模式：只打印下载链接
├── pager.py          # 命令行下全屏翻页查看 Release 更新说明（↑/↓ 滚动、Q 返回）
├── github_api.py     # GitHub REST API 封装、Token 解析、统一异常
├── downloader.py     # httpx + asyncio 并发分段 + 断点续传、线路测速、目录选择、文件名净化、NO_PROXY 兼容
├── favorites.py      # favorites.json 读写与去重
├── syscert.py        # truststore 信任系统证书，解决代理工具导致的 SSL 错误
├── ui.py             # rich 表格/横幅/进度条、ANSI 颜色、UTF-8 输出、崩溃日志
├── version.py        # 版本号读取与比较
├── bootstrap.py      # 启动前置检查：Python ≥ 3.10、终端依赖（requests/httpx/truststore）、系统证书
├── StartTUI.bat      # 双击启动终端编号菜单：探测 Python、缺依赖自动装、出错停窗
├── StartGUI.bat      # 双击启动图形界面（PySide6）
├── GHDownloader.spec # PyInstaller 打包配置：GHD_VARIANT=gui/tui 切换，产出 dist/GH Downloader GUI|TUI/
├── setup.iss         # Inno Setup 脚本，产出 Windows 安装版
├── icon.ico          # 应用图标（打包与安装向导共用）
├── requirements.txt
├── version.txt       # 版本号唯一真相源（V2.1.0）
├── .gitignore        # 忽略 favorites.json / config.json / crash.log / .github_token
├── .editorconfig     # 统一 UTF-8 与缩进，避免中文注释被写坏
├── LICENSE           # MIT
├── README.md
├── CHANGELOG.md      # 更新日志（Keep a Changelog 格式）
├── CONTRIBUTING.md   # 代码约定、怎么跑测试、PR 自检清单
├── SECURITY.md       # Token 与下载安全说明、漏洞私密报告方式
├── PUBLISHING.md     # 把这个文件夹变成公开仓库的完整步骤
├── RELEASE_NOTES.md  # 每个版本 Release 正文的源文本
├── docs/index.html   # 官网（GitHub Pages 直接发布这个目录）
├── tests/            # 离线单元测试：不联网、不碰个人文件
│   ├── test_ui.py
│   ├── test_core.py
│   ├── test_tui.py
│   ├── test_error_visible.py
│   ├── test_mirrors_threads.py
│   ├── test_syscert.py
│   ├── test_pager.py
│   ├── test_check_updates.py
│   ├── test_self_update.py
│   ├── test_version.py
│   ├── test_release_notes.py
│   └── __init__.py
└── .github/
    ├── workflows/ci.yml              # 3.10/3.11/3.12/3.13 跑测试 + Windows 冒烟
    ├── PULL_REQUEST_TEMPLATE.md
    └── ISSUE_TEMPLATE/               # 问题反馈 / 功能建议 两个模板
```

运行后会自动生成这几个本地文件，都不需要提交：`favorites.json`、`config.json`、`.github_token`、`crash.log`。

## 开发与测试

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests        # 310 个用例，全程离线（GUI 测试用 offscreen）
```

测试不会打 GitHub API（网络用假响应），也不会读写你的 `favorites.json`（落盘指向临时目录）。
改代码前建议先读 `CONTRIBUTING.md` 的代码约定；要发布则按 `PUBLISHING.md` 一步步来。

> 🏫 作者是一名中学生，白天上课，晚上写代码。
> 如果更新慢了，那肯定是在赶作业 😂。欢迎各路大佬提交 Issue 或 PR 一起完善这个项目！
> 觉得好用就点个 Star ⭐ 吧，你的 Star 就是我肝代码的动力！
## 常见问题

**Q：报 `SSL 证书校验失败`？**
本机有代理工具（Watt Toolkit / SteamTools、Charles、Fiddler、企业网关等）对 HTTPS 做中间人。程序启动时通过 `truststore` 让 HTTP 库**自动信任系统证书存储**，正常情况下开着代理也能用，主菜单「证书」一行会显示状态。若仍报错：确认代理工具的根证书已装进系统（而不是只装在浏览器里），或手动设置 `REQUESTS_CA_BUNDLE` 指向它的 `.pem` 文件。关掉代理工具通常也能立刻恢复。

**Q：`该 release 没有任何资产文件`？**
不是 bug。有些项目（例如 VS Code）只发布 tag，安装包放在自己官网；也有项目把资产挂在别的 release 上。程序此时会列出 Release 发布页、GitHub 主页和作者官网供你跳转。也可以试试 `python cli.py owner/repo --no-latest` 看历史 release。

**Q：为什么 `latest` 拿到的不是我想的那个版本？**
GitHub 的 `releases/latest` 会排除草稿（draft）与预发布（prerelease）。若作者只发了预发布，就会 404，此时用 `--no-latest` 查看完整列表。

**Q：搜出来的仓库不相关？**
搜索用了 `in:name` 限定，只匹配仓库名并按星标从高到低排序，因此热门项目一定排在前面。想更精准，直接输入 `owner/repo`。

**Q：终端里颜色是一串 `\033[31m`？**
Windows 7/8 的旧控制台不支持 ANSI。Windows 10 1511+ 会自动启用虚拟终端；若仍在旧环境，程序检测到后会输出纯文本。也可以显式设置 `NO_COLOR=1` 关闭颜色。

**Q：`favorites.json` 要提交吗？**
不要。它是你的个人数据，已写进 `.gitignore`。想分享清单请手动复制内容或另建 `favorites.example.json`。

**Q：能记住我选的下载目录吗？**
能。下载时选 3「换一个位置并记住」即可写进 `config.json`；想撤销就选 4「恢复系统默认下载目录」，或者直接删掉 `config.json` 里的 `download_dir` 一项。

**Q：下载一半网络断了怎么办？**
程序支持断点续传：中断时会保留 `.part` 和进度记录，下次重跑同一个下载只补未完成的段（分段下载）或从断点接着下（单流）。只有链接失效、返回网页、字节数不符这类永久性失败才会清掉临时文件。同名文件也不会覆盖，会自动加 `(1)` 后缀。

**Q：能不能不装第三方库？**
不能。终端菜单依赖 `requests`（GitHub API）、`httpx`（下载与测速）、`truststore`（系统证书）三个库；GUI 另需 `PySide6`；`textual` 只服务可选的全屏 TUI。`pip install -r requirements.txt` 一句装齐。只跑终端版可以不装 PySide6 和 textual。

**Q：程序会偷偷自己更新吗？**
不会。自更新只挂在「检查更新」这一步后面：你不点它，程序不会去查自己的新版本。点了也会依次问你「是否下载安装包」和「是否直接运行安装包」，任意一步选否都只是把文件留在下载目录里。文本菜单路径确认后走 `/VERYSILENT` 静默安装，全屏界面则弹出正常的安装向导——两种都会写明装了哪个版本。

**Q：开着 Watt Toolkit 报 `InvalidURL: Invalid port`？**
这是 v2.0.0 修掉的坑：代理工具会把 `[::1]`、`::1` 这类 IPv6 字面量写进 `NO_PROXY`，httpx 0.28 拿它当 URL 解析就直接抛异常，导致测速和下载全线失败。现在程序构造下载客户端时会临时忽略这些无法解析的条目，构造完立刻还原环境变量。升级到 v2.0.0 即可，不需要你改系统代理设置。

**Q：程序显示自己是 `V0.0.0`，或永远提示有更新？**
版本号来自程序目录里的 `version.txt`（唯一真相源，源码里不写死）。这个文件丢了或内容没有数字，就会回退成 `V0.0.0`——任何真实 Release 都比它新，于是每次都提示更新。便携版请确认 `GH Downloader GUI.exe` / `GH Downloader TUI.exe` 和 `_internal/` 留在同一目录；`_internal\version.txt` 里应该是当前版本号。

**Q：更新说明怎么看？**
进入仓库页后点「查看更新说明」即可全屏查看该仓库最新 Release 的更新说明：Markdown 排版，↑/↓ 滚动，ESC 返回，不跳浏览器。菜单选「检查更新」则可批量检查所有收藏仓库的版本变化。

**Q：双击 `main.py` 就闪退，什么报错都看不到？**
先别双击 `.py`：文件关联可能被 IDE 接管（我机器上就指向了 PyCharm），而且窗口关闭时错误信息会一起消失。三种正确打开方式：

1. **双击 `StartTUI.bat`**（推荐新手）——它会把控制台切到 UTF-8、切到脚本所在目录，自己找一个能用的 Python，`requests` 没装时按 `requirements.txt` 补装一次，再运行 `main.py`；结束时报错信息留在窗口里等你按键。想开图形界面就双击 `StartGUI.bat`。
2. **在终端里运行**，输出不会消失：
   ```
   cd /d 你的路径\gh-release-helper
   python main.py
   ```
3. 崩溃时的完整 traceback 会追加进同目录的 **`crash.log`**，随时可以翻。发 issue 时请把这个文件的内容一起贴出来。

顺带说明：程序启动时会把标准输出强制成 UTF-8。中文 Windows 控制台默认是 GBK（cp936），旧版本在打印 emoji 时会抛 `UnicodeEncodeError` 直接闪退——现在既不会崩，也不会再吞掉字符。

**Q：`StartTUI.bat` / `StartGUI.bat` 里的提示为什么是英文？**
因为它们在 `chcp 65001` 之后被执行，而 cmd.exe 是按字节偏移重读批处理的：一行里只要出现中文，行就可能从中间被切开，后半截会被当成命令执行（本机实测过：`'往' is not recognized as an internal or external command`）。所以这类启动脚本刻意只写 ASCII，中文提示全部交给 Python 打印。改它们之前先看 `CONTRIBUTING.md`。

**Q：报错信息会不会一闪而过？**
不会，三层都做了处理：

| 场景 | 现在的行为 |
| --- | --- |
| 启动就跑不起来（Python 太老、`requests` 没装） | `bootstrap.py` 打印中文说明 + 写 `crash.log` + 等按回车；`StartTUI.bat` / `StartGUI.bat` 还有一道 `pause` |
| 菜单里操作失败（仓库不存在、限流、SSL、下载中断） | 错误作为提示条显示在菜单顶部，**重画菜单后依然在**，直到你做下一个动作才消失；不会为它多按一次回车 |
| 没预料到的崩溃 | 完整 traceback 打印 + 追加进 `crash.log` + 等按回车才退出 |

只有在真正有人对着键盘时才会等按键；管道、脚本喂输入、CI 里会直接返回，不会卡住。

**Q：`crash.log` 里会有什么敏感内容吗？**
只有报错文本、时间戳和 Python 版本，不含 Token（Token 不经过打印路径）。贴出来之前自己扫一眼即可。

## 已知限制

- **`latest` 不等于最后一个 release**：GitHub 的 `releases/latest` 排除草稿与预发布，作者只发预发布时会 404，请用 `python cli.py owner/repo --no-latest`。
- **有些项目不在 Release 里放包**：例如 VS Code 只打 tag，安装包挂在自己官网，资产列表就是空的——程序此时给跳转链接，不会假装下载成功。
- **完整性只按字节数核对**：分段下载收尾会校验总字节数、续传会核对 ETag / Last-Modified，但不校验 SHA-256，也不做代码签名验证。对来源敏感的文件，请自己核对官方校验值。
- **走镜像 = 文件经过第三方服务器**：镜像线路的可用性由公共代理决定，理论上可被替换。默认走直连，镜像白名单固定 6 个，终端不接受临时输入的镜像地址。
- **从安装目录运行时不能自我覆盖**：`GH Downloader GUI.exe` / `GH Downloader TUI.exe` 正在跑，新版本安装包无法覆盖它。程序会先把新版本号写回 `version.txt`，再让你关闭后手动完成安装。
- **限流是真会撞的**：匿名 60 次/小时，一次批量检查收藏就要打好几个请求。超过 40 个收藏会直接拒绝，30 个以上会先问你一句——这不是 bug，是防止你的配额被一次操作清空。

## License

MIT，见 `LICENSE`。你可以自由使用、修改、再分发，保留版权声明即可。
想换成 Apache-2.0 或 GPL-3.0，改 `LICENSE` 与本段，并按 `PUBLISHING.md` 第 2 步的说明替换版权持有人。
