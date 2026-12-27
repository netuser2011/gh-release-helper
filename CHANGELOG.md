# 更新日志

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循
[语义化版本](https://semver.org/lang/zh-CN/)。

## [2.2.0] - 2026-12-27

### 新增

- **GUI 「历史记录」标签页（重点）**：顶部标签栏新增「历史记录」标签，位置在收藏夹右侧、设置左侧。每次下载成功落盘后自动记入 `history.json`（含文件名、作者/仓库、星标快照、落盘路径、原始下载 URL、文件类型、下载时间），弹窗问「运行/解压/预览」时即便关掉弹窗也能事后找回。列表按时间倒序，每行显示文件名、作者/仓库、星标、下载时间，右侧操作按钮组：
  - **运行**（exe/msi 类）或 **解压**（zip 类）——复用 `post_download.launch/extract`
  - **浏览器打开**——打开该资产的 Release 页（无 URL 时回退到仓库主页）
  - **资源管理器**——在文件资源管理器中定位该文件
  - **删除**——弹框询问「同时删除原文件 / 只删历史」；原文件已不在磁盘时自动降级为「只删历史」
- **下载后写盘失败不阻塞**：历史记录写入失败只在状态栏提示，绝不影响下载本身的成功判定。
- **历史记录去重与上限**：同路径重复下载会先覆盖旧记录；最多保留 200 条，超出自动丢弃最旧的。
- **损坏自动重建**：`history.json` 损坏时改名 `.bak` 备份后重建空结构，与 `favorites.json` 行为一致。

### 变更

- **版本号升级**：`version.txt` 升至 `V2.2.0`，`pyproject.toml` / `setup-gui.iss` / `setup-tui.iss` 同步。
- **GUI 打包改 Windows 子系统**：`GHDownloader.spec` 中 GUI 变体 `console=False`（TUI 变体保持 `console=True`）。双击 GUI 不再弹黑色控制台窗口，关 GUI 也不会牵连控制台。
- **GUI 无控制台报错兜底**：新增 `gui_crash.py`，frozen 且无控制台时 `bootstrap.fatal_exit` 改用 Windows 消息框弹错误并写 `crash.log`，不再出现「报错无处显示」。
- **README 顶部加语言切换**：中文版与英文版 README 顶部新增「简体中文 · English」互链，GitHub 主页可一键切到英文版（此前主页只显示中文）。
- **类型安全扩面**：`models.py` 新增 `HistoryRecord` / `HistoryStore` TypedDict；`downloads_history.py` 纳入 mypy 检查范围；`py-modules` / CI 编译列表同步补入。

### 文档

- 中英双语 README / CHANGELOG / RELEASE_NOTES / PUBLISHING 同步到 2.2.0；新增 318 个离线测试用例（含历史记录模块与标签页断言）。

## [2.1.0] - 2026-12-26

### 新增

- **GUI 程序自动更新（重点）**：设置页顶部新增「程序版本 / 更新」区块，显示当前版本号与「检查更新」按钮。点击后后台检查本程序最新 Release；发现新版本时弹窗显示「发现新版本：旧版 → 新版」及更新说明，提供「立即下载 / 稍后下载」两个选项。下载完成后再询问是否运行安装包，从安装目录运行时给出关闭后手动安装的提示。GUI 版更新只会挑 GUI 安装包，绝不跨变体装上 TUI 版（新版本没有对应 GUI 包时明确报错，不回退）。
- **TUI 功能全面回归 GUI（重点）**：
  - **收藏夹「一键更新」**：收藏夹最右下角新增按钮，依次检查所有收藏仓库的最新 Release，状态栏实时显示进度，结束后弹窗列出「上次 tag → 最新 tag · 状态」并回写 `last_tag` 与资产缓存；完整复用终端/TUI 的 `flow_common` 限流保护（无 Token 上限 40、超 30 先确认、配额预检、0.5 秒间隔、403/429 停批）。
  - **三种下载方式**：下载区下拉可选「下载到本地 / 唤起浏览器 / 只复制链接」，与终端版一致。
  - **下载后处理**：exe/msi 下载完成询问是否运行，zip 自动解压并询问是否删除压缩包（复用 `post_download`）。
  - **查看更新说明 / 打开发布页**：下载区两个按钮，后台读取 Release 正文弹窗展示，或直接打开 Release 发布页。
  - **按类型筛选**：文件列表上方新增平台与后缀类型筛选条，按 `TYPE_ORDER` 列出每类文件数。
- **SHA-256 自动校验**：下载完成后自动查找 Release 正文或 `SHA256SUMS` / `checksums.txt` / `*.sha256` 资产中的哈希并校验；找不到时弹窗允许粘贴官方哈希或直接跳过。校验不通过时列出预期/实际哈希并询问是否删除文件，且绝不自动运行或解压。设置页「下载校验（SHA-256）」开关可一键关闭，关闭后不再检查也不再弹出。
- **路径变量展开**：下载目录支持手填 `%APPDATA%` / `%USERPROFILE%` / `~` 等变量，配合「浏览...」按钮打开系统目录选择框，终端与 GUI 共用 `downloader.expand_path()`。

### 变更

- **版本号升级**：`version.txt` 升至 `V2.1.0`，`setup-gui.iss` / `setup-tui.iss` / `pyproject.toml` 同步。
- **状态栏版本显示修正**：去掉多余的 `v` 前缀，不再出现 `vV2.0.0`。
- **筛选隐藏行不再参与下载**：`AssetTable.selected()` 跳过被筛选隐藏的行，避免误下载。

### 修复

- `set_default_download_dir()` 不再把 `%APPDATA%` 当成相对路径拼到当前目录后面。
- `pyproject.toml` 的 `py-modules` 补入 `checksum`，确保 pipx 安装不缺模块。

### 文档

- 中英双语 README / CHANGELOG / RELEASE_NOTES / CONTRIBUTING / PUBLISHING / SECURITY 与官网同步到 2.1.0；新增 310 个离线测试用例（含 checksum、GUI 更新与筛选）。

## [2.0.0] - 2026-12-20

### 新增

- **`ghd` 命令行入口**：像 `nmap` 那样装一次、到处直接 `ghd <参数>`，不用再敲 `python main.py`。参数分派集中在 `ghd.py` 的 `main()`，各界面代码各归其位。Windows 下把项目目录加入 PATH 即可用 `ghd.cmd`；也可用 `pip install -e .` 由 `pyproject.toml` 注册全局 `ghd` 命令。
- **`--f` / `--d` 直接查找与下载**：`ghd --f 关键词` 按名字查找仓库并按星标列出候选，`ghd --d user/repo` 直接进该仓库最新 Release 的下载流程；两者由 `cli.py` 的 `find()` / `download()` 实现。
- **GUI 仓库地址框改为多行**：从单行 `QLineEdit` 换成可换行的 `QTextEdit`（约 4 行高），标签说的"每行一个"现在名副其实，可一次粘多个仓库批量扫描。
- **三种界面各自独立**：`main.py`（终端文本菜单）、`tui.py`（终端全屏 TUI）、`gui.py`（桌面 GUI）、`cli.py`（查找/下载）分层，模块按需延迟导入，没装 PySide6 / textual 也不影响其他模式。
- **GUI / TUI 双发行版**：发行包按默认入口拆成两套——GUI 版双击进图形界面、TUI 版双击进终端编号菜单，各有安装版与便携版；`GHDownloader.spec` 用 `GHD_VARIANT` 环境变量切换入口与产物名。
- **`ghd` 命令行安装**：`pyproject.toml` 声明 `ghd` 控制台命令，可用 pipx 装成一条命令（`pipx install gh-release-helper`），任何目录直接 `ghd <参数>`。winget manifest 已提交 PR，但验证未通过、暂不可用。

### 变更

- **终端默认回到 v1.2.0 的编号输入方式**：源码运行默认进文本菜单，只输 1/2/3、不用鼠标点击；但功能保留当前全套（断点续传、并发分段、多线路测速、批量检查更新、程序自更新等）。全屏 TUI 改由 `--tui` 显式进入，不再是默认。
- **终端启动不再强依赖 textual**：`bootstrap` 的必需依赖从四个降为 `requests` / `httpx` / `truststore` 三个；`textual` 只服务可选的 `--tui`，`PySide6` 只服务 `--gui`。
- **版本号升级**：`version.txt` 为唯一真相源，本次升至 `V2.0.0`，打包与 installer 配置同步。

### 文档

- README / CONTRIBUTING / PUBLISHING / SECURITY 与官网按当前代码重写：新增 `ghd` 用法与 PATH 配置、界面分层说明，去掉"全屏 TUI 为默认"的旧表述。
- 更新日志补齐本版本，Release 正文同步到 `RELEASE_NOTES.md`。

## [1.3.1] - 2026-11-24

### 变更

- **两种界面的菜单编号统一**：`GHR_NO_TUI` / 管道 / CI 下的文本菜单此前是「4 退出、5 检查更新、0 配置 Token」，与全屏 TUI 的「4 检查更新、5 配置 Token、0 退出」互相打架——同一个数字在两个界面干不同的事。现在两套界面同一个数字做同一件事，状态行、限流提示、Token 引导里的「按 0 配 Token」一律改成按 5，CI 的 Windows 冒烟也随之改喂 `0`。
- 资产类型的优先展示表去掉 `mas` / `kmassix` 两个实际不存在的后缀；没列到的后缀仍按数量排在常见类型之后，筛选行为不变。

### 改进

- **启动依赖检查对齐 requirements.txt**：`bootstrap` 现在检查 requests / httpx / textual / truststore 四个依赖，缺哪个报哪个，不再进菜单后才发现缺库。
- **批量检查配额的预检只查一次**：`/rate_limit` 在进入循环前查一次、循环内本地递减，不再每个仓库各打一次（行为不变，少一半网络往返）。

### 修复

- 修复开着代理工具时下载全线失败：代理工具常把 IPv6 字面量（`[::1]`、`::1`）写进 `NO_PROXY`，而 httpx 0.28 会把每一项当 URL 解析并抛 `InvalidURL: Invalid port`，导致线路测速和终端下载一个都跑不起来。现在构造 httpx 客户端的期间临时清洗 `NO_PROXY`，构造完立刻还原环境变量，`requests` 那条路径不受影响。
- 修复 TUI「检查更新」遇到大量收藏时静默裁剪的问题：未配 Token 超过 40 个原本一声不响地只查前 40、超过 30 个不问就砍到 30，与 CLI 菜单「直接拒绝 / 先问一句」的行为不一致。现在两条界面共用 `flow_common.plan_favorite_check`，拒绝条件、确认弹窗与提示文案完全一致（确认必须发生在主线程，所以 TUI 改为先算目标再起后台请求）。
- 修复发布产物不可复现：`GHDownloader.spec` 此前是单文件打包、既不带 `version.txt` 也与实际发布的 onedir 目录布局不符（照着它打包会得到 `_internal` 里缺版本文件、程序自认 `V0.0.0`、永远提示有更新的包）。现在只保留一份与线上产物一致的 spec，并删掉遗留的 `ghfind.spec`。
- 修复三个受版本控制的文件写死本机用户名与桌面路径（`GHDownloader.spec` 的图标、`ghfind.spec` 的图标、`setup.iss` 的打包源目录）：一律改成相对仓库根目录的路径，换机器不用改任何文件；`PUBLISHING.md` 第 0 步那条「不能写死本机用户名」的自检此前漏了 `*.spec` / `*.iss`，一并补上。
- 修复 TUI「检查更新」没有限流保护的问题：无 Token 40 个上限、有 Token 30 个裁剪、0.5 秒间隔、低配额提前停止、403/429 停批现在与 CLI 菜单共用 `flow_common.iter_favorite_repos`，两条路径同一套保护。
- 修复并发测速 `probe_lines` 超时/异常路径：`done` 中带异常的任务不再裸 `result()` 抛穿下载流程（转成该线路的「测速异常」明细），未完成任务的取消也等到 `asyncio.wait` 收尾，不再留「Task was destroyed」告警。
- 修复资产文件名命中 Windows 保留设备名（CON / NUL / COM1 等）时 `open()` 直接失败的问题：净化后的名字带这些保留名时自动加下划线。
- 修复 TUI 自更新只认 exe 的问题：现在与 CLI 共用 `self_update.pick_installer`，没有 Setup.exe 时 zip 也能兜底。
- 修复 `version.py` 文档字符串里残留的旧键位（「终端按 5 自动更新」）：自更新在两套界面里都挂在菜单 4「检查更新」后面。

### 文档

- README 按当前代码重写：补齐「程序自更新」与「两套界面同一套键位」两项能力，新增环境变量表（`GITHUB_TOKEN` / `GHR_DOWNLOAD_DIR` / `GHR_THREADS` / `GHR_NO_TUI` / `NO_COLOR` / `FORCE_COLOR` / `REQUESTS_CA_BUNDLE`）和本地文件表（含版本真相源 `version.txt`、断点续传的 `.part` / `.part.meta`、损坏收藏的 `.bak` 备份），并加上「已知限制」一节——不校验 SHA-256、从安装目录运行时无法覆盖自身、镜像线路经过第三方服务器，都写明白。
- 隐私说明不再写「不会自动更新」：v1.3.0 起自更新是真实功能，改为写清它只在用户点「检查更新」后触发、下载与安装各需一次确认。
- 项目结构补上 `GHDownloader.spec`、`setup.iss`、`icon.ico`、`docs/index.html`、`RELEASE_NOTES.md`，`downloader.py` 的职责描述去掉实际由 `post_download.py` 承担的下载后处理。
- 官网新增三张功能卡（代理工具兼容、程序自更新、报错不闪退），文案与代码一致。
- 更新日志里 v1.1.0 / v1.1.1 的发布日期按 GitHub 实际发布时间订正（原为 2025-06-15 与 2026-11-21）。

## [1.3.0] - 2026-11-22

### 新增

- **Textual 全屏交互界面（TUI）**：主菜单、搜索、仓库、资产、下载、收藏、检查更新、更新说明全部改为可点击/方向键操作的全屏页面，带顶部状态行与底部键位提示；网络请求走后台 worker，界面不再卡住。
- **按类型分组筛选资产**：Release 资产先按 ZIP / EXE / MSI / TAR / APK 等后缀分组，目录里只列类型，选一种类型后再列该类型下的具体文件，不再一次刷出几十条链接。
- **下载方式三按钮**：「在终端下载到本地 / 用系统浏览器下载 / 只打印下载链接」三个按钮，点一下即可，不需要再输 1/2/3。
- **下载进度与线路测速可视化**：终端下载页展示 7 条线路的测速结果与自动选中的线路，下载中用进度条 + 实时速度文本显示进度（进度走 `progress_hook` 注入，不再被全屏缓冲区吞掉）。
- **下载后处理**：安装包（exe/msi 等）下载完成后弹窗询问是否直接运行，选是就启动安装向导；zip 下载完成后自动解压到同名文件夹，并询问是否删除压缩包。不写回本程序版本号，也不复用自更新的同步输入。
- **可复制的下载链接页**：点「只打印下载链接」打开独立页面，输入框展示完整 URL，可框选后 Ctrl+C，也有「复制到剪贴板」按钮与明确反馈；不再写入被弹窗遮挡的主界面提示条。
- **收藏删除**：收藏列表新增「删除选中收藏」按钮，二次确认后删除并刷新列表与顶部计数；收藏为空时显示空态。
- **统一返回入口**：所有页面顶部都有「← 返回上一级」按钮，同时保留 ESC 键返回。
- **mypy 类型检查**：新增 `pyproject.toml`，CI 增加渐进式类型检查，先覆盖 `github_api.py` / `downloader.py` / `version.py` / `favorites.py` 四个核心模块。

### 改进

- **下载提速与稳定性**：测速排除首字节延迟（高延迟链路不再被误判成慢线路）；默认并发 4→8 路、上限 8→16 路，分段门槛 2 MB→512 KB，读取块 64 KB→256 KB，并跳过 httpx 解码层；并发被代理/镜像限制时自动回退单流，不再直接失败。
- **打包与文档**：安装脚本与便携版统一命名为 `GHDownloader-Windows-V1.3.0-Setup.exe` / `.zip`。

### 修复

- 修复全屏界面下下载进度条被屏幕缓冲区吞掉、下载完成后只返回资产页看不到速度的问题。
- 修复「只打印下载链接」点击后没有任何输出的问题。
- 修复搜索结果出来后焦点仍在输入框、不能直接回车进入仓库页的问题。
- 修复弹窗覆盖时刷新主界面状态行抛 `NoMatches` 导致后台任务异常的问题。

## [1.2.0] - 2026-11-21

### 新增

- **菜单 5「检查更新」**：批量检查收藏仓库的最新 Release，展示上次/最新 tag 与更新摘要，结束后回写 tag 与资产缓存；内置无 Token 上限、>30 确认、低配额提前停止与 403/429 限流中断。
- **更新说明全屏查看**：搜索结果输入 `d` + 编号（如 `d3`）即可在新窗口查看该仓库 Release 的 Markdown 正文，↑/↓ 滚动、Q 返回，不跳转浏览器。

### 改进

- **rich 渲染界面**：表格、横幅与进度条改用 rich，自动列宽与中文/emoji 对齐更稳；更新说明由 rich Markdown 排版。
- **truststore 信任系统证书**：用 `truststore.inject_into_ssl()` 替代手写证书导出合并，开代理不再报 SSL 错误；已设 `REQUESTS_CA_BUNDLE` 时不覆盖。
- **downloader 重写为 asyncio + httpx**：删掉 threading/ThreadPoolExecutor/Lock，测速与分段下载改用 `asyncio.gather`；进度条交给 rich，代码量比原先少 30%。新增 `httpx` 依赖（`requests` 仍用于 GitHub API）。

## [1.1.1] - 2026-11-19

### 新增

- **Windows 安装版（Inno Setup）**：提供 `GHDownloader-Windows-V1.1.1-Setup.exe`，双击安装，
  自动创建桌面/开始菜单快捷方式，在「已安装的应用」中注册卸载项。无需 Python。
- **便携版重新打包**：主程序由 `ghfind.exe` 更名为 `GH Downloader.exe`，
  统一使用自定义应用图标（深色终端风格 + 绿色下载箭头）。
- **命令行下载入口**：README 与官网均提供 `wget` 一行命令直接下载安装版。
- **Winget 分发（进行中）**：向 `microsoft/winget-pkgs` 提交了 `netuser2011.GHDownloader`
  的收录 PR（[winget-pkgs#484224](https://github.com/microsoft/winget-pkgs/pull/484224)）。
  该 PR 已关闭、清单未合入主干，因此 **`winget install` 目前还装不到**；后续版本会重新提交。

### 改进

- 官网（GitHub Pages）主按钮改为直接下载安装版，不再跳转 Release 页面。
- README「安装」章节重写：安装版 / 便携版放前面，源码运行降为开发者选项。
- 版本标识统一为 v1.1.1，消除之前 V1.0.0 / V1.1.0 混用问题。

---

## [1.1.0] - 2026-11-18

### 新增

- **断点续传**：下载中断（断网 / Ctrl+C）不再删除半截文件，而是用 `.part` +
  `.part.meta` 记录已完成的字节与分段，下次重跑同一个下载只补未完成的部分。
  URL、总长、ETag / Last-Modified 任一不符就从头下载，避免文件更新后串味。
  永久性失败（HTTP 错误、返回网页、字节数不符）仍会清理干净。
- **无资产时的网页跳转**：Release 没有资产时不再只打印一句话就结束，而是列出
  Release 发布页、GitHub 仓库主页和作者填的项目官网供跳转；搜索选中仓库后也会
  先问一句是直接下载还是去网页看看。
- **自动信任系统证书**：启动时把 certifi 与 Windows 系统证书（含 Watt Toolkit /
  SteamTools 等代理工具装的根证书）合并去重，写到 `~/.gh-release-helper/ca-bundle.pem`
  并设置 `REQUESTS_CA_BUNDLE`，开着代理工具也不再报 SSL 错误。只用标准库 `ssl`，
  不新增依赖；已设置该环境变量时不覆盖，导出失败静默降级。主菜单状态行显示证书状态。
- **终端下载多线程分段**：文件 ≥ 2 MB 且服务器支持 `Range` 时切成 4 段并发下载
  （`GHR_THREADS` 可调到 1-8，超出会夹住）。各段只写自己那段偏移，收尾按总字节数核对；
  任何一段失败或字节数对不上，都删掉 `.part` 重新来过，不会留下半截安装包。
- **7 条线路与自动测速**：白名单 `downloader.MIRRORS` 里放 1 条直连 GitHub + 6 个公共镜像
  （`ghproxy.net`、`gh-proxy.com`、`ghfast.top`、`gh-proxy.org`、`gh-proxy.eu.org`、
  `ghp.keleyaa.com`），全部强制 `https://`，终端不接受临时输入的镜像地址。选自动测速时
  每条并发拉前 128 KB 比吞吐，表格按快慢排序并标出「◀ 已选中」；手动指定某条则跳过测速直接走。
  一条都不通时把 7 条各自的失败原因逐行列出，而不是闷头等到超时。
- **测速是并发跑的**：七条线路串行测最坏要等 7 × 超时，界面像卡死；改成一起发，
  整体只等 8 秒左右，没返回的线路记成「测速超过 N 秒未返回」，剩下的照常参与比较。
- **`downloader.fetch()`**：终端下载的统一入口，自己决定走多线程还是退回单流，
  返回（文件, 实际方式），界面层不再关心分段细节。

### 变更

- **下载方式从四项减成三项**：终端下载到本地 / 唤起浏览器下载 / 只打印下载链接。
  原来第一项是「唤起浏览器 + 本地直接下载」，同一个文件要下两遍——
  有 issue 说这是成事不足败事有余，现在一项只做一件事。
- 原「只下载到本地」升级为带测速与并发的终端下载，因此不再需要单独的选项；
  「只用浏览器打开」和「只打印链接」保留为第 2、3 项。

### 安全

- 镜像前缀强制 `https://`，线路 id 只认白名单，终端不接受临时输入的镜像地址。
  走镜像时文件确实经过第三方服务器、理论上可被替换，这一取舍在 README 与 SECURITY
  里都写明了；默认仍是直连，任何时候都能手动指定。
- 系统证书信任只纳入这台电脑**已受信任**的 CA（等价于浏览器的信任决策），
  不降低安全基线；bundle 写到用户自己的 `~/.gh-release-helper/`，
  不写程序目录、不写死本机路径，打包后分发到别的电脑也能各自独立工作。
- 断点续传的 `.meta` 记录 URL / 总长 / ETag，文件更新后不复用旧进度，
  避免把新文件的内容写到旧文件的偏移上。

## [1.0.0] - 2026-11-17

第一个可以公开发布的版本：从「拿链接」升级到「在终端里把整件事办完」。

### 新增

- **交互式主菜单**：`1 搜索仓库 / 2 查看收藏 / 3 添加收藏 / 4 退出` 四项，全程编号操作，
  不需要记住任何命令行参数。
- **按名字搜索仓库**：只输入仓库名关键词，GitHub Search API 按星标排序列出候选
  （作者/名字、星标、语言、简介），输入编号即可选中，不用再先查作者是谁。
- **收藏夹持久化**：以 `作者名/仓库名` 为键写入 `favorites.json`，同时记下星标、简介、
  最近一次看到的 tag 与资产清单；`owner` 或 `repo` 大小写不同也视为同一条，不会重复。
- **两种下载方式**：`webbrowser` 唤起系统默认浏览器，和 `requests` 流式直接落盘（带
  百分比 / 速度 / 剩余时间的单行进度条），也可以只用浏览器或只打印链接。
- **下载目录可选**：下载前四选一——用当前默认目录、仅本次换目录、换目录并永久记住
  （写进 `config.json`）、恢复系统默认下载目录；路径支持 `~` 与相对路径。
- **按类型筛选**：先问 ZIP 还是 EXE，其余类型（MSI、DMG、DEB、AppImage…）按资产里实际
  出现的扩展名动态补上，最后一项永远是「全部」。
- **命令行模式 `cli.py`**：不进菜单，一条命令打印全部链接，支持 `--ext`、`--no-latest`、
  `--limit`、`--token`、`--token-url`。
- **一步直达**：`python main.py files-community/Files` 直接进资产页；
  `python main.py files` 先搜索再选编号。
- **Token 引导配置**：首次运行无 Token 时会问一句，粘贴后写入本地 `.github_token`
  （POSIX 下权限 600），源码里不出现任何真实 Token。
- **菜单 `0` 一键跳到 Token 页面**：打印 GitHub 官方创建页地址（链接里已带上
  `scopes=public_repo&description=gh-release-helper`），确认后交给系统浏览器打开；
  粘贴回来只存本地 `.github_token`，屏幕上不再回显一遍，本次运行立即生效不用重启。
  细粒度 Token 页面和撤销页面的地址也一并给出来。
- **`python cli.py --token-url`**：不进菜单也能拿到创建页地址，远程帮别人排障时用得上；
  这条只打印地址，不读也不写 Token。
- **限流提示照着做就行**：`API 调用已达上限` 现在直接附上可点开的 Token 页面链接和
  「菜单里按 0」，不再只说一句「配置 Token 可提升限额」。
- **`Run.bat`**：双击启动。先把控制台切到 UTF-8、切到脚本所在目录，再自己找一个能用的
  Python（`py -3` 优先、`python` 兜底，都靠运行时判断 `errorlevel`），`requests` 缺失时按
  `requirements.txt` 补装，最后 `pause` 停窗。文件本身刻意只写 ASCII，中文提示全部由
  Python 打印。
- **离线单元测试**：`tests/` 下 100+ 个用例，不联网、不碰项目里的个人文件，
  `python -m unittest discover -s tests` 一句跑完。

### 修复

- **中文 Windows 控制台闪退**：控制台默认代码页 cp936（GBK），打印 emoji 会抛
  `UnicodeEncodeError` 直接退出。启动时把标准输出/错误重设为 UTF-8
  （`errors="replace"` 兜底），彻底消除这一类崩溃。
- **报错一闪而过**：
  - 主流程抛异常后立刻重画菜单，而重画的第一件事就是清屏，错误信息出现的同一瞬间被抹掉。
    现在错误会作为提示条在清屏之后重新贴回菜单顶部，看完之前不会被刷掉。
  - Python 版本过低、`requests` 未安装这两类早期失败，原来走 `sys.exit(消息)`，双击运行时
    窗口和消息一起消失。现在统一由 `bootstrap.py` 打印说明、写入 `crash.log`、等用户按键。
  - 任何没预料到的异常都会打印完整 traceback、追加进 `crash.log`，并要求按回车才退出。
- **表格错位**：中英文与 emoji 混排时按显示宽度（东亚全角字符与 emoji 记 2 列）对齐。
- **`NO_COLOR=0` / `FORCE_COLOR=0`** 被当成「开启」处理；现在只认非零值。
- **保存失败留下临时文件**：`favorites.json` 与 `config.json` 的原子写入在失败时清掉
  `.tmp`，不再留下垃圾文件。
- **命令行模式下 Ctrl+C 甩 traceback**：改为可读提示，退出码 130。
- **无效菜单编号要白按一次回车**：现在只重画菜单，直接回车也当作刷新。
- **`Run.bat` 里 `where python` 兜底不生效**：`if errorlevel 1 (...)` 块内写 `%errorlevel%==0`
  时，变量在解析阶段就被替换成固定值，运行时判断的其实是旧码。改成标签跳转 +
  运行时 `if errorlevel 1 goto`，Python Launcher 不存在时能正确落到 `python`。
- **`Run.bat` 里的中文把命令行劈开**：`chcp 65001` 之后 cmd.exe 按字节偏移重读批处理，
  含中文的行会从中间断开，后半截被当成命令执行（实测出现 `'往' is not recognized as an
  internal or external command`，以及 `rlevel` / `ython` / `fined` 之类的碎片）；另一行中文
  `echo` 还把 ERRORLEVEL 留在 1，于是「依赖安装失败」分支凭空触发。现在整个文件只用
  ASCII，中文提示一律由 Python 输出，并用 `.editorconfig` 锁定 CRLF。

### 安全

- Token 一律来自外部（`--token` > 环境变量 `GITHUB_TOKEN` > `.github_token`），
  三个个人数据文件全部写进 `.gitignore`。
- 菜单 `0` 与首次启动的引导都不会把用户粘贴的 Token 再打印一遍，也不写进 `crash.log`；
  它打开的是 GitHub 官方页面，链接里只有权限范围和本项目名字，不含账号或本机信息。
- 发布文档里不再出现本机用户名和家目录绝对路径：`PUBLISHING.md` 的路径统一写成
  `你的路径/gh-release-helper`，`icacls` 示例改用 `$env:USERNAME`，
  测试与工具缓存目录补进 `.gitignore`。
- 资产文件名做净化：只取最后一段并剔除非法字符，`../../etc/passwd` 这类恶意名字只会
  变成目录里的 `passwd`，无法路径穿越。
- 下载先写 `.part`，校验字节数一致后再改名；中断、超时、Ctrl+C 都会删掉半截文件。
- 移除面向特定下载工具的措辞，改为通用的「只打印下载链接，你可以粘到任何下载工具」。

### 已知限制

- `releases/latest` 不含草稿与预发布：作者只发预发布时会 404，请用
  `python cli.py owner/repo --no-latest`。
- 部分项目（如 VS Code）只发布 tag，安装包放在自己官网，资产列表会是空的。
- 本机若有 HTTPS 中间人代理（SteamTools、Charles、企业网关），SSL 校验会失败，
  需要把它的根证书通过 `REQUESTS_CA_BUNDLE` 交给 requests，详见 README 常见问题。

[Unreleased]: https://github.com/netuser2011/gh-release-helper/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/netuser2011/gh-release-helper/compare/v1.3.1...v2.0.0
[1.3.1]: https://github.com/netuser2011/gh-release-helper/compare/v1.3.0...v1.3.1
[1.3.0]: https://github.com/netuser2011/gh-release-helper/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/netuser2011/gh-release-helper/compare/v1.1.1...v1.2.0
[1.1.1]: https://github.com/netuser2011/gh-release-helper/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/netuser2011/gh-release-helper/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/netuser2011/gh-release-helper/releases/tag/v1.0.0
