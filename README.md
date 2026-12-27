# GHDownloader · 输个仓库名，GitHub 安装包就下好了

> **[简体中文](README.md) · [English](README.en.md)**
>
> 不知道作者叫啥、不知道 Release 页长什么样、开着代理也行——输入仓库名，选文件，文件就在你的下载目录里，双击能装。

[🌐 官网](https://netuser2011.github.io/gh-release-helper/) · [📦 下载](https://github.com/netuser2011/gh-release-helper/releases/latest) · [📝 更新日志](CHANGELOG.md) · [🛡️ 安全说明](SECURITY.md) · [🤝 参与贡献](CONTRIBUTING.md)

![CI](https://github.com/netuser2011/gh-release-helper/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Version](https://img.shields.io/badge/version-V2.2.0-orange)
![Tests](https://img.shields.io/badge/tests-310%20passed-brightgreen)

---

<!-- 📸 截图位置 1：GUI 主界面（精确下载页，带几个真实仓库的资产列表 + 底部进度条）
     建议截图内容：搜索框里填 Files-community/Files，下面列出 Files-2.0.exe / Files-2.0.zip，
     底部进度条显示 "3.2 MB/s · 8 线程 · 线路：ghproxy"。这张图决定 80% 的人会不会往下看。
-->
<!-- 📸 截图位置 2：模糊搜索页（输入 "files" 列出候选，右侧有爱心收藏按钮）
-->
<!-- 📸 截图位置 3：终端编号菜单（就是下面这段 ASCII，保留） -->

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

---

## 为什么不用浏览器直接下？

| 你在浏览器里遇到的 | GHDownloader 怎么做的 |
| --- | --- |
| 开着 Watt Toolkit / SteamTools / Clash 就报 **SSL 证书校验失败** | 启动自动信任**系统证书存储**，浏览器能开的它就能下，不用导出 PEM、不用退代理 |
| 网页下载慢，断一次从头再来 | **8 路并发分段** + 断点续传，Ctrl+C 再跑接着下；1 条直连 + 6 条镜像**并发测速择优**，选最快的那条 |
| 只知道项目叫「Files」，不知道作者是谁 | 输入名字 → 按星标列出候选 → 选中 → 按 exe/zip/apk **分组筛选** → 下载 |
| 下完还得自己去解压、找安装包 | exe/msi 下完**问你要不要直接运行**；zip **自动解压**到同名文件夹 |
| 怕下到被掉包的文件 | 自动从 Release 正文/校验文件查 **SHA-256** 并验证，不通过就拒绝运行 |
| GitHub API 匿名 60 次/小时，搜几个就限流 | 菜单按 `5` 跳官方 Token 页，粘贴回来存本地，**5000 次/小时**；Token 不进源码、不进日志 |

全部走 **GitHub 官方 REST API**，不解析网页 HTML，页面改版也不会失效。

---

## 30 秒装上（Windows）

**不想碰命令行 → 下载安装包，双击。**

| | 安装版（推荐） | 便携版 |
| --- | --- | --- |
| **GUI 版**（图形界面，鼠标点） | [Setup.exe](https://github.com/netuser2011/gh-release-helper/releases/latest/download/GHDownloader-GUI-Windows-Setup.exe) | [便携 zip](https://github.com/netuser2011/gh-release-helper/releases/latest/download/GHDownloader-GUI-Windows.zip) |
| **TUI 版**（终端编号菜单，键盘输 1/2/3） | [Setup.exe](https://github.com/netuser2011/gh-release-helper/releases/latest/download/GHDownloader-TUI-Windows-Setup.exe) | [便携 zip](https://github.com/netuser2011/gh-release-helper/releases/latest/download/GHDownloader-TUI-Windows.zip) |

> 链接指向 **latest 版本**，每次发新版自动更新，不用回来改 README。
> 安装版自动建桌面快捷方式，可在「已安装的应用」里卸载；便携版解压即用，`GH Downloader GUI.exe` 要和 `_internal/` 放同一个文件夹。

**已经会 Python → 任意系统都能跑：**

```bash
pip install -r requirements.txt   # Python 3.10+，源码在 GitHub 上
python main.py --gui              # 图形界面
python main.py                    # 终端编号菜单（不用鼠标）
python main.py files              # 只知道名字？直接搜
python main.py files-community/Files   # 知道全名？直奔资产列表
```

**没有 Token 也能用**（60 次/小时，查两三个仓库够了）；觉得卡了再配，菜单里按 `5` 就行。

---

## 三种用法，按你习惯挑

**① GUI（默认）** — 五个标签页，每页都是「上面输入 → 中间列表 → 底部进度条」：
精确下载（填 `owner/repo`）· 模糊搜索（只知名字）· 收藏夹（双击看下过的版本）· 历史记录（关掉弹窗也能找回已下载的文件）· 设置（Token / 下载目录 / 线路池）

**② 终端编号菜单** — 输数字、回车，不碰鼠标；更新说明全屏翻页看（↑↓ 滚动，Q 返回），SSH 和 CI 里自动降级成纯文本。

**③ 命令行一行流**：
```bash
ghd --f files                      # 搜仓库
ghd --d files-community/Files      # 下最新 Release
python cli.py cli/cli --ext exe msi # 按后缀筛
python cli.py --token-url          # 只打印 Token 创建页，适合远程帮人排障
```

两套界面**共用同一套下载/收藏/搜索逻辑**，行为一致，不会出现「GUI 能下、终端下不动」。

---

<details>
<summary><b>完整功能清单（点开看，共 20+ 条）</b></summary>

- **模糊搜索**：只输仓库名关键词，按星标排序，显示作者/名字/星标/语言
- **按类型筛选**：资产先按 ZIP / EXE / MSI / TAR / APK 等后缀分组，先选类型再选文件
- **三种下载方式**：下到本地 / 唤起系统浏览器 / 只复制链接
- **并发分段**：文件 ≥512 KB 且服务器支持 `Range` 才切，默认 8 路（`GHR_THREADS` 可调 1–16），按总字节核对；被限制自动回退单流
- **断点续传**：保留 `.part` + 进度记录，ETag/长度变了才从头下，不串味
- **多线路测速**：1 条直连 + 6 条公共镜像 HTTPS 白名单，并发测吞吐（排除首字节延迟），全不通逐条列原因；**镜像不接受临时输入**，防文件被第三方替换
- **SHA-256 校验**：自动查哈希并验证，可手动输入或跳过，不通过拒绝自动运行/解压
- **下载后处理**：exe/msi 问你要不要运行；zip 自动解压并问要不要删压缩包
- **收藏夹**：`作者名/仓库名` 为键，存星标/简介/上次看到的资产，重启还在，坏了自动备份成 `.bak` 再重建
- **批量检查更新**：先查自己，再遍历收藏；无 Token 最多 40 个、超 30 先问、403/429 自动停——终端 GUI 同一套规则
- **程序自更新**：优先 Setup.exe，退回便携 zip；**每一步都问你**，不背着你替换自己；GUI 只更新 GUI，不会误装 TUI
- **更新说明全屏看**：Release 正文 Markdown 在终端里 ↑↓ 滚、ESC 回，不跳浏览器
- **没资产也有出路**：列出 Release 页 / GitHub 主页 / 作者官网让你跳
- **代理免折腾**：truststore 信任系统证书；顺手剔除 `NO_PROXY` 里的 `[::1]` 这种 IPv6 字面量（否则 httpx 直接 `InvalidURL` 全线失败），用完还原环境变量
- **路径随便写**：`~` / `%APPDATA%` / `%USERPROFILE%` / 相对路径都认；`GHR_DOWNLOAD_DIR` > `config.json` > 系统下载目录
- **同名不覆盖**：自动加 `(1)` `(2)`
- **文件名净化**：去掉路径分隔符，防恶意文件名路径穿越
- **异常看得懂**：网络不通 / 超时 / SSL 被拦截 / 仓库不存在 / 没 release / 限流，各给各的人话提示，不甩 traceback
- **报错不消失**：早期失败写 `crash.log` 并等你按键；菜单错误留在重画后的顶部
- **隐私**：只请求 `api.github.com` 和 `github.com`，**无统计无埋点**；Token/收藏/配置/日志全在本地且已 `.gitignore`
- **测试**：310 个离线单元测试，不联网、不碰你的真实 `favorites.json`，CI 在 3.10–3.13 四个版本上跑

</details>

---

## Token：不配能用，配了更快

| | 无 Token | 有 Token |
| --- | --- | --- |
| 核心 API | 60 次/小时 | **5000 次/小时** |
| 搜索 API | 10 次/分钟 | **30 次/分钟** |

菜单按 `5` → 打开官方页（已带 `public_repo` 权限参数）→ 粘贴回来 → 只写本地 `.github_token`，**不回显、不进日志、不进源码**。也可以设 `GITHUB_TOKEN` 环境变量或加 `--token` 参数。公共仓库只需要 `public_repo` 这一个权限。

> ⚠️ Token 等于密码。真不小心提交了，去 [这里](https://github.com/settings/tokens) 立刻 revoke 重发。

---

## 常见问题（真的会遇到的）

**Q：报 `SSL 证书校验失败`？**
开着代理工具（Watt Toolkit / SteamTools / Charles / Fiddler / 公司网关）。本程序启动时已自动信任系统证书，正常直接能下；还报错就是根证书只装在浏览器没装进系统，或手动设了 `REQUESTS_CA_BUNDLE` 指错地方。

**Q：说「该 release 没有任何资产文件」？**
不是 bug。有些项目（比如 VS Code）只发 tag，安装包放官网。程序会给你 Release 页 / 主页 / 官网三个跳转。

**Q：`latest` 怎么不是我想的那个版本？**
GitHub 的 `releases/latest` 会跳过草稿和预发布。作者只发了预发布时它会 404，用 `python cli.py 作者/仓库 --no-latest` 看完整列表。

**Q：便携版解压了双击没反应？**
`GH Downloader GUI.exe` 必须和 `_internal/` 文件夹在同一个目录，别单独把 exe 拖出来。

---

## 项目结构（拆得很细，改哪都心里有数）

```
ghd.py / ghd.cmd       命令入口，参数分派集中在这里
main.py                交互入口（默认菜单，--gui/--tui/--text 切换）
gui.py                 PySide6 图形界面（四标签三段式）
tui.py                 终端全屏 TUI（Textual，可选）
cli.py                  命令行：只打印链接
flow_common.py          GUI 和终端共用：Token 三级来源、批量检查限流循环
github_api.py           REST API 封装
downloader.py           并发分段 + 断点续传 + 测速 + 文件名净化
syscert.py              truststore 信任系统证书
post_download.py        跑安装包 / 解压 / 删包
pager.py                终端全屏看 Release 正文
favorites.py            收藏夹读写
version.py              版本号读写比较
ui.py                   rich 表格/进度条/崩溃日志
bootstrap.py            启动检查：Python 版本、依赖、证书
tests/                  310 个离线测试
setup.iss / *.spec      Inno Setup + PyInstaller 打包
docs/index.html         GitHub Pages 官网
```

---

## 关于作者

> 🏫 作者是一名中学生，白天上课，晚上写代码。
> 这个项目最初只是因为「在网页上下 GitHub Release 太慢、还老被代理的证书拦住」，于是自己写了一个；后来越写越完整，就开源了。
> 更新慢的时候，那是在赶作业 😂
>
> **欢迎提 Issue——哪怕只是说一句「某某仓库我下不动」，都比沉默有用。**
> 想加功能的话，简单/重要的我会尽快做；改方向的大功能（比如多平台）会先讨论再决定。

---

## 许可证

[MIT](LICENSE) — 随便用，改了发给别人也行，留个署名就好。
