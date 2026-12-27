# -*- coding: utf-8 -*-
"""现代化桌面 GUI（PySide6 / Qt 6）——与 tui.py 并存的第二个界面。

设计约定：
- 业务层完全复用 github_api / downloader / favorites / flow_common 等模块，
  本文件只负责窗口、控件与交互，不实现任何下载逻辑。
- 所有网络调用都放进 QThread，信号回主线程更新控件；绝不在线程里操作 QWidget。
- PySide6 缺失时：本模块仍可 import（类定义跳过），available() 返回 False，
  main() 给出友好提示，不影响 TUI / 文本菜单。
- 布局：顶部四个标签（精确下载 / 模糊搜索 / 收藏夹 / 设置），
  每个功能页三段式：上方输入区、中间展示区、下方下载区（进度条 + 开始下载）。
"""
from __future__ import annotations

import zipfile
from pathlib import Path

# ---------- 可测试的纯逻辑（不依赖 Qt，也不依赖网络） ----------


def select_releases(releases: list[dict], latest_only: bool, include_pre: bool) -> list[dict]:
    """按「只取最新版 / 包含 Pre-release」筛选 release 列表。

    - latest_only=True：只留第一个 release（GitHub 接口按时间倒序）。
    - latest_only=False：留全部；include_pre=False 时排除 prerelease 与 draft。
    - include_pre=True：保留 prerelease（draft 永远排除，除非显式允许）。
    """
    items = [r for r in releases if isinstance(r, dict)]
    if latest_only:
        for r in items:
            return [r]  # 只取第一个；若它恰好是 pre 且 include_pre=False，也返回它（latest 语义）
        return []
    if include_pre:
        return [r for r in items if not r.get("draft")]
    return [r for r in items if not r.get("draft") and not r.get("prerelease")]


# ---------- PySide6 可用性探测 ----------

try:
    from PySide6.QtCore import QThread, Qt, Signal
    from PySide6.QtGui import QPixmap
    from PySide6.QtWidgets import (
        QApplication, QCheckBox, QComboBox, QFileDialog, QGroupBox,
        QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMainWindow,
        QMessageBox, QProgressBar, QPushButton, QScrollArea, QStatusBar, QTableWidget,
        QTableWidgetItem, QTabWidget, QTextEdit, QVBoxLayout, QWidget,
    )
    from PySide6.QtGui import QDesktopServices
    from PySide6.QtCore import QUrl
    _QT_OK = True
except ImportError:  # 没装 GUI 依赖时，模块仍可 import，便于 TUI / 测试
    _QT_OK = False
    QThread = object  # type: ignore[assignment,misc]

    class _Signal:  # pragma: no cover - 仅占位
        def __init__(self, *a, **k):
            pass

        def connect(self, *a, **k):
            pass

        def emit(self, *a, **k):
            pass

    Signal = _Signal  # type: ignore[assignment,misc]


def available() -> bool:
    """GUI 依赖是否就绪（只探测，不弹窗、不打印）。"""
    return _QT_OK


# ---------- 彩色主题（QSS） ----------
# 一套克制的蓝绿配色：标题栏、标签、按钮按主次着色，表格斑马纹，进度条高亮。
STYLE_SHEET = """
QMainWindow, QWidget { background: #f5f7fa; color: #1f2933; font-family: 'Microsoft YaHei', 'Segoe UI', sans-serif; }
QTabWidget::pane { border: 1px solid #d9e2ec; border-radius: 6px; background: #ffffff; margin-top: 4px; }
QTabBar::tab {
    background: #e4e9f0; color: #52606d; padding: 9px 22px; margin-right: 2px;
    border-top-left-radius: 6px; border-top-right-radius: 6px; font-weight: 600;
}
QTabBar::tab:selected { background: #ffffff; color: #0b7285; border-bottom: 3px solid #0b7285; }
QTabBar::tab:hover:!selected { background: #d3dce6; }
QGroupBox {
    border: 1px solid #d9e2ec; border-radius: 6px; background: #ffffff;
    margin-top: 14px; padding: 12px 10px 10px 10px; font-weight: 600;
}
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; color: #0b7285; }
QPushButton {
    background: #ffffff; color: #243b53; border: 1px solid #bcccdc; border-radius: 5px;
    padding: 7px 14px; min-height: 18px;
}
QPushButton:hover { background: #edf5f7; border-color: #0b7285; }
QPushButton:pressed { background: #d9eef2; }
QPushButton:disabled { background: #eef1f4; color: #9aa5b1; border-color: #d9e2ec; }
QPushButton[highlight="true"] {
    background: #0b7285; color: #ffffff; border: 1px solid #0b7285; font-weight: 600; padding: 8px 16px;
}
QPushButton[highlight="true"]:hover { background: #095c6b; }
QPushButton[highlight="true"]:disabled { background: #9fb8bd; border-color: #9fb8bd; color: #eef1f4; }
QLineEdit {
    background: #ffffff; border: 1px solid #bcccdc; border-radius: 5px;
    padding: 6px 9px; selection-background-color: #0b7285; selection-color: #ffffff;
}
QLineEdit:focus { border-color: #0b7285; }
QTextEdit {
    background: #ffffff; border: 1px solid #bcccdc; border-radius: 5px;
    padding: 6px 9px; selection-background-color: #0b7285; selection-color: #ffffff;
}
QTextEdit:focus { border-color: #0b7285; }
QTableWidget {
    background: #ffffff; alternate-background-color: #f4f8fb; gridline-color: #e4e9f0;
    border: 1px solid #d9e2ec; border-radius: 5px; selection-background-color: #c6e8ee;
}
QHeaderView::section {
    background: #e8eef4; color: #334e68; padding: 6px; border: none;
    border-right: 1px solid #d9e2ec; font-weight: 600;
}
QProgressBar {
    background: #e4e9f0; border: 1px solid #bcccdc; border-radius: 6px;
    height: 20px; text-align: center; color: #243b53;
}
QProgressBar::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #0b7285, stop:1 #12a3a3); border-radius: 5px; }
QStatusBar { background: #e8eef4; color: #334e68; border-top: 1px solid #d9e2ec; }
QCheckBox { spacing: 7px; }
QCheckBox::indicator { width: 15px; height: 15px; border: 1px solid #bcccdc; border-radius: 3px; background: #ffffff; }
QCheckBox::indicator:checked { background: #0b7285; border-color: #0b7285; }
QLabel { background: transparent; }
"""


# ---------- 业务层（延迟导入，避免无依赖时 import 失败） ----------

def _biz():
    import downloader as dl
    import favorites as fav
    import github_api as gh
    import syscert
    import ui
    import version
    return dl, fav, gh, syscert, ui, version


# ---------- 后台线程 ----------

if _QT_OK:

    class ScanWorker(QThread):
        """扫描仓库 release → 资产列表。结果通过信号回主线程。"""
        done = Signal(str, object)     # (full_name, list[asset])
        release_done = Signal(str, object)  # (full_name, list[release]) 供哈希校验溯源
        failed = Signal(str, str)      # (full_name, error)
        finished_all = Signal()

        def __init__(self, repos: list[str], token: str, settings: dict, parent=None):
            super().__init__(parent)
            self.repos = repos
            self.token = token
            self.settings = settings

        def run(self):
            dl, fav, gh, syscert, ui, version = _biz()
            latest_only = self.settings.get("latest_only", True)
            include_pre = self.settings.get("include_prerelease", False)
            for text in self.repos:
                owner, name = gh.normalize_repo(text)
                if not owner or not name:
                    self.failed.emit(text, "格式无效，请填 owner/repo")
                    continue
                full = f"{owner}/{name}"
                try:
                    if latest_only:
                        rels = [gh.get_latest_release_or_explain(full, self.token)]
                    else:
                        rels = gh.list_releases(full, self.token, limit=10)
                    keep = select_releases(rels, latest_only, include_pre)
                    assets = []
                    for rel in keep:
                        assets.extend(gh.release_assets(rel))
                    self.release_done.emit(full, keep)
                    self.done.emit(full, assets)
                except Exception as exc:  # noqa: BLE001 - 后台线程要把任何异常变成信号
                    self.failed.emit(full, str(exc))
            self.finished_all.emit()

    class SearchWorker(QThread):
        """模糊搜索仓库名。"""
        done = Signal(object, int)   # (items, total)
        failed = Signal(str)

        def __init__(self, keyword: str, token: str, limit: int, parent=None):
            super().__init__(parent)
            self.keyword = keyword
            self.token = token
            self.limit = limit

        def run(self):
            _, _, gh, _, _, _ = _biz()
            try:
                items, total = gh.search_repos(self.keyword, self.token, self.limit)
                self.done.emit(items, total)
            except Exception as exc:  # noqa: BLE001
                self.failed.emit(str(exc))

    class LoadRepoWorker(QThread):
        """给搜索结果里的某个仓库加载资产。"""
        done = Signal(str, object)
        release_done = Signal(str, object)
        failed = Signal(str)

        def __init__(self, full: str, token: str, settings: dict, parent=None):
            super().__init__(parent)
            self.full = full
            self.token = token
            self.settings = settings

        def run(self):
            _, _, gh, _, _, _ = _biz()
            latest_only = self.settings.get("latest_only", True)
            include_pre = self.settings.get("include_prerelease", False)
            try:
                if latest_only:
                    rels = [gh.get_latest_release_or_explain(self.full, self.token)]
                else:
                    rels = gh.list_releases(self.full, self.token, limit=10)
                keep = select_releases(rels, latest_only, include_pre)
                assets = []
                for rel in keep:
                    assets.extend(gh.release_assets(rel))
                self.release_done.emit(self.full, keep)
                self.done.emit(self.full, assets)
            except Exception as exc:  # noqa: BLE001
                self.failed.emit(str(exc))

    class DownloadWorker(QThread):
        """逐个下载：每个文件先自动测速择优，再下载；进度通过 hook 回传。"""
        progress = Signal(int, int, float)   # (done, total, rate)
        file_done = Signal(str, str)         # (filename, status_text)
        file_saved = Signal(str, str)        # (filename, saved_path) 仅成功落盘时发
        all_done = Signal(str)               # 汇总文本
        status_msg = Signal(str)             # 阶段提示（测速/下载中），驱动下载区状态文字

        def __init__(self, tasks: list[tuple[str, str]], directory, token: str,
                     mirror_ids: list[str], custom: list[str], parent=None):
            super().__init__(parent)
            self.tasks = tasks               # [(url, filename), ...]
            self.directory = directory
            self.token = token
            self.mirror_ids = mirror_ids
            self.custom = custom

        def _pick_line(self, dl, url: str):
            """按设置页勾选的线路择优；没勾任何线路则返回 None（表示全测）。"""
            if not self.mirror_ids and not self.custom:
                return dl.choose_line(url)  # 没勾 → 兼容旧行为：全线路测速择优
            import concurrent.futures
            candidates = []
            for m in dl.MIRRORS:
                if m["id"] in self.mirror_ids:
                    candidates.append({"id": m["id"], "label": m["label"],
                                       "url": dl.line_url(url, m["id"])})
            for prefix in self.custom:
                candidates.append({"id": "自定义", "label": prefix,
                                   "url": prefix.rstrip("/") + "/" + url})
            if not candidates:
                raise dl.DownloadError("没有可用的线路，请在设置页至少勾选一条线路")
            self.status_msg.emit(f"正在测速 {len(candidates)} 条已选线路，请稍后...")
            best, results = None, []
            with concurrent.futures.ThreadPoolExecutor(max_workers=len(candidates)) as pool:
                futs = {pool.submit(dl.probe_line, c["url"]): c for c in candidates}
                for fut, c in futs.items():
                    r = fut.result()
                    results.append({**c, **r})
                    if r.get("ok") and (best is None or r["speed"] > best[1]["speed"]):
                        best = (c, r)
            if best is None:
                detail = "\n".join(f"· {r['label']}：{(r.get('error') or '不通')[:60]}" for r in results)
                raise dl.DownloadError(f"勾选的 {len(candidates)} 条线路全都不通：\n{detail}")
            return best[0], results

        def run(self):
            dl, _, gh, _, _, _ = _biz()
            original_hook = dl.progress_hook
            dl.progress_hook = lambda done, total, rate: self.progress.emit(done, total, rate)
            ok = 0
            try:
                for url, filename in self.tasks:
                    try:
                        self.status_msg.emit(f"正在测速最快线路，准备下载 {filename} ...")
                        line, _ = self._pick_line(dl, url)
                        self.status_msg.emit(f"正在下载 {filename} · 线路 {line.get('label', '直连')}")
                        path, mode = dl.fetch(url, filename=filename, directory=self.directory)
                        ok += 1
                        self.file_done.emit(filename, f"完成 · {line.get('label', '直连')} · {mode}")
                        self.file_saved.emit(filename, str(path))
                    except Exception as exc:  # noqa: BLE001
                        # 失败原因写进文件状态列 + 状态栏，让用户看得见
                        self.file_done.emit(filename, f"失败：{exc}")
                self.all_done.emit(f"下载结束：成功 {ok}/{len(self.tasks)}"
                                   + ("；失败的文件看列表里的原因" if ok < len(self.tasks) else ""))
            finally:
                dl.progress_hook = original_hook

    class LoadReleaseNotesWorker(QThread):
        """后台读取仓库最新 Release 的更新说明。"""
        done = Signal(object)
        failed = Signal(str)

        def __init__(self, repo: str, token: str, parent=None):
            super().__init__(parent)
            self.repo = repo
            self.token = token

        def run(self):
            _, _, gh, _, _, _ = _biz()
            try:
                self.done.emit(gh.get_latest_release_or_explain(self.repo, self.token))
            except Exception as exc:  # noqa: BLE001
                self.failed.emit(str(exc))

    class UpdateCheckWorker(QThread):
        """后台检查本程序是否有新版本；结果结构化回传主线程。"""
        done = Signal(object)
        failed = Signal(str)

        def __init__(self, token: str, prefer: str = "", parent=None):
            super().__init__(parent)
            self.token = token
            self.prefer = prefer

        def run(self):
            import self_update as su
            try:
                self.done.emit(su.inspect_update(self.token, self.prefer))
            except Exception as exc:  # noqa: BLE001
                self.failed.emit(str(exc))

    class UpdateDownloadWorker(QThread):
        """后台下载本程序安装包；测速择优与下载都复用 downloader，不弹窗。"""
        done = Signal(str, str)      # (saved_path, kind)
        failed = Signal(str)

        def __init__(self, url: str, name: str, directory, parent=None):
            super().__init__(parent)
            self.url = url
            self.name = name
            self.directory = directory

        def run(self):
            dl, *_ = _biz()
            try:
                line, _ = dl.choose_line(self.url)
                saved, _ = dl.fetch(line["url"], self.name, self.directory)
                kind = "zip" if self.name.lower().endswith(".zip") else "exe"
                self.done.emit(str(saved), kind)
            except Exception as exc:  # noqa: BLE001
                self.failed.emit(str(exc))

    class FavoritesUpdateWorker(QThread):
        """依次检查所有收藏仓库的最新 Release；与终端/TUI 共用 flow_common 限流保护。"""
        progress = Signal(int, int, str)        # (done, total, 当前提示)
        done = Signal(object, object, str)      # (rows, pending, notice)
        failed = Signal(str)

        def __init__(self, targets: list, token: str, parent=None):
            super().__init__(parent)
            self.targets = targets
            self.token = token

        def run(self):
            _, _, gh, _, _, _ = _biz()
            import flow_common as fc
            total = len(self.targets)
            rows, pending, notice = [], [], ""
            try:
                for index, key, meta, release, exc, stop in fc.iter_favorite_repos(self.targets, self.token):
                    if stop == "insufficient-quota":
                        notice = "API 剩余配额不足 3 次，已提前停止。配置 Token 或稍后再试。"
                        break
                    last_tag = str(meta.get("last_tag") or "")
                    if exc is not None:
                        if stop == "rate-limited":
                            left = total - index - 1
                            notice = f"已触发限流，剩余 {left} 个未检查。配置 Token 或稍后再试。"
                            break
                        rows.append([key, last_tag or "-", "-", "查询失败：" + " ".join(str(exc).split())[:40]])
                        self.progress.emit(index + 1, total, f"{key}：查询失败")
                        continue
                    tag = str(release.get("tag_name") or "")
                    state = "↑ 新版本" if last_tag and tag and last_tag != tag else "— 无变化"
                    rows.append([key, last_tag or "-", tag or "-", state])
                    cache = [
                        {"name": a.get("name", ""), "size": int(a.get("size", 0) or 0),
                         "url": a.get("browser_download_url", "")}
                        for a in gh.release_assets(release)
                    ]
                    pending.append((key, tag, cache))
                    self.progress.emit(index + 1, total, f"{key}：{state}")
            except Exception as exc:  # noqa: BLE001
                self.failed.emit(str(exc))
                return
            self.done.emit(rows, pending, notice)

    class InstallWaitWorker(QThread):
        """等待安装进程退出，结果回主线程弹「安装完成」提示。"""
        exited = Signal(int)
        failed = Signal(str)

        def __init__(self, proc, parent=None):
            super().__init__(parent)
            self.proc = proc

        def run(self):
            try:
                self.exited.emit(int(self.proc.wait()))
            except Exception as exc:  # noqa: BLE001
                self.failed.emit(str(exc))


# ---------- 界面组件 ----------

if _QT_OK:

    class AssetTable(QTableWidget):
        """文件列表：文件名 / 类型 / 大小 / 勾选。复用业务层的 asset_ext / human_size。"""

        def __init__(self, parent=None):
            super().__init__(0, 4, parent)
            self.setHorizontalHeaderLabels(["勾选", "文件名", "类型", "大小"])
            self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            self.verticalHeader().setVisible(False)
            hdr = self.horizontalHeader()
            hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
            hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
            self._assets: list[dict] = []

        def set_assets(self, assets: list[dict]) -> None:
            _, _, gh, _, ui, _ = _biz()
            self._assets = list(assets)
            self.setRowCount(len(self._assets))
            for row, a in enumerate(self._assets):
                chk = QTableWidgetItem()
                chk.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
                chk.setCheckState(Qt.CheckState.Checked)
                self.setItem(row, 0, chk)
                name = str(a.get("name", ""))
                self.setItem(row, 1, QTableWidgetItem(name))
                self.setItem(row, 2, QTableWidgetItem(gh.asset_ext(name)))
                self.setItem(row, 3, QTableWidgetItem(ui.human_size(int(a.get("size", 0) or 0))))

        def selected(self) -> list[dict]:
            out = []
            for row in range(self.rowCount()):
                if self.isRowHidden(row):  # 被筛选隐藏的行不参与下载
                    continue
                item = self.item(row, 0)
                if item is not None and item.checkState() == Qt.CheckState.Checked:
                    out.append(self._assets[row])
            return out

        def set_all(self, checked: bool) -> None:
            state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
            for row in range(self.rowCount()):
                item = self.item(row, 0)
                if item is not None:
                    item.setCheckState(state)

        def filter_platform(self, kind: str) -> None:
            """按平台关键字筛选显示（隐藏不匹配的行）。"""
            keys = {
                "windows": ("win", "exe", "msi", "setup", "x64", "x86"),
                "macos": ("mac", "dmg", "pkg", "darwin", "aarch64", "arm64"),
            }.get(kind, ())
            for row in range(self.rowCount()):
                name = self.item(row, 1).text().lower() if self.item(row, 1) else ""
                hide = bool(keys) and not any(k in name for k in keys)
                self.setRowHidden(row, hide)

        def filter_ext(self, ext: str) -> None:
            """按资产后缀筛选（对应终端版的按类型分组），空串表示显示全部。"""
            _, _, gh, _, _, _ = _biz()
            for row, a in enumerate(self._assets):
                hide = bool(ext) and gh.asset_ext(str(a.get("name", ""))) != ext
                self.setRowHidden(row, hide)

        def set_status(self, filename: str, text: str) -> None:
            for row, a in enumerate(self._assets):
                if str(a.get("name", "")) == filename:
                    self.setItem(row, 3, QTableWidgetItem(text))
                    return

    class AssetFilterBar(QWidget):
        """资产筛选条：平台 + 后缀类型（对应终端版的按类型分组筛选）。"""

        def __init__(self, table: AssetTable, parent=None):
            super().__init__(parent)
            layout = QHBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            self.platform = QComboBox()
            self.platform.addItem("全部平台", "")
            self.platform.addItem("Windows", "windows")
            self.platform.addItem("macOS", "macos")
            self.ext = QComboBox()
            self.ext.addItem("全部类型", "")
            self.count_label = QLabel("")
            self._table = table
            layout.addWidget(QLabel("筛选："))
            layout.addWidget(self.platform)
            layout.addWidget(self.ext)
            layout.addWidget(self.count_label, 1)
            self.platform.currentIndexChanged.connect(self._apply)
            self.ext.currentIndexChanged.connect(self._apply)

        def refresh_types(self, assets: list[dict]) -> None:
            """按 TYPE_ORDER 顺序重建后缀下拉，并显示类型计数。"""
            _, _, gh, _, _, _ = _biz()
            groups: dict[str, int] = {}
            for a in assets:
                ext = gh.asset_ext(str(a.get("name", "")))
                groups[ext] = groups.get(ext, 0) + 1
            order = ["zip", "exe", "msi", "tar", "gz", "7z", "rar", "iso", "apk",
                     "dmg", "pkg", "deb", "rpm", "bin", "AppImage"]
            ordered = [e for e in order if e in groups] + sorted(k for k in groups if k not in order)
            current = self.ext.currentData()
            self.ext.blockSignals(True)
            self.ext.clear()
            self.ext.addItem("全部类型", "")
            for e in ordered:
                label = e.upper() if e != "无" else "无扩展名"
                self.ext.addItem(f"{label} · {groups[e]} 个", e)
            idx = self.ext.findData(current)
            self.ext.setCurrentIndex(idx if idx >= 0 else 0)
            self.ext.blockSignals(False)
            self._apply()

        def _apply(self):
            self._table.filter_platform(self.platform.currentData() or "")
            self._table.filter_ext(self.ext.currentData() or "")
            visible = sum(1 for r in range(self._table.rowCount()) if not self._table.isRowHidden(r))
            self.count_label.setText(f"显示 {visible}/{self._table.rowCount()} 个文件")

    class DownloadBar(QWidget):
        """底部下载区：方式选择 + 进度条 + 开始下载按钮（右下角）。"""

        def __init__(self, parent=None):
            super().__init__(parent)
            layout = QHBoxLayout(self)
            self.mode_combo = QComboBox()
            self.mode_combo.addItem("下载到本地", "local")
            self.mode_combo.addItem("唤起浏览器", "browser")
            self.mode_combo.addItem("只复制链接", "link")
            self.mode_combo.setToolTip("与终端版一致：本地下载 / 交给浏览器 / 只打印链接")
            self.label = QLabel("就绪")
            self.progress = QProgressBar()
            self.progress.setRange(0, 100)
            self.progress.setValue(0)
            self.notes_btn = QPushButton("更新说明")
            self.web_btn = QPushButton("发布页")
            self.button = QPushButton("开始下载")
            self.button.setProperty("highlight", True)
            layout.addWidget(self.mode_combo)
            layout.addWidget(self.notes_btn)
            layout.addWidget(self.web_btn)
            layout.addWidget(self.label, 1)
            layout.addWidget(self.progress, 2)
            layout.addWidget(self.button)

    class RepoSwitcher(QComboBox):
        """多仓库下拉框：切换当前查看哪个仓库。"""

        def set_repos(self, names: list[str]) -> None:
            self.clear()
            self.addItems(names)

    class FavoritesSection(QWidget):
        """收藏夹列表：仓库 / 星标 / 上次 tag / 资产数 + 一键更新 + 取消收藏。"""
        favorites_changed = Signal()
        repo_selected = Signal(str)
        update_requested = Signal()

        def __init__(self, parent=None):
            super().__init__(parent)
            self.table = QTableWidget(0, 4, self)
            self.table.setHorizontalHeaderLabels(["仓库", "星标", "上次 tag", "操作"])
            self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            self.table.doubleClicked.connect(self._on_double_click)
            layout = QVBoxLayout(self)
            layout.addWidget(self.table)
            btn_row = QHBoxLayout()
            btn_row.addStretch(1)
            self.update_btn = QPushButton("一键更新")
            self.update_btn.setProperty("highlight", True)
            self.update_btn.clicked.connect(lambda: self.update_requested.emit())
            btn_row.addWidget(self.update_btn)
            layout.addLayout(btn_row)

        def reload(self, store: dict) -> None:
            _, fav, _, _, _, _ = _biz()
            entries = fav.entries(store)
            self.table.setRowCount(len(entries))
            for row, (key, meta) in enumerate(entries):
                self.table.setItem(row, 0, QTableWidgetItem(key))
                self.table.setItem(row, 1, QTableWidgetItem(str(meta.get("stars", 0))))
                self.table.setItem(row, 2, QTableWidgetItem(str(meta.get("last_tag", ""))))
                btn = QPushButton("取消收藏")
                btn.clicked.connect(lambda _checked=False, k=key: self._toggle(k))
                self.table.setCellWidget(row, 3, btn)

        def _toggle(self, key: str) -> None:
            _, fav, _, _, _, _ = _biz()
            store = fav.load()
            fav.remove(store, key)
            fav.save(store)
            self.reload(store)
            self.favorites_changed.emit()

        def _on_double_click(self, index):
            item = self.table.item(index.row(), 0)
            if item:
                self.repo_selected.emit(item.text())

    class HistorySection(QWidget):
        """下载历史列表：名称 / 作者 / 星标 / 下载时间 + 运行(或解压) / 浏览器 / 预览 / 删除。"""
        history_changed = Signal()

        def __init__(self, parent=None):
            super().__init__(parent)
            self.table = QTableWidget(0, 5, self)
            self.table.setHorizontalHeaderLabels(
                ["文件名", "作者 / 仓库", "星标", "下载时间", "操作"])
            self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(4, 340)
            self._items: list[dict] = []
            layout = QVBoxLayout(self)
            layout.addWidget(self.table)
            self.reload()

        def reload(self) -> None:
            """从 history.json 重新读一遍，刷新整表。"""
            import downloads_history as dh
            store = dh.load()
            items = dh.entries(store)
            self._items = list(items)
            self.table.setRowCount(len(items))
            for row, rec in enumerate(items):
                self.table.setItem(row, 0, QTableWidgetItem(str(rec.get("name", ""))))
                self.table.setItem(row, 1, QTableWidgetItem(str(rec.get("full_name") or "")))
                self.table.setItem(row, 2, QTableWidgetItem(str(rec.get("stars", 0))))
                self.table.setItem(row, 3, QTableWidgetItem(str(rec.get("downloaded_at", ""))))
                self.table.setCellWidget(row, 4, self._make_action_cell(row, rec))

        def _make_action_cell(self, row: int, rec: dict) -> QWidget:
            """构造一行的操作按钮组：运行/解压 + 浏览器 + 预览 + 删除。"""
            import post_download as pd
            cell = QWidget()
            h = QHBoxLayout(cell)
            h.setContentsMargins(2, 2, 2, 2)
            kind = str(rec.get("kind", "other"))
            path_str = str(rec.get("path", ""))
            # 主操作按钮：launch → 运行；archive → 解压；other → 预览
            if kind == "launch":
                main_btn = QPushButton("运行")
            elif kind == "archive":
                main_btn = QPushButton("解压")
            else:
                main_btn = QPushButton("预览")
            main_btn.clicked.connect(lambda _c=False, r=row, p=path_str, k=kind: self._on_main(r, p, k))
            h.addWidget(main_btn)
            browser_btn = QPushButton("浏览器打开")
            browser_btn.clicked.connect(lambda _c=False, r=row: self._on_browser(r))
            h.addWidget(browser_btn)
            preview_btn = QPushButton("资源管理器")
            preview_btn.clicked.connect(lambda _c=False, r=row: self._on_preview(r))
            h.addWidget(preview_btn)
            del_btn = QPushButton("删除")
            del_btn.setProperty("danger", True)
            del_btn.clicked.connect(lambda _c=False, r=row: self._on_delete(r))
            h.addWidget(del_btn)
            return cell

        def _rec(self, row: int) -> dict:
            if 0 <= row < len(self._items):
                return self._items[row]
            return {}

        def _on_main(self, row: int, path_str: str, kind: str) -> None:
            """主操作按钮：exe → 运行；zip → 解压；other → 资源管理器预览。"""
            import post_download as pd
            if not path_str:
                QMessageBox.information(self, "提示", "这条历史没有记录文件路径")
                return
            path = Path(path_str)
            if not path.is_file():
                box = QMessageBox(self)
                box.setWindowTitle("文件已不存在")
                box.setText(f"原文件已找不到：\n{path_str}\n\n是否从历史记录里删除这条？")
                yes = box.addButton("删除历史", QMessageBox.ButtonRole.AcceptRole)
                box.addButton("保留", QMessageBox.ButtonRole.RejectRole)
                box.exec()
                if box.clickedButton() is yes:
                    self._do_remove(row, delete_file=False)
                return
            try:
                if kind == "launch":
                    pd.launch(path)
                elif kind == "archive":
                    target = pd.extract(path)
                    QMessageBox.information(self, "解压完成",
                                            f"已解压到：\n{target}")
                else:
                    pd.open_preview(path)
            except OSError as exc:
                QMessageBox.warning(self, "操作失败", str(exc))

        def _on_browser(self, row: int) -> None:
            """在浏览器中打开该资产的 Release 页（没有 URL 就打开仓库主页）。"""
            dl, *_ = _biz()
            rec = self._rec(row)
            url = str(rec.get("url") or "")
            if not url:
                full = str(rec.get("full_name") or "")
                url = f"https://github.com/{full}" if full else ""
            if not url:
                QMessageBox.information(self, "提示", "这条历史没有可用的链接")
                return
            dl.open_in_browser(url)

        def _on_preview(self, row: int) -> None:
            """在文件资源管理器中定位该文件。"""
            import post_download as pd
            rec = self._rec(row)
            path_str = str(rec.get("path", ""))
            if not path_str:
                QMessageBox.information(self, "提示", "这条历史没有记录文件路径")
                return
            if not pd.open_preview(Path(path_str)):
                QMessageBox.warning(self, "打开失败", f"无法打开资源管理器预览：\n{path_str}")

        def _on_delete(self, row: int) -> None:
            """删除历史条目：弹框询问是否同时删除原文件。"""
            rec = self._rec(row)
            path_str = str(rec.get("path", ""))
            exists = bool(path_str) and Path(path_str).is_file()
            box = QMessageBox(self)
            box.setWindowTitle("删除历史记录")
            text = f"即将删除这条历史记录：\n{rec.get('name', '')}\n"
            if exists:
                text += f"\n原文件仍在：\n{path_str}\n\n是否同时删除原文件？"
            else:
                text += "\n（原文件已不在磁盘上）\n\n只删除历史记录。"
            box.setText(text)
            if exists:
                both = box.addButton("同时删除原文件", QMessageBox.ButtonRole.AcceptRole)
                only_hist = box.addButton("只删历史", QMessageBox.ButtonRole.RejectRole)
                box.setDefaultButton(both)
            else:
                box.addButton("确定", QMessageBox.ButtonRole.AcceptRole)
                box.addButton("取消", QMessageBox.ButtonRole.RejectRole)
            box.exec()
            clicked = box.clickedButton()
            if clicked is None:
                return
            if exists and clicked is only_hist:
                self._do_remove(row, delete_file=False)
            elif exists and clicked is both:
                self._do_remove(row, delete_file=True)
            elif not exists and clicked.text() == "确定":
                self._do_remove(row, delete_file=False)

        def _do_remove(self, row: int, *, delete_file: bool) -> None:
            """真正删除：先（可选）删原文件，再从 history.json 移除条目并刷新。"""
            import downloads_history as dh
            import post_download as pd
            rec = self._rec(row)
            path_str = str(rec.get("path", ""))
            if delete_file and path_str:
                try:
                    pd.delete(Path(path_str))
                except OSError as exc:
                    QMessageBox.warning(self, "删除原文件失败", str(exc))
            store = dh.load()
            dh.remove(store, row)
            dh.save(store)
            self.reload()
            self.history_changed.emit()

    class SearchSection(QWidget):
        """模糊搜索：输入框 + 仓库结果表（每行右侧爱心 + 查看文件按钮）。"""
        selected_repo = Signal(str)
        favorites_changed = Signal()

        def __init__(self, parent=None):
            super().__init__(parent)
            self.input = QLineEdit()
            self.input.setPlaceholderText("输入仓库名关键词，如 vscode（不知道作者也能搜）")
            self.input.returnPressed.connect(self._on_search_requested)
            self.search_btn = QPushButton("搜索仓库")
            self.search_btn.setProperty("highlight", True)
            self.view_btn = QPushButton("查看选中仓库的文件")
            top = QHBoxLayout()
            top.addWidget(self.input, 1)
            top.addWidget(self.search_btn)
            top.addWidget(self.view_btn)
            self.table = QTableWidget(0, 5, self)
            self.table.setHorizontalHeaderLabels(["仓库名", "作者", "星标", "语言", "收藏"])
            self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            self.table.doubleClicked.connect(self._on_double_click)
            self.table.itemSelectionChanged.connect(self._on_selection_changed)
            layout = QVBoxLayout(self)
            layout.addLayout(top)
            layout.addWidget(self.table)

        def _on_search_requested(self):
            """回车等同于点搜索按钮（由 MainWindow 连接实际动作）。"""
            self.search_btn.click()

        def _on_selection_changed(self):
            rows = self.table.selectionModel().selectedRows()
            self.view_btn.setEnabled(bool(rows))

        def _current_full(self) -> str:
            rows = self.table.selectionModel().selectedRows()
            if rows:
                item = self.table.item(rows[0].row(), 0)
                return item.text() if item else ""
            return ""

        def set_results(self, items: list[dict]) -> None:
            _, fav, _, _, _, _ = _biz()
            store = fav.load()
            self._items = list(items)
            self.table.setRowCount(len(items))
            self.view_btn.setEnabled(False)
            for row, it in enumerate(items):
                full = str(it.get("full_name", ""))
                owner = str((it.get("owner") or {}).get("login", "")) if isinstance(it.get("owner"), dict) else ""
                self.table.setItem(row, 0, QTableWidgetItem(full))
                self.table.setItem(row, 1, QTableWidgetItem(owner))
                self.table.setItem(row, 2, QTableWidgetItem(str(it.get("stargazers_count", 0))))
                self.table.setItem(row, 3, QTableWidgetItem(str(it.get("language") or "")))
                loved = fav.find_key(store, full) is not None
                btn = QPushButton("♥" if loved else "♡")
                btn.setCheckable(True)
                btn.setChecked(loved)
                btn.clicked.connect(lambda _c=False, f=full, r=row, b=btn: self._toggle(f, r, b))
                self.table.setCellWidget(row, 4, btn)

        def _toggle(self, full: str, row: int, btn: QPushButton) -> None:
            _, fav, _, _, _, _ = _biz()
            store = fav.load()
            existing = fav.find_key(store, full)
            if existing:
                fav.remove(store, existing)
                btn.setText("♡")
            else:
                it = self._items[row] if row < len(self._items) else {}
                fav.add(store, full, stars=int(it.get("stargazers_count", 0) or 0),
                         description=str(it.get("description") or ""),
                         language=str(it.get("language") or ""))
                btn.setText("♥")
            fav.save(store)
            self.favorites_changed.emit()

        def _on_double_click(self, index):
            item = self.table.item(index.row(), 0)
            if item:
                self.selected_repo.emit(item.text())

    class MainWindow(QMainWindow):
        """主窗口：四标签 + 全局状态栏。"""

        def __init__(self, token: str, token_source: str):
            super().__init__()
            self.token = token
            self.token_source = token_source
            self.setWindowTitle("GitHub Release 下载助手")
            self.resize(960, 680)
            self.settings = self._load_settings()
            self._workers: list[QThread] = []
            self.current_repo = ""
            self.current_release: dict = {}
            self.asset_releases: dict[str, dict] = {}   # 资产下载 URL → 所属 Release（供哈希校验）

            tabs = QTabWidget()
            self.tabs = tabs
            self.precise_page = self._build_precise_page()
            self.search_page = self._build_search_page()
            self.favorites_page = self._build_favorites_page()
            self.history_page = self._build_history_page()
            self.settings_page = self._build_settings_page()
            tabs.addTab(self.precise_page, "精确下载")
            tabs.addTab(self.search_page, "模糊搜索")
            tabs.addTab(self.favorites_page, "收藏夹")
            tabs.addTab(self.history_page, "历史记录")
            tabs.addTab(self.settings_page, "设置")
            self.setCentralWidget(tabs)

            # 收藏变化 → 刷新收藏夹列表与状态栏（模糊搜索点爱心、收藏夹取消收藏都会触发）
            self.search_section.favorites_changed.connect(self._refresh_favorites)
            self.fav_section.favorites_changed.connect(self._refresh_favorites)
            self.fav_section.repo_selected.connect(self._on_fav_pick)
            self.fav_section.update_requested.connect(self._on_fav_check_updates)
            # 历史变化（下载落盘 / 删除条目）→ 刷新历史列表
            self.history_section.history_changed.connect(self._refresh_history)
            # 每次切到收藏夹 / 历史记录页都刷新，确保看到的永远是最新的
            tabs.currentChanged.connect(self._on_tab_changed)
            # "查看选中仓库的文件"按钮：取当前选中行的仓库名
            self.search_section.view_btn.clicked.connect(
                lambda: self.search_section.selected_repo.emit(self.search_section._current_full())
            )

            self.status = QStatusBar()
            self.setStatusBar(self.status)
            self.setStyleSheet(STYLE_SHEET)
            self._refresh_status()

        def _remember_releases(self, full: str, releases: list) -> None:
            """记下每个资产 URL 对应的 Release，下载后据此自动查 SHA-256。"""
            _, _, gh, _, _, _ = _biz()
            for rel in releases:
                for asset in gh.release_assets(rel):
                    url = str(asset.get("browser_download_url") or "")
                    if url:
                        self.asset_releases[url] = rel
            if releases:
                self.current_release = releases[0]

        def _set_assets(self, table: AssetTable, assets: list) -> None:
            table.set_assets(assets)
            for bar in (getattr(self, "precise_filter", None), getattr(self, "search_filter", None),
                        getattr(self, "fav_filter", None)):
                if bar is not None and bar._table is table:
                    bar.refresh_types(assets)
                    break

        def _refresh_favorites(self) -> None:
            self.fav_section.reload(_biz()[1].load())
            self._refresh_status()

        def _refresh_history(self) -> None:
            """历史记录页：重新读 history.json 刷新列表（下载落盘或删除条目时调用）。"""
            self.history_section.reload()
            self._refresh_status()

        def _on_tab_changed(self, index: int) -> None:
            label = self.tabs.tabText(index)
            if label == "收藏夹":
                self._refresh_favorites()
            elif label == "历史记录":
                self._refresh_history()

        # ---- 设置读写（写入 config.json 的新字段，与 download_dir 共存） ----
        def _load_settings(self) -> dict:
            dl, _, _, _, _, _ = _biz()
            cfg = dl.load_config()
            return {
                "latest_only": bool(cfg.get("latest_only", True)),
                "include_prerelease": bool(cfg.get("include_prerelease", False)),
                "verify_checksum": bool(cfg.get("verify_checksum", True)),
                "mirror_whitelist": list(cfg.get("mirror_whitelist", [])),
                "custom_mirrors": list(cfg.get("custom_mirrors", [])),
            }

        def _save_settings(self) -> None:
            dl, _, _, _, _, _ = _biz()
            cfg = dl.load_config()
            for k, v in self.settings.items():
                cfg[k] = v
            dl.save_config(cfg)

        def _refresh_status(self) -> None:
            dl, fav, _, syscert, _, version = _biz()
            token_state = "已配置" if self.token else "未配置"
            self.status.showMessage(
                f"{version.read_current()}    Token：{token_state}（{self.token_source or '无'}）    "
                f"收藏：{fav.count(fav.load())} 个    证书：{syscert.describe()}    "
                f"下载目录：{dl.resolve_download_dir()}"
            )

        # ---- 页面构造 ----
        def _build_precise_page(self) -> QWidget:
            page = QWidget()
            layout = QVBoxLayout(page)
            top = QGroupBox("仓库地址（每行一个，支持 owner/repo、GitHub 链接、git@ 形式）")
            tl = QVBoxLayout(top)
            self.repo_input = QTextEdit()
            self.repo_input.setPlaceholderText("microsoft/PowerToys\nsharkdp/bat")
            self.repo_input.setFixedHeight(96)  # 多行：约 4 行，符合「每行一个」
            self.scan_btn = QPushButton("扫描 Release")
            self.scan_btn.setProperty("highlight", True)
            row = QHBoxLayout()
            row.addWidget(self.repo_input, 1)
            row.addWidget(self.scan_btn)
            tl.addLayout(row)
            layout.addWidget(top)

            mid = QGroupBox("文件列表")
            ml = QVBoxLayout(mid)
            self.switcher = RepoSwitcher()
            self.precise_assets = AssetTable()
            self.precise_filter = AssetFilterBar(self.precise_assets)
            ml.addWidget(self.switcher)
            ml.addWidget(self.precise_filter)
            ml.addWidget(self.precise_assets)
            layout.addWidget(mid, 1)

            self.precise_bar = DownloadBar()
            layout.addWidget(self.precise_bar)
            self.repo_assets: dict[str, list[dict]] = {}

            self.scan_btn.clicked.connect(self._on_scan)
            self.switcher.currentTextChanged.connect(self._on_switch_repo)
            self.precise_bar.button.clicked.connect(lambda: self._on_download(self.precise_assets, self.precise_bar))
            self.precise_bar.notes_btn.clicked.connect(lambda: self._on_show_notes(self.current_repo))
            self.precise_bar.web_btn.clicked.connect(lambda: self._on_open_release_page(self.current_repo))
            return page

        def _build_search_page(self) -> QWidget:
            page = QWidget()
            layout = QVBoxLayout(page)
            self.search_section = SearchSection()
            self.search_section.search_btn.clicked.connect(self._on_search)
            layout.addWidget(self.search_section, 1)

            mid = QGroupBox("选中仓库的文件列表")
            ml = QVBoxLayout(mid)
            self.search_assets = AssetTable()
            self.search_filter = AssetFilterBar(self.search_assets)
            ml.addWidget(self.search_filter)
            ml.addWidget(self.search_assets)
            layout.addWidget(mid, 1)

            self.search_bar = DownloadBar()
            layout.addWidget(self.search_bar)
            self.search_section.selected_repo.connect(self._on_search_pick)
            self.search_bar.button.clicked.connect(lambda: self._on_download(self.search_assets, self.search_bar))
            self.search_bar.notes_btn.clicked.connect(lambda: self._on_show_notes(self.current_repo))
            self.search_bar.web_btn.clicked.connect(lambda: self._on_open_release_page(self.current_repo))
            return page

        def _build_favorites_page(self) -> QWidget:
            page = QWidget()
            layout = QVBoxLayout(page)
            self.fav_section = FavoritesSection()
            layout.addWidget(self.fav_section, 1)

            mid = QGroupBox("缓存的资产（选中收藏后显示）")
            ml = QVBoxLayout(mid)
            self.fav_assets = AssetTable()
            self.fav_filter = AssetFilterBar(self.fav_assets)
            ml.addWidget(self.fav_filter)
            ml.addWidget(self.fav_assets)
            layout.addWidget(mid, 1)

            self.fav_bar = DownloadBar()
            layout.addWidget(self.fav_bar)
            self.fav_bar.button.clicked.connect(lambda: self._on_download(self.fav_assets, self.fav_bar))
            self.fav_bar.notes_btn.clicked.connect(lambda: self._on_show_notes(self.current_repo))
            self.fav_bar.web_btn.clicked.connect(lambda: self._on_open_release_page(self.current_repo))
            self.fav_section.reload(_biz()[1].load())
            return page

        def _build_history_page(self) -> QWidget:
            """历史记录页：单列列表即可（下载已完成，不需要再展示资产/下载区）。"""
            page = QWidget()
            layout = QVBoxLayout(page)
            hint = QLabel("这里按时间倒序列出最近下载成功的文件；关掉下载弹窗后也能在这里找回。")
            hint.setWordWrap(True)
            layout.addWidget(hint)
            self.history_section = HistorySection()
            layout.addWidget(self.history_section, 1)
            return page

        def _build_settings_page(self) -> QWidget:
            dl, fav, gh, _, _, version = _biz()
            page = QWidget()
            layout = QVBoxLayout(page)

            upd = QGroupBox("程序版本 / 更新")
            ul = QHBoxLayout(upd)
            self.version_label = QLabel(f"当前版本：{version.read_current()}")
            self.check_update_btn = QPushButton("检查更新")
            self.check_update_btn.setProperty("highlight", True)
            self.check_update_btn.clicked.connect(self._on_check_update)
            ul.addWidget(self.version_label, 1)
            ul.addWidget(self.check_update_btn)
            layout.addWidget(upd)

            ver = QGroupBox("版本筛选（扫描时生效）")
            vl = QVBoxLayout(ver)
            self.chk_latest = QCheckBox("只取最新版本")
            self.chk_latest.setChecked(self.settings["latest_only"])
            self.chk_pre = QCheckBox("包含 Pre-release（测试版，可能不稳定）")
            self.chk_pre.setChecked(self.settings["include_prerelease"])
            vl.addWidget(self.chk_latest)
            vl.addWidget(self.chk_pre)
            layout.addWidget(ver)

            sec = QGroupBox("下载校验（SHA-256）")
            sl = QVBoxLayout(sec)
            self.chk_verify = QCheckBox("下载完成后自动校验哈希；找不到时询问（关闭后不再弹出）")
            self.chk_verify.setChecked(self.settings["verify_checksum"])
            sl.addWidget(self.chk_verify)
            layout.addWidget(sec)

            tok = QGroupBox("GitHub Token（可选，解除限流；明文不会回显）")
            tl = QVBoxLayout(tok)
            self.token_input = QLineEdit()
            self.token_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.token_input.setPlaceholderText("ghp_...  留空则不改")
            trow = QHBoxLayout()
            trow.addWidget(self.token_input, 1)
            open_btn = QPushButton("打开创建页")
            open_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(gh.TOKEN_CREATE_URL)))
            save_btn = QPushButton("保存 Token")
            save_btn.clicked.connect(self._on_save_token)
            trow.addWidget(open_btn)
            trow.addWidget(save_btn)
            tl.addLayout(trow)
            layout.addWidget(tok)

            dirc = QGroupBox("下载目录（可直接填写路径，支持 %APPDATA% / ~ 等变量；或点「浏览」选择）")
            dl_l = QVBoxLayout(dirc)
            self.dir_input = QLineEdit(str(dl.resolve_download_dir()))
            drow = QHBoxLayout()
            drow.addWidget(self.dir_input, 1)
            browse = QPushButton("浏览...")
            browse.clicked.connect(self._on_browse_dir)
            apply = QPushButton("应用")
            apply.clicked.connect(self._on_apply_dir)
            reset = QPushButton("恢复默认")
            reset.clicked.connect(self._on_reset_dir)
            drow.addWidget(browse)
            drow.addWidget(apply)
            drow.addWidget(reset)
            dl_l.addLayout(drow)
            layout.addWidget(dirc)

            net = QGroupBox("线路池（点开始下载时自动测速择优，结果不弹窗）")
            nl = QVBoxLayout(net)
            nl.addWidget(QLabel("勾选参与的线路（一个都不勾 = 自动测全部线路，推荐）："))
            mirror_box = QWidget()
            ml = QVBoxLayout(mirror_box)
            ml.setContentsMargins(0, 0, 0, 0)
            self.mirror_checks: dict[str, QCheckBox] = {}
            for m in dl.MIRRORS:
                mid = m["id"]
                chk = QCheckBox(m["label"])
                chk.setChecked(mid in self.settings["mirror_whitelist"])
                self.mirror_checks[mid] = chk
                ml.addWidget(chk)
            mirror_scroll = QScrollArea()
            mirror_scroll.setWidget(mirror_box)
            mirror_scroll.setWidgetResizable(True)
            mirror_scroll.setMaximumHeight(150)
            mirror_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
            nl.addWidget(mirror_scroll)
            nl.addWidget(QLabel("自定义线路（每行一个 https:// 前缀，保存后加入测速池）："))
            self.custom_input = QLineEdit("\n".join(self.settings["custom_mirrors"]))
            self.custom_input.setPlaceholderText("https://your-mirror.example/")
            nl.addWidget(self.custom_input)
            save_net = QPushButton("保存线路设置")
            save_net.clicked.connect(self._on_save_mirrors)
            nl.addWidget(save_net)
            layout.addWidget(net)
            return page

        # ---- 事件 ----
        def _keep_worker(self, w: QThread) -> None:
            self._workers.append(w)
            w.finished.connect(lambda: self._workers.remove(w) if w in self._workers else None)

        def _on_scan(self):
            text = self.repo_input.toPlainText().strip()
            repos = [line.strip() for line in text.splitlines() if line.strip()]
            if not repos:
                QMessageBox.information(self, "提示", "请至少填写一个 owner/repo")
                return
            self._save_settings_from_ui()
            self.scan_btn.setEnabled(False)
            self.repo_assets.clear()
            w = ScanWorker(repos, self.token, self.settings, self)
            w.release_done.connect(self._remember_releases)
            w.done.connect(lambda full, assets: self.repo_assets.__setitem__(full, assets))
            w.failed.connect(lambda full, err: self.status.showMessage(f"扫描 {full} 失败：{err}"))
            w.finished_all.connect(self._after_scan)
            self._keep_worker(w)
            w.start()

        def _after_scan(self):
            self.scan_btn.setEnabled(True)
            names = list(self.repo_assets.keys())
            self.switcher.set_repos(names)
            if names:
                self._set_assets(self.precise_assets, self.repo_assets[names[0]])
            self._refresh_status()

        def _on_switch_repo(self, name: str):
            if name in self.repo_assets:
                self.current_repo = name
                self._set_assets(self.precise_assets, self.repo_assets[name])

        def _on_search(self):
            kw = self.search_section.input.text().strip()
            if not kw:
                QMessageBox.information(self, "提示", "请输入仓库名关键词")
                return
            self.search_section.search_btn.setEnabled(False)
            w = SearchWorker(kw, self.token, 30, self)
            w.done.connect(lambda items, total: (self.search_section.set_results(items),
                                                 self.status.showMessage(
                                                     f"找到 {total} 个仓库。选中一行点「查看选中仓库的文件」，"
                                                     "或直接双击该行；右侧 ♡ 可收藏")))
            w.failed.connect(lambda err: self.status.showMessage(f"搜索失败：{err}"))
            w.finished.connect(lambda: self.search_section.search_btn.setEnabled(True))
            self._keep_worker(w)
            w.start()

        def _on_search_pick(self, full: str):
            if not full:
                self.status.showMessage("请先在搜索结果里选中一行仓库")
                return
            self.current_repo = full
            self._save_settings_from_ui()
            self.status.showMessage(f"正在读取 {full} 的 Release 文件列表 ...")
            w = LoadRepoWorker(full, self.token, self.settings, self)
            w.release_done.connect(self._remember_releases)
            w.done.connect(lambda _f, assets: (self._set_assets(self.search_assets, assets),
                                               self.status.showMessage(
                                                   f"{full}：列出 {len(assets)} 个文件，勾选后点右下角开始下载")))
            w.failed.connect(lambda err: self.status.showMessage(f"读取 {full} 失败：{err}"))
            self._keep_worker(w)
            w.start()

        def _on_fav_pick(self, key: str):
            """双击收藏夹某行 → 显示它的缓存资产。key 是 owner/repo 字符串。"""
            if not key:
                return
            self.current_repo = key
            _, fav, _, _, _, _ = _biz()
            store = fav.load()
            meta = store.get("repos", {}).get(fav.find_key(store, key) or "", {})
            cache = []
            for a in meta.get("assets", []):
                if isinstance(a, dict):
                    cache.append({"name": a.get("name", ""), "size": a.get("size", 0),
                                  "browser_download_url": a.get("url", "")})
            self._set_assets(self.fav_assets, cache)
            if cache:
                self.status.showMessage(f"{key}：显示 {len(cache)} 个缓存文件")
            else:
                self.status.showMessage("该收藏暂无缓存资产，可到精确下载页扫描一次以更新")

        def _on_fav_check_updates(self):
            """收藏夹「一键更新」：依次检查所有收藏仓库的最新 Release，回写 tag 与资产缓存。"""
            _, fav, _, _, _, _ = _biz()
            import flow_common as fc
            store = fav.load()
            items = fav.entries(store)
            if not items:
                QMessageBox.information(self, "一键更新", "收藏夹还是空的，先在「模糊搜索」里点爱心收藏几个仓库吧。")
                return
            targets, action, notice = fc.plan_favorite_check(items, self.token)
            if action == "refuse":
                QMessageBox.warning(self, "一键更新", notice.replace("按 5 配置 Token", "在设置页配置 Token"))
                return
            if action == "confirm":
                box = QMessageBox(self)
                box.setWindowTitle("一键更新")
                box.setText(notice)
                yes_btn = box.addButton("全部检查", QMessageBox.ButtonRole.AcceptRole)
                box.addButton(f"只查前 {fc.CONFIRM_ABOVE} 个", QMessageBox.ButtonRole.RejectRole)
                box.setDefaultButton(yes_btn)
                box.exec()
                if box.clickedButton() is not yes_btn:
                    targets = targets[:fc.CONFIRM_ABOVE]
            self.fav_section.update_btn.setEnabled(False)
            self.status.showMessage(f"正在检查 {len(targets)} 个收藏仓库的更新 ...")
            w = FavoritesUpdateWorker(targets, self.token, self)
            w.progress.connect(lambda done, total, text:
                               self.status.showMessage(f"[{done}/{total}] {text}"))
            w.done.connect(lambda rows, pending, msg:
                           self._on_fav_updates_done(rows, pending, msg, store))
            w.failed.connect(lambda err: self._on_fav_updates_failed(err))
            self._keep_worker(w)
            w.start()

        def _on_fav_updates_failed(self, err: str):
            self.fav_section.update_btn.setEnabled(True)
            self.status.showMessage(f"检查收藏更新失败：{err}")
            QMessageBox.warning(self, "一键更新", f"检查收藏更新失败：\n{err}")

        def _on_fav_updates_done(self, rows: list, pending: list, notice: str, store: dict):
            _, fav, _, _, _, _ = _biz()
            self.fav_section.update_btn.setEnabled(True)
            for key, tag, cache in pending:
                fav.update_release(store, key, tag, cache)
            if pending:
                fav.save(store)
                self._refresh_favorites()
            new_count = sum(1 for r in rows if r[3] == "↑ 新版本")
            summary = (f"检查完成：共 {len(rows)} 个，发现 {new_count} 个新版本，"
                       f"已回写 {len(pending)} 条收藏记录。")
            if notice:
                summary += f"\n\n{notice}"
            if rows:
                lines = [f"{r[0]}：{r[1]} → {r[2]}  {r[3]}" for r in rows[:25]]
                summary += "\n\n" + "\n".join(lines)
                if len(rows) > 25:
                    summary += f"\n... 其余 {len(rows) - 25} 个省略"
            self.status.showMessage(summary.splitlines()[0])
            QMessageBox.information(self, "一键更新", summary)

        def _on_show_notes(self, repo: str):
            """查看仓库最新 Release 的更新说明（与 TUI 的 NotesScreen 一致）。"""
            if not repo:
                QMessageBox.information(self, "更新说明", "请先扫描或选中一个仓库")
                return
            self.status.showMessage(f"正在读取 {repo} 的更新说明 ...")
            w = LoadReleaseNotesWorker(repo, self.token, self)
            w.done.connect(lambda release: self._show_notes_dialog(repo, release))
            w.failed.connect(lambda err: self._notes_failed(err))
            self._keep_worker(w)
            w.start()

        def _notes_failed(self, err: str):
            self.status.showMessage(f"读取更新说明失败：{err}")
            QMessageBox.warning(self, "更新说明", f"读取更新说明失败：\n{err}")

        def _show_notes_dialog(self, repo: str, release: dict):
            tag = str(release.get("tag_name") or "")
            body = str(release.get("body") or "").strip() or "（该仓库的 Release 没有填写更新说明。）"
            self.current_release = release
            box = QMessageBox(self)
            box.setWindowTitle(f"{repo} · {tag}")
            box.setIcon(QMessageBox.Icon.Information)
            box.setText(f"更新说明 · {repo} {tag}")
            box.setDetailedText(body)
            box.exec()

        def _on_open_release_page(self, repo: str):
            """打开当前仓库的 Release 发布页（与 TUI 的「打开 Release 发布页」一致）。"""
            if not repo:
                QMessageBox.information(self, "提示", "请先扫描或选中一个仓库")
                return
            dl, *_ = _biz()
            cached = self.current_release if self.current_repo == repo else {}
            url = str(cached.get("html_url") or f"https://github.com/{repo}/releases/latest")
            dl.open_in_browser(url)
            self.status.showMessage(f"已打开 {repo} 的 Release 发布页")

        def _on_download(self, table: AssetTable, bar: DownloadBar):
            assets = table.selected()
            if not assets:
                QMessageBox.information(self, "提示", "请先勾选要下载的文件")
                return
            dl, _, _, _, _, _ = _biz()
            tasks = [(str(a.get("browser_download_url", "")), str(a.get("name", ""))) for a in assets]
            tasks = [t for t in tasks if t[0]]
            mode = bar.mode_combo.currentData()
            if mode == "browser":
                for url, name in tasks:
                    dl.open_in_browser(url)
                bar.label.setText(f"已交给浏览器打开 {len(tasks)} 个链接")
                self.status.showMessage(f"已交给浏览器下载 {len(tasks)} 个文件")
                return
            if mode == "link":
                text = "\n".join(f"{name}\n{url}" for url, name in tasks)
                QMessageBox.information(self, "下载链接", text)
                self.status.showMessage(f"已显示 {len(tasks)} 个下载链接")
                return
            directory = dl.resolve_download_dir()
            ids = [k for k, c in self.mirror_checks.items() if c.isChecked()] if hasattr(self, "mirror_checks") else []
            custom = self.settings.get("custom_mirrors", [])
            bar.button.setEnabled(False)
            bar.progress.setValue(0)
            bar.label.setText("正在测速最快线路，请稍后...")
            self.status.showMessage("正在测速最快线路，请稍后...")
            w = DownloadWorker(tasks, directory, self.token, ids, custom, self)
            w.status_msg.connect(lambda text: (bar.label.setText(text),
                                               self.status.showMessage(text)))
            w.progress.connect(lambda d, t, rate: bar.progress.setValue(int(d * 100 / t) if t else 0))
            w.file_done.connect(lambda name, status: (table.set_status(name, status),
                                                      self.status.showMessage(f"{name}：{status}")))
            w.file_saved.connect(self._on_file_saved)
            w.all_done.connect(lambda summary: (bar.label.setText(summary), bar.button.setEnabled(True),
                                                self.status.showMessage(summary)))
            self._keep_worker(w)
            w.start()

        def _on_file_saved(self, name: str, saved: str):
            """下载落盘后：先做 SHA-256 校验（可在设置里关闭），再走下载后处理。"""
            if self.settings.get("verify_checksum", True):
                if not self._verify_downloaded_file(name, saved, self._url_for_asset(name)):
                    return  # 校验不通过且已删除文件，不再运行/解压
            self._after_file_saved(name, saved)

        def _url_for_asset(self, name: str) -> str:
            for url, rel in self.asset_releases.items():
                if url.rsplit("/", 1)[-1] == name:
                    return url
            return ""

        def _fetch_checksum_text(self, url: str) -> str:
            """读取校验文件文本（短小文本，直连即可；失败由 checksum.find_checksum 忽略）。"""
            import httpx
            _, _, _, syscert, _, _ = _biz()
            syscert.ensure_system_certs()
            with httpx.Client(timeout=12, follow_redirects=True) as client:
                r = client.get(url)
                r.raise_for_status()
                return r.text[:512 * 1024]

        def _verify_downloaded_file(self, name: str, saved: str, url: str = ""):
            """自动查哈希并核验；找不到就让用户手动输入或跳过。"""
            import checksum as cs
            rel = self.asset_releases.get(url)
            expected = cs.find_checksum(rel, name, self._fetch_checksum_text) if rel else ""
            if not expected:
                from PySide6.QtWidgets import QInputDialog
                value, ok = QInputDialog.getText(
                    self, "校验 SHA-256",
                    f"未自动找到 {name} 的 SHA-256。\n粘贴官方哈希验证，或直接点取消跳过：",
                    QLineEdit.EchoMode.Normal, ""
                )
                if not ok or not str(value).strip():
                    self.status.showMessage(f"{name}：跳过哈希校验")
                    return True
                expected = str(value).strip()
                if not cs.looks_like_sha256(expected):
                    QMessageBox.warning(self, "校验失败", "输入的不是有效的 64 位 SHA-256，已跳过校验。")
                    return True
            try:
                ok = cs.verify_file(saved, expected)
            except OSError as exc:
                self.status.showMessage(f"{name}：校验读取失败：{exc}")
                return True
            actual = cs.sha256_of(saved)
            if ok:
                self.status.showMessage(f"{name}：SHA-256 校验通过")
                return True
            box = QMessageBox(self)
            box.setWindowTitle("校验不通过")
            box.setIcon(QMessageBox.Icon.Warning)
            box.setText(f"{name} 的哈希与预期不符，文件可能已损坏或被替换！\n\n"
                        f"预期：{expected.lower()}\n实际：{actual}\n\n是否删除该文件？")
            yes = box.addButton("删除文件", QMessageBox.ButtonRole.DestructiveRole)
            box.addButton("保留", QMessageBox.ButtonRole.RejectRole)
            box.setDefaultButton(yes)
            box.exec()
            if box.clickedButton() is yes:
                from pathlib import Path
                try:
                    Path(saved).unlink()
                    self.status.showMessage(f"{name}：校验不通过，已删除文件")
                except OSError as exc:
                    QMessageBox.warning(self, "删除失败", str(exc))
            return False  # 校验不通过：无论删没删都不自动运行/解压

        def _record_download_history(self, name: str, saved: str, kind: str, path: Path) -> None:
            """把一次成功落盘的下载写进 history.json。出错也只吞掉，不阻塞下载流程。"""
            try:
                import downloads_history as dh
                _, fav, _, _, _, _ = _biz()
                full = self.current_repo or ""
                owner, repo = "", ""
                if full and "/" in full:
                    owner, repo = full.split("/", 1)
                url = self._url_for_asset(name)
                # 星标：优先从收藏夹快照里读，拿不到就留 0
                stars = 0
                if full:
                    store = fav.load()
                    existing = fav.find_key(store, full)
                    if existing:
                        stars = int(store.get("repos", {}).get(existing, {}).get("stars", 0) or 0)
                hstore = dh.load()
                dh.add(hstore, name=name, owner=owner, repo=repo, full_name=full,
                       stars=stars, path=str(path), url=url, kind=kind)
                dh.save(hstore)
                self.status.showMessage(f"已记入历史记录：{name}")
                # 历史列表若已建，顺手刷新（用户切到「历史记录」页就能看到新条目）
                section = getattr(self, "history_section", None)
                if section is not None:
                    section.reload()
            except OSError as exc:
                # 写历史失败不该让用户以为下载没成功
                self.status.showMessage(f"下载成功，但写历史记录失败：{exc}")

        def _after_file_saved(self, name: str, saved: str):
            """下载后按类型弹窗：exe 运行/预览，zip 解压/预览；结束后再问是否删除原文件。"""
            import post_download as pd
            path = Path(saved)
            kind = pd.kind_of(path)
            # 先记进历史记录（弹窗之前就写盘，关掉弹窗也能在「历史记录」页找回）
            self._record_download_history(name, saved, kind, path)
            if kind == "launch":
                box = QMessageBox(self)
                box.setWindowTitle("下载完成")
                box.setText(f"{name} 已下载到：\n{saved}\n\n是否直接运行安装包？")
                run_btn = box.addButton("直接运行安装包", QMessageBox.ButtonRole.AcceptRole)
                box.addButton("在文件资源管理器中打开预览", QMessageBox.ButtonRole.RejectRole)
                box.setDefaultButton(run_btn)
                box.exec()
                if box.clickedButton() is not run_btn:
                    if not pd.open_preview(path):
                        QMessageBox.warning(self, "打开失败", f"无法打开资源管理器预览：\n{saved}")
                    return
                try:
                    proc = pd.launch(path)
                except OSError as exc:
                    QMessageBox.warning(self, "启动失败", f"无法启动安装包：\n{exc}\n请手动运行：{saved}")
                    return
                self.status.showMessage(f"已启动安装包：{name}，等待安装结束 ...")
                w = InstallWaitWorker(proc, self)
                w.exited.connect(lambda code: self._on_install_exited(code, path, name))
                w.failed.connect(lambda err: self.status.showMessage(f"等待安装结束失败：{err}"))
                self._keep_worker(w)
                w.start()
            elif kind == "archive":
                box = QMessageBox(self)
                box.setWindowTitle("下载完成")
                box.setText(f"{name} 已下载到：\n{saved}\n\n是否立即解压该压缩包？")
                extract_btn = box.addButton("立即解压该压缩包", QMessageBox.ButtonRole.AcceptRole)
                box.addButton("打开预览", QMessageBox.ButtonRole.RejectRole)
                box.setDefaultButton(extract_btn)
                box.exec()
                if box.clickedButton() is not extract_btn:
                    if not pd.open_preview(path):
                        QMessageBox.warning(self, "打开失败", f"无法打开资源管理器预览：\n{saved}")
                    return
                try:
                    target = pd.extract(path)
                except (OSError, ValueError, zipfile.BadZipFile) as exc:
                    self.status.showMessage(f"解压 {name} 失败：{exc}")
                    QMessageBox.warning(self, "解压失败", f"解压 {name} 失败：\n{exc}")
                    return
                self._ask_delete_source(path, "解压完成",
                                        f"{name} 已解压到：\n{target}\n\n是否删除原压缩包？", "压缩包")

        def _on_install_exited(self, code: int, path: Path, name: str):
            title = "安装完成" if code == 0 else "安装程序已结束"
            self._ask_delete_source(path, title,
                                    f"{name} 的安装程序已结束（退出码 {code}）。\n是否删除原安装包？", "安装包")

        def _ask_delete_source(self, path: Path, title: str, text: str, label: str) -> None:
            import post_download as pd
            box = QMessageBox(self)
            box.setWindowTitle(title)
            box.setText(text)
            ok = box.addButton("确定", QMessageBox.ButtonRole.AcceptRole)
            box.addButton("取消", QMessageBox.ButtonRole.RejectRole)
            box.setDefaultButton(ok)
            box.exec()
            if box.clickedButton() is not ok:
                self.status.showMessage(f"已保留原{label}：{path}")
                return
            try:
                pd.delete(path)
                self.status.showMessage(f"已删除原{label}：{path}")
            except OSError as exc:
                QMessageBox.warning(self, "删除失败", f"删除原{label}失败：\n{exc}")

        # ---- 设置页事件 ----
        def _save_settings_from_ui(self):
            if hasattr(self, "chk_latest"):
                self.settings["latest_only"] = self.chk_latest.isChecked()
                self.settings["include_prerelease"] = self.chk_pre.isChecked()
            if hasattr(self, "chk_verify"):
                self.settings["verify_checksum"] = self.chk_verify.isChecked()
            self._save_settings()

        def _on_save_token(self):
            dl, _, gh, _, _, _ = _biz()
            raw = self.token_input.text().strip()
            if not raw:
                QMessageBox.information(self, "提示", "留空表示不修改，请先填入 Token")
                return
            gh.save_token(raw)
            self.token = raw
            self.token_source = "本地 .github_token"
            self.token_input.clear()
            self._refresh_status()
            QMessageBox.information(self, "已保存", "Token 已写入本地 .github_token，本次运行立即生效。")

        def _on_browse_dir(self):
            """打开系统目录选择框；初始位置跟随手填路径（含 %APPDATA% 等变量展开）。"""
            dl, *_ = _biz()
            raw = self.dir_input.text().strip()
            start = str(dl.expand_path(raw)) if raw else str(dl.resolve_download_dir())
            if not Path(start).is_dir():
                start = str(dl.resolve_download_dir())
            path = QFileDialog.getExistingDirectory(self, "选择下载目录", start)
            if path:
                self.dir_input.setText(path)

        def _on_apply_dir(self):
            dl, _, _, _, _, _ = _biz()
            raw = self.dir_input.text().strip()
            if not raw:
                QMessageBox.information(self, "提示", "目录不能为空，可填写路径或点「浏览」选择")
                return
            target = dl.expand_path(raw)
            try:
                target.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                QMessageBox.warning(self, "目录无效", f"无法创建或使用目录：{target}\n{exc}")
                return
            dl.set_default_download_dir(str(target))
            self.dir_input.setText(str(target))
            self._refresh_status()
            QMessageBox.information(self, "已应用", f"下载目录已设为：{target}")

        def _on_reset_dir(self):
            dl, _, _, _, _, _ = _biz()
            dl.clear_default_download_dir()
            self.dir_input.setText(str(dl.resolve_download_dir()))
            self._refresh_status()

        def _on_save_mirrors(self):
            self.settings["mirror_whitelist"] = [k for k, c in self.mirror_checks.items() if c.isChecked()]
            custom = [line.strip() for line in self.custom_input.text().splitlines() if line.strip()]
            bad = [x for x in custom if not x.startswith("https://")]
            if bad:
                QMessageBox.warning(self, "线路无效", "自定义线路必须以 https:// 开头，已忽略：\n" + "\n".join(bad))
                custom = [x for x in custom if x.startswith("https://")]
            self.settings["custom_mirrors"] = custom
            self._save_settings()
            QMessageBox.information(self, "已保存", f"已保存 {len(self.settings['mirror_whitelist'])} 条内置线路、"
                                                    f"{len(custom)} 条自定义线路。")

        # ---- 程序自身更新 ----
        def _prefer_variant(self) -> str:
            """MainWindow 只会在 GUI 模式构造，所以更新目标恒为 GUI 版，绝不碰 TUI 版。"""
            return "gui"

        def _on_check_update(self):
            self.check_update_btn.setEnabled(False)
            self.status.showMessage("正在检查本程序更新 ...")
            w = UpdateCheckWorker(self.token, self._prefer_variant(), self)
            w.done.connect(self._on_update_checked)
            w.failed.connect(lambda err: self._on_update_check_failed(err))
            self._keep_worker(w)
            w.start()

        def _on_update_check_failed(self, err: str):
            self.check_update_btn.setEnabled(True)
            self.status.showMessage(f"检查更新失败：{err}")
            QMessageBox.warning(self, "检查更新", f"检查更新失败：\n{err}")

        def _on_update_checked(self, info: dict):
            self.check_update_btn.setEnabled(True)
            if info.get("error"):
                self._on_update_check_failed(info["error"])
                return
            cur, latest = info.get("current", ""), info.get("latest", "")
            if not info.get("available"):
                msg = f"当前已是最新版本（{cur}）。"
                self.status.showMessage(msg)
                QMessageBox.information(self, "检查更新", msg)
                return
            text = f"发现新版本：{cur} → {latest}\n\n"
            body = info.get("body", "").strip()
            if body:
                text += "更新说明：\n" + body[:400] + ("\n..." if len(body) > 400 else "") + "\n\n"
            text += "是否现在下载安装包？"
            box = QMessageBox(self)
            box.setWindowTitle("发现新版本")
            box.setIcon(QMessageBox.Icon.Information)
            box.setText(text)
            now_btn = box.addButton("立即下载", QMessageBox.ButtonRole.AcceptRole)
            box.addButton("稍后下载", QMessageBox.ButtonRole.RejectRole)
            box.setDefaultButton(now_btn)
            box.exec()
            if box.clickedButton() is now_btn:
                self._start_update_download(info)
            else:
                self.status.showMessage("已跳过下载，可稍后在设置页再次检查更新。")

        def _start_update_download(self, info: dict):
            dl, *_ = _biz()
            directory = dl.resolve_download_dir()
            self.check_update_btn.setEnabled(False)
            self.status.showMessage(f"正在下载新版本 {info['latest']} ...")
            w = UpdateDownloadWorker(info["url"], info["name"], directory, self)
            w.done.connect(lambda saved, kind: self._on_update_downloaded(saved, kind, info["latest"]))
            w.failed.connect(self._on_update_download_failed)
            self._keep_worker(w)
            w.start()

        def _on_update_download_failed(self, err: str):
            self.check_update_btn.setEnabled(True)
            self.status.showMessage(f"下载新版本失败：{err}")
            QMessageBox.warning(self, "下载失败", f"下载新版本安装包失败：\n{err}")

        def _on_update_downloaded(self, saved: str, kind: str, latest: str):
            self.check_update_btn.setEnabled(True)
            self.status.showMessage(f"新版本安装包已下载：{saved}")
            box = QMessageBox(self)
            box.setWindowTitle("下载完成")
            box.setIcon(QMessageBox.Icon.Information)
            box.setText(f"新版本 {latest} 的安装包已下载到：\n{saved}\n\n是否现在运行安装包？")
            yes_btn = box.addButton("立即安装", QMessageBox.ButtonRole.AcceptRole)
            box.addButton("稍后安装", QMessageBox.ButtonRole.RejectRole)
            box.setDefaultButton(yes_btn)
            box.exec()
            if box.clickedButton() is not yes_btn:
                return
            import subprocess
            import self_update as su
            import version
            if su._running_from_install_dir():
                QMessageBox.information(
                    self, "请手动完成安装",
                    f"当前程序正从安装目录运行，无法在运行中覆盖自身。\n"
                    f"请关闭本程序后运行安装包：\n{saved}\n"
                    f"重新打开程序后即为 {latest}。"
                )
                version.write_current(latest)
                self.version_label.setText(f"当前版本：{version.read_current()}")
                self._refresh_status()
                return
            if kind == "zip":
                QMessageBox.information(self, "便携版已下载",
                                        f"把压缩包解压到固定目录，运行里面的新版本即可：\n{saved}")
                return
            try:
                subprocess.Popen([saved] + su.SILENT_ARGS)
            except OSError as exc:
                QMessageBox.warning(self, "启动安装失败", f"请手动运行安装包：\n{saved}\n\n{exc}")
                return
            version.write_current(latest)
            self.version_label.setText(f"当前版本：{version.read_current()}")
            self._refresh_status()


def main(token: str = "", token_source: str = "") -> int:
    """启动 GUI 事件循环，返回进程退出码。"""
    if not _QT_OK:
        print("GUI 模式需要 PySide6，请先执行：python -m pip install PySide6")
        try:
            from pathlib import Path
            log = Path(__file__).resolve().with_name("crash.log")
            with log.open("a", encoding="utf-8") as fh:
                fh.write("\n[GUI] 缺少 PySide6\n")
        except OSError:
            pass
        return 2

    app = QApplication.instance() or QApplication([])
    window = MainWindow(token, token_source)
    window.show()
    return app.exec()
