# GH Downloader v2.0.0

> 终端编号菜单 + 桌面 GUI + 全屏 TUI，`ghd` 一条命令直达下载。

本版为 **命令行入口与界面分层版本**：新增 `ghd` 命令，把参数分派集中到一处、各界面代码各归其位；终端默认回到 v1.2.0 那种只输编号的文本菜单，但功能一点没少；GUI 的仓库地址框改成多行，一次可粘多个仓库。

---

## 下载

| 文件 | 说明 |
| --- | --- |
| `GHDownloader-Windows-V2.0.0-Setup.exe` | **推荐。** 安装版，双击运行，自动配置快捷方式与卸载项 |
| `GHDownloader-Windows-V2.0.0.zip` | 便携版，解压后直接运行 `GH Downloader.exe`，无需安装 |

两种文件均无需安装 Python，功能完全一致。

### 命令行下载（wget / curl）

```bash
# 安装版（Windows）
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.0.0/GHDownloader-Windows-V2.0.0-Setup.exe"

# 便携版
wget -O ghdownloader.zip "https://github.com/netuser2011/gh-release-helper/releases/download/v2.0.0/GHDownloader-Windows-V2.0.0.zip"
```

已经是 v1.3.x 的话不用手动下载：打开程序 → 菜单 `4`「检查更新」，确认后会自动下载安装包并升级。

---

## 本版变更

### 新增

- **`ghd` 命令行入口**：像 `nmap` 一样，装一次后任何目录直接 `ghd <参数>`，不必再敲 `python main.py`。
  ```bash
  ghd                      # 默认：终端文本菜单（输入 1/2/3）
  ghd --tui                # 终端全屏 TUI（Textual）
  ghd --gui                # 图形界面（PySide6）
  ghd --f 关键词            # 查找仓库，按星标列出候选
  ghd --d user/repo        # 下载该仓库最新 Release 资产
  ghd --help               # 查看全部参数
  ```
  Windows 下把项目目录加入 PATH 即可用自带的 `ghd.cmd`；也可用 `pip install -e .` 注册全局 `ghd` 命令。

- **`--f` / `--d` 直接查找与下载**：`ghd --f 关键词` 只搜名字、按星标排序；`ghd --d user/repo` 直接进该仓库最新 Release 的资产页，走完整下载流程。实现分别在 `cli.py` 的 `find()` / `download()`。

- **GUI 仓库地址框改为多行**：从单行输入框换成约 4 行高的多行框，标签承诺的"每行一个"现在真的可用，一次粘贴多个仓库即可批量扫描。

### 变更

- **终端默认回到 v1.2.0 的编号输入方式**：源码运行默认进文本菜单，只输编号、不用鼠标；但**功能保留当前全套**——断点续传、并发分段、多线路测速、按类型筛选、批量检查更新、程序自更新等一律不变。全屏 TUI 改为 `--tui` 显式进入，不再是默认。
- **界面分层、各归其位**：`ghd.py` 的 `main()` 集中做参数分派；`main.py`（文本菜单）、`tui.py`（全屏 TUI）、`gui.py`（图形界面）、`cli.py`（查找/下载）各写各的。界面模块按需延迟导入，没装 PySide6 或 textual 也不影响其他模式。
- **终端启动不再强依赖 textual**：必需依赖从四个降为 `requests` / `httpx` / `truststore` 三个；`textual` 只给可选的 `--tui`，`PySide6` 只给 `--gui`。

### 文档

- 全部 MD 与官网按当前代码重写：新增 `ghd` 用法与 PATH 配置、界面分层说明，去掉"全屏 TUI 为默认"的旧表述。

---

## 安装说明

**安装版（推荐）：**

1. 双击 `GHDownloader-Windows-V2.0.0-Setup.exe`
2. 按向导选择安装路径（默认装到当前用户的程序目录）
3. 完成后桌面与开始菜单各有一个快捷方式
4. 卸载：设置 → 应用 → 已安装的应用 → 搜索 "GH Downloader" → 卸载

**便携版：**

1. 解压 ZIP 到任意目录
2. 双击 `GH Downloader.exe` 即可运行
3. 删除该目录即为卸载，无残留

> 注意：`GH Downloader.exe` 与 `_internal/` 文件夹需保持在同一目录，不要单独移动 exe。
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
