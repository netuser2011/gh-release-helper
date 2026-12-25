# GH Downloader v2.1.0

> **自动更新进 GUI，TUI 全部功能回归 GUI。** 这一版把桌面图形界面补齐到与终端版同样的能力，并加上了真正的 SHA-256 校验。

v2.0.0 把界面分成了 GUI / TUI 两套发行版，但 GUI 当时缺少程序自更新、收藏夹批量更新、三种下载方式等能力。v2.1.0 把这些功能全部搬进 GUI，同时补上了下载完整性校验，并修掉若干真实使用中暴露的问题。

---

## 本版亮点

- **GUI 自动更新（重点）**：设置页顶部显示当前版本号 + 「检查更新」按钮。点一下后台检查，发现新版弹窗显示「发现新版本」和更新说明，给「立即下载 / 稍后下载」两个选项；下完再问是否安装。GUI 版只更新 GUI 版，不会误装 TUI 版。
- **收藏夹「一键更新」（重点）**：收藏夹右下角按钮，依次检查所有收藏仓库的最新 Release，实时显示进度，结束后列出「上次 tag → 最新 tag」并回写缓存。沿用终端版全套限流保护。
- **TUI 功能全部回到 GUI**：三种下载方式（本地 / 浏览器 / 复制链接）、下载后处理（运行安装包 / 解压 zip / 删包）、查看更新说明、打开发布页、按类型筛选，一个不落。
- **SHA-256 自动校验**：自动从 Release 正文或校验文件查哈希并验证；找不到可手动输入或跳过；不通过时提示并拒绝自动运行；设置里可一键关闭。
- **路径变量**：下载目录支持 `%APPDATA%` / `~` 等变量，配合「浏览...」按钮像普通软件一样选位置。

---

## 下载

按需选一种界面版本（功能完全一致，只是默认入口不同）：

| 版本 | 安装版 | 便携版 | 适合谁 |
| --- | --- | --- | --- |
| **GUI 版**（图形界面） | `GHDownloader-GUI-V2.1.0-Setup.exe` | `GHDownloader-GUI-Windows-V2.1.0.zip` | 喜欢鼠标点选、图形化操作 |
| **TUI 版**（终端编号菜单） | `GHDownloader-TUI-V2.1.0-Setup.exe` | `GHDownloader-TUI-Windows-V2.1.0.zip` | 习惯键盘输编号、终端工作流 |

- **安装版（推荐）**：双击运行，自动配置桌面/开始菜单快捷方式与卸载项。
- **便携版**：解压即用，删除目录即卸载，无残留。

四者均无需安装 Python。官网 <https://netuser2011.github.io/gh-release-helper/> 提供同源直链下载，点一下直接开始。

### 命令行下载（wget / curl）

```bash
# GUI 版安装程序
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-GUI-V2.1.0-Setup.exe"

# TUI 版安装程序
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-TUI-V2.1.0-Setup.exe"
```

> 便携版把上面文件名里的 `-Setup.exe` 换成 `-Windows-V2.1.0.zip` 即可。

---

## 命令行安装 `ghd`（pipx）

想要像 `apt install` 那样一条命令装好，再直接 `ghd <参数>`？用 **pipx** 最省事——它给命令行工具建隔离环境，自动把 `ghd` 注册到 PATH，不污染系统 Python：

```powershell
python -m pip install --user pipx
python -m pipx ensurepath          # 重开终端生效
pipx install gh-release-helper    # 上架 PyPI 后可用
```

装好后新开一个终端，任意目录直接：

```bash
ghd                      # 终端文本菜单（输入 1/2/3）
ghd --f 关键词            # 查找仓库，按星标列出候选
ghd --d user/repo        # 下载该仓库最新 Release 资产
ghd --help               # 查看全部参数
```

需要图形界面 / 全屏 TUI 时补依赖：`pipx inject gh-release-helper PySide6`（GUI）、`pipx inject gh-release-helper textual`（全屏 TUI）。

> **说明**：包上架 PyPI 前，`pipx install gh-release-helper` 还搜不到；可临时从本地目录装 `pipx install C:\path\to\gh-release-helper`。winget 包（PR #512361）验证未通过，暂不可用；上面的安装包/便携版不受影响。

---

## 本版变更（完整）

### 新增

- **GUI 程序自动更新**：设置页「程序版本 / 更新」区块、当前版本号、「检查更新」按钮、发现新版本弹窗（立即下载 / 稍后下载）、下载后安装引导；按界面变体严格挑安装包，GUI 绝不会更新到 TUI 版。
- **收藏夹「一键更新」**：依次检查所有收藏仓库的最新 Release，实时进度与结果汇总，回写 `last_tag` 与资产缓存，复用 `flow_common` 限流保护。
- **GUI 三种下载方式**：下载到本地 / 唤起浏览器 / 只复制链接。
- **GUI 下载后处理**：安装包询问是否运行、zip 自动解压并询问删包。
- **GUI 查看更新说明 / 打开发布页**：后台读取 Release 正文弹窗展示，或打开 Release 页面。
- **GUI 按类型筛选**：平台 + 后缀类型筛选条，按 `TYPE_ORDER` 显示每类文件数。
- **SHA-256 自动校验**（`checksum.py`）：自动查正文/`SHA256SUMS`/`checksums.txt`/`*.sha256`，找不到可手动输入或跳过；不匹配提示删除且禁止自动运行/解压；设置里可一键关闭。
- **路径变量展开**（`downloader.expand_path`）：支持 `%VAR%` 与 `~`，终端与 GUI 通用。

### 变更

- `version.txt` 升至 `V2.1.0`，`setup-gui.iss` / `setup-tui.iss` / `pyproject.toml` 同步。
- 状态栏版本号去掉多余 `v` 前缀。
- `AssetTable.selected()` 忽略被筛选隐藏的行。

### 修复

- `set_default_download_dir()` 正确展开 `%APPDATA%` 等变量，不再拼成相对路径。
- `pyproject.toml` 的 `py-modules` 补入 `checksum`。

### 测试与文档

- 310 个离线单元测试全部通过（新增 checksum、GUI 更新与筛选测试）。
- 中英双语文档与官网同步到 2.1.0。

---

## 安装说明

**安装版（推荐）：**

1. 双击对应版本的 `GHDownloader-*-V2.1.0-Setup.exe`
2. 按向导选择安装路径（默认装到当前用户的程序目录）
3. 完成后桌面与开始菜单各有一个快捷方式
4. 卸载：设置 → 应用 → 已安装的应用 → 搜索 "GH Downloader" → 卸载

**便携版：**

1. 解压 ZIP 到任意目录
2. 双击 `GH Downloader GUI.exe` 或 `GH Downloader TUI.exe` 即可运行
3. 删除该目录即为卸载，无残留

> 注意：exe 与 `_internal/` 文件夹需保持在同一目录，不要单独移动 exe。
> `_internal\version.txt` 是版本号的唯一真相源，删掉它程序会认为自己是 `V0.0.0` 并一直提示更新。

---

## 从源码运行

需要 Python 3.10+ 和 `requests` / `httpx` / `truststore`（GUI 另需 `PySide6`，全屏 TUI 另需 `textual`）：

```bash
git clone https://github.com/netuser2011/gh-release-helper
cd gh-release-helper
pip install -r requirements.txt
ghd                      # 终端文本菜单（先把项目目录加入 PATH），或直接 python main.py
```

完整更新日志见 [CHANGELOG.md](https://github.com/netuser2011/gh-release-helper/blob/main/CHANGELOG.md)。有问题欢迎提 Issue。
