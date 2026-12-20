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
                assets = []
                for rel in select_releases(rels, latest_only, include_pre):
                    assets.extend(gh.release_assets(rel))
                self.done.emit(self.full, assets)
            except Exception as exc:  # noqa: BLE001
                self.failed.emit(str(exc))

    class DownloadWorker(QThread):
        """逐个下载：每个文件先自动测速择优，再下载；进度通过 hook 回传。"""
        progress = Signal(int, int, float)   # (done, total, rate)
        file_done = Signal(str, str)         # (filename, status_text)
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
                    except Exception as exc:  # noqa: BLE001
                        # 失败原因写进文件状态列 + 状态栏，让用户看得见
                        self.file_done.emit(filename, f"失败：{exc}")
                self.all_done.emit(f"下载结束：成功 {ok}/{len(self.tasks)}"
                                   + ("；失败的文件看列表里的原因" if ok < len(self.tasks) else ""))
            finally:
                dl.progress_hook = original_hook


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

        def set_status(self, filename: str, text: str) -> None:
            for row, a in enumerate(self._assets):
                if str(a.get("name", "")) == filename:
                    self.setItem(row, 3, QTableWidgetItem(text))
                    return

    class DownloadBar(QWidget):
        """底部下载区：进度条 + 开始下载按钮（右下角）。"""

        def __init__(self, parent=None):
            super().__init__(parent)
            layout = QHBoxLayout(self)
            self.label = QLabel("就绪")
            self.progress = QProgressBar()
            self.progress.setRange(0, 100)
            self.progress.setValue(0)
            self.button = QPushButton("开始下载")
            self.button.setProperty("highlight", True)
            layout.addWidget(self.label, 1)
            layout.addWidget(self.progress, 2)
            layout.addWidget(self.button)

    class RepoSwitcher(QComboBox):
        """多仓库下拉框：切换当前查看哪个仓库。"""

        def set_repos(self, names: list[str]) -> None:
            self.clear()
            self.addItems(names)

    class FavoritesSection(QWidget):
        """收藏夹列表：仓库 / 星标 / 上次 tag / 资产数 + 取消收藏。"""
        favorites_changed = Signal()
        repo_selected = Signal(str)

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

            tabs = QTabWidget()
            self.tabs = tabs
            self.precise_page = self._build_precise_page()
            self.search_page = self._build_search_page()
            self.favorites_page = self._build_favorites_page()
            self.settings_page = self._build_settings_page()
            tabs.addTab(self.precise_page, "精确下载")
            tabs.addTab(self.search_page, "模糊搜索")
            tabs.addTab(self.favorites_page, "收藏夹")
            tabs.addTab(self.settings_page, "设置")
            self.setCentralWidget(tabs)

            # 收藏变化 → 刷新收藏夹列表与状态栏（模糊搜索点爱心、收藏夹取消收藏都会触发）
            self.search_section.favorites_changed.connect(self._refresh_favorites)
            self.fav_section.favorites_changed.connect(self._refresh_favorites)
            self.fav_section.repo_selected.connect(self._on_fav_pick)
            # 每次切到收藏夹页都刷新，确保看到的永远是最新的
            tabs.currentChanged.connect(self._on_tab_changed)
            # "查看选中仓库的文件"按钮：取当前选中行的仓库名
            self.search_section.view_btn.clicked.connect(
                lambda: self.search_section.selected_repo.emit(self.search_section._current_full())
            )

            self.status = QStatusBar()
            self.setStatusBar(self.status)
            self.setStyleSheet(STYLE_SHEET)
            self._refresh_status()

        def _refresh_favorites(self) -> None:
            self.fav_section.reload(_biz()[1].load())
            self._refresh_status()

        def _on_tab_changed(self, index: int) -> None:
            if self.tabs.tabText(index) == "收藏夹":
                self._refresh_favorites()

        # ---- 设置读写（写入 config.json 的新字段，与 download_dir 共存） ----
        def _load_settings(self) -> dict:
            dl, _, _, _, _, _ = _biz()
            cfg = dl.load_config()
            return {
                "latest_only": bool(cfg.get("latest_only", True)),
                "include_prerelease": bool(cfg.get("include_prerelease", False)),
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
                f"v{version.read_current()}    Token：{token_state}（{self.token_source or '无'}）    "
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
            ml.addWidget(self.switcher)
            ml.addWidget(self.precise_assets)
            layout.addWidget(mid, 1)

            self.precise_bar = DownloadBar()
            layout.addWidget(self.precise_bar)
            self.repo_assets: dict[str, list[dict]] = {}

            self.scan_btn.clicked.connect(self._on_scan)
            self.switcher.currentTextChanged.connect(self._on_switch_repo)
            self.precise_bar.button.clicked.connect(lambda: self._on_download(self.precise_assets, self.precise_bar))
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
            ml.addWidget(self.search_assets)
            layout.addWidget(mid, 1)

            self.search_bar = DownloadBar()
            layout.addWidget(self.search_bar)
            self.search_section.selected_repo.connect(self._on_search_pick)
            self.search_bar.button.clicked.connect(lambda: self._on_download(self.search_assets, self.search_bar))
            return page

        def _build_favorites_page(self) -> QWidget:
            page = QWidget()
            layout = QVBoxLayout(page)
            self.fav_section = FavoritesSection()
            layout.addWidget(self.fav_section, 1)

            mid = QGroupBox("缓存的资产（选中收藏后显示）")
            ml = QVBoxLayout(mid)
            self.fav_assets = AssetTable()
            ml.addWidget(self.fav_assets)
            layout.addWidget(mid, 1)

            self.fav_bar = DownloadBar()
            layout.addWidget(self.fav_bar)
            self.fav_bar.button.clicked.connect(lambda: self._on_download(self.fav_assets, self.fav_bar))
            self.fav_section.reload(_biz()[1].load())
            return page

        def _build_settings_page(self) -> QWidget:
            dl, fav, gh, _, _, _ = _biz()
            page = QWidget()
            layout = QVBoxLayout(page)

            ver = QGroupBox("版本筛选（扫描时生效）")
            vl = QVBoxLayout(ver)
            self.chk_latest = QCheckBox("只取最新版本")
            self.chk_latest.setChecked(self.settings["latest_only"])
            self.chk_pre = QCheckBox("包含 Pre-release（测试版，可能不稳定）")
            self.chk_pre.setChecked(self.settings["include_prerelease"])
            vl.addWidget(self.chk_latest)
            vl.addWidget(self.chk_pre)
            layout.addWidget(ver)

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

            dirc = QGroupBox("下载目录")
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
                self.precise_assets.set_assets(self.repo_assets[names[0]])
            self._refresh_status()

        def _on_switch_repo(self, name: str):
            if name in self.repo_assets:
                self.precise_assets.set_assets(self.repo_assets[name])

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
            self._save_settings_from_ui()
            self.status.showMessage(f"正在读取 {full} 的 Release 文件列表 ...")
            w = LoadRepoWorker(full, self.token, self.settings, self)
            w.done.connect(lambda _f, assets: (self.search_assets.set_assets(assets),
                                               self.status.showMessage(
                                                   f"{full}：列出 {len(assets)} 个文件，勾选后点右下角开始下载")))
            w.failed.connect(lambda err: self.status.showMessage(f"读取 {full} 失败：{err}"))
            self._keep_worker(w)
            w.start()

        def _on_fav_pick(self, key: str):
            """双击收藏夹某行 → 显示它的缓存资产。key 是 owner/repo 字符串。"""
            if not key:
                return
            _, fav, _, _, _, _ = _biz()
            store = fav.load()
            meta = store.get("repos", {}).get(fav.find_key(store, key) or "", {})
            cache = []
            for a in meta.get("assets", []):
                if isinstance(a, dict):
                    cache.append({"name": a.get("name", ""), "size": a.get("size", 0),
                                  "browser_download_url": a.get("url", "")})
            self.fav_assets.set_assets(cache)
            if cache:
                self.status.showMessage(f"{key}：显示 {len(cache)} 个缓存文件")
            else:
                self.status.showMessage("该收藏暂无缓存资产，可到精确下载页扫描一次以更新")

        def _on_download(self, table: AssetTable, bar: DownloadBar):
            assets = table.selected()
            if not assets:
                QMessageBox.information(self, "提示", "请先勾选要下载的文件")
                return
            dl, _, _, _, _, _ = _biz()
            tasks = [(str(a.get("browser_download_url", "")), str(a.get("name", ""))) for a in assets]
            tasks = [t for t in tasks if t[0]]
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
            w.all_done.connect(lambda summary: (bar.label.setText(summary), bar.button.setEnabled(True),
                                                self.status.showMessage(summary)))
            self._keep_worker(w)
            w.start()

        # ---- 设置页事件 ----
        def _save_settings_from_ui(self):
            if hasattr(self, "chk_latest"):
                self.settings["latest_only"] = self.chk_latest.isChecked()
                self.settings["include_prerelease"] = self.chk_pre.isChecked()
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
            path = QFileDialog.getExistingDirectory(self, "选择下载目录", self.dir_input.text())
            if path:
                self.dir_input.setText(path)

        def _on_apply_dir(self):
            dl, _, _, _, _, _ = _biz()
            path = self.dir_input.text().strip()
            if not path:
                QMessageBox.information(self, "提示", "目录不能为空")
                return
            dl.set_default_download_dir(path)
            self._refresh_status()
            QMessageBox.information(self, "已应用", f"下载目录已设为：{dl.resolve_download_dir()}")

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
