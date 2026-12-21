# GH Downloader v2.0.0

> 一个工具，两种形态：**GUI 版**双击进图形界面，**TUI 版**双击进终端编号菜单。`ghd` 一条命令直达下载。

本版是**命令行入口与界面分层版本**：新增 `ghd` 命令，把参数分派集中到一处、各界面代码各归其位；终端默认回到 v1.2.0 那种只输 1/2/3 编号的文本菜单，但功能一点没少；GUI 的仓库地址框改成多行，一次可粘多个仓库。发行包按界面拆成 **GUI / TUI 两个版本**，按需下载。

---

## 本版亮点

- **`ghd` 命令**：像 `nmap` 一样，装一次后任何目录直接 `ghd <参数>`，不必再敲 `python main.py`。
- **终端编号菜单回归**：源码运行默认进 v1.2.0 风格的编号菜单，但断点续传、并发分段、多线路测速、按类型筛选、批量检查更新、程序自更新等全套功能一律保留。
- **界面分层**：`ghd.py` 集中分派，`main.py`/`tui.py`/`gui.py`/`cli.py` 各写各的，按需延迟导入。
- **双发行版**：GUI 版与 TUI 版各自独立安装，互不干扰。

---

## 下载

按需选一种界面版本（功能完全一致，只是默认入口不同）：

| 版本 | 安装版 | 便携版 | 适合谁 |
| --- | --- | --- | --- |
| **GUI 版**（图形界面） | `GHDownloader-GUI-V2.0.0-Setup.exe` | `GHDownloader-GUI-Windows-V2.0.0.zip` | 喜欢鼠标点选、图形化操作 |
| **TUI 版**（终端编号菜单） | `GHDownloader-TUI-V2.0.0-Setup.exe` | `GHDownloader-TUI-Windows-V2.0.0.zip` | 习惯键盘输编号、终端工作流 |

- **安装版（推荐）**：双击运行，自动配置桌面/开始菜单快捷方式与卸载项。
- **便携版**：解压即用，删除目录即卸载，无残留。

四者均无需安装 Python。

### 命令行下载（wget / curl）

```bash
# GUI 版安装程序
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.0.0/GHDownloader-GUI-V2.0.0-Setup.exe"

# TUI 版安装程序
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.0.0/GHDownloader-TUI-V2.0.0-Setup.exe"
```

> 便携版把上面文件名里的 `-Setup.exe` 换成 `-Windows-V2.0.0.zip` 即可。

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

> **说明**：包上架 PyPI 前，`pipx install gh-release-helper` 还搜不到；可临时从本地目录装 `pipx install C:\path\to\gh-release-helper`。winget 包（PR #512361）已提交但验证未通过，暂不可用；上面两种安装包/便携版不受影响。

---

## 本版变更（完整）

### 新增

- **`ghd` 命令行入口**：参数分派集中在 `ghd.py` 的 `main()`，各界面代码各归其位。
- **`--f` / `--d` 直接查找与下载**：`ghd --f 关键词` 按名字搜、按星标排序；`ghd --d user/repo` 直接进该仓库最新 Release 的资产页，实现在 `cli.py` 的 `find()` / `download()`。
- **GUI 仓库地址框改为多行**：约 4 行高，一次粘贴多个仓库即可批量扫描。
- **GUI / TUI 双发行版**：两套独立安装程序与便携包，按需选择。

### 变更

- **终端默认回到 v1.2.0 编号输入方式**：源码运行默认进文本菜单；全屏 TUI 改为 `--tui` 显式进入，不再是默认。
- **界面分层、各归其位**：`main.py`（文本菜单）、`tui.py`（全屏 TUI）、`gui.py`（图形界面）、`cli.py`（查找/下载）各写各的。
- **终端启动不再强依赖 textual**：必需依赖降为 `requests` / `httpx` / `truststore` 三个。

### 文档

- 全部 MD 与官网按当前代码重写：新增 `ghd` 用法与 pipx 安装、界面分层说明、GUI/TUI 双发行版说明。

---

## 安装说明

**安装版（推荐）：**

1. 双击对应版本的 `GHDownloader-*-V2.0.0-Setup.exe`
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
