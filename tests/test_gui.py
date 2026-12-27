# -*- coding: utf-8 -*-
"""GUI 无头测试：纯逻辑 + 窗口构造，全程 offscreen，不联网、不碰个人文件。"""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# 必须在 import gui 之前设 offscreen，否则无显示器环境会崩
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import gui


class SelectReleasesTest(unittest.TestCase):
    """版本筛选纯逻辑（不依赖 Qt / 网络）。"""

    def test_latest_only_keeps_first(self):
        rels = [{"tag_name": "v2", "prerelease": False}, {"tag_name": "v1", "prerelease": False}]
        out = gui.select_releases(rels, True, False)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["tag_name"], "v2")

    def test_all_excludes_prerelease_and_draft_without_flag(self):
        rels = [
            {"tag_name": "v2", "prerelease": False},
            {"tag_name": "v1", "prerelease": True},
            {"tag_name": "v0", "draft": True},
        ]
        out = gui.select_releases(rels, False, False)
        self.assertEqual([r["tag_name"] for r in out], ["v2"])

    def test_include_pre_keeps_prerelease_but_not_draft(self):
        rels = [
            {"tag_name": "v2", "prerelease": False},
            {"tag_name": "v1", "prerelease": True},
            {"tag_name": "v0", "draft": True},
        ]
        out = gui.select_releases(rels, False, True)
        self.assertEqual([r["tag_name"] for r in out], ["v2", "v1"])

    def test_ignores_non_dict(self):
        self.assertEqual(gui.select_releases([None, "x", {"tag_name": "v1"}], False, False),
                         [{"tag_name": "v1"}])


@unittest.skipUnless(gui.available(), "未安装 PySide6，跳过 GUI 窗口测试")
class GuiWindowTest(unittest.TestCase):
    """窗口构造与设置读写（offscreen）。"""

    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        # 把个人数据文件指向临时目录，测试绝不碰真实 favorites.json / config.json
        import downloader as dl
        import favorites as fav
        import github_api as gh
        import ui
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        # fav 的默认参数在定义时绑定了 FAVORITES_FILE，patch 常量无效 → 包装函数指向临时文件；
        # dl.load_config/save_config 内部读全局 CONFIG_FILE，patch 常量即可生效。
        fav_file = root / "favorites.json"
        orig_fav_load, orig_fav_save = fav.load, fav.save
        self._patchers = [
            patch.object(fav, "load", lambda path=fav_file: orig_fav_load(path)),
            patch.object(fav, "save", lambda store, path=fav_file: orig_fav_save(store, path)),
            patch.object(dl, "CONFIG_FILE", root / "config.json"),
            patch.object(gh, "TOKEN_FILE", root / ".github_token"),
            patch.object(ui, "__file__", str(root / "ui.py")),
        ]
        for p in self._patchers:
            p.start()
            self.addCleanup(p.stop)
        self.window = gui.MainWindow("test-token", "本地 .github_token")

    def test_four_tabs(self):
        tabs = self.window.tabs
        names = [tabs.tabText(i) for i in range(tabs.count())]
        self.assertEqual(names, ["精确下载", "模糊搜索", "收藏夹", "历史记录", "设置"])

    def test_status_bar_shows_token(self):
        self.assertIn("Token", self.window.status.currentMessage())
        self.assertIn("已配置", self.window.status.currentMessage())

    def test_settings_shows_version_and_check_update_button(self):
        import version
        self.assertIn(version.read_current(), self.window.version_label.text())
        self.assertNotIn("vV", self.window.version_label.text())
        self.assertEqual(self.window.check_update_btn.text(), "检查更新")
        self.assertEqual(self.window._prefer_variant(), "gui")

    def test_favorites_has_one_click_update_button(self):
        self.assertEqual(self.window.fav_section.update_btn.text(), "一键更新")
        self.assertTrue(self.window.fav_section.update_btn.isEnabled())

    def test_download_bar_modes_and_release_actions(self):
        bar = self.window.precise_bar
        modes = [bar.mode_combo.itemData(i) for i in range(bar.mode_combo.count())]
        self.assertEqual(modes, ["local", "browser", "link"])
        self.assertEqual(bar.notes_btn.text(), "更新说明")
        self.assertEqual(bar.web_btn.text(), "发布页")

    def test_ask_delete_source_confirm_and_cancel(self):
        class FakeBox:
            ButtonRole = gui.QMessageBox.ButtonRole

            def __init__(self, parent=None):
                self.buttons = {}

            def setWindowTitle(self, title):
                self.title = title

            def setText(self, text):
                self.text = text

            def addButton(self, text, role):
                self.buttons[text] = object()
                return self.buttons[text]

            def setDefaultButton(self, btn):
                pass

            def exec(self):
                pass

            def clickedButton(self):
                return self.buttons["确定"] if self.click_ok else self.buttons["取消"]

        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "app.exe"
            p.write_bytes(b"fake")
            FakeBox.click_ok = False
            with patch.object(gui, "QMessageBox", FakeBox):
                self.window._ask_delete_source(p, "安装完成", "是否删除？", "安装包")
            self.assertTrue(p.exists())
            FakeBox.click_ok = True
            with patch.object(gui, "QMessageBox", FakeBox):
                self.window._ask_delete_source(p, "安装完成", "是否删除？", "安装包")
            self.assertFalse(p.exists())

    def test_checksum_setting_can_be_turned_off(self):
        self.assertTrue(self.window.chk_verify.isChecked())
        self.window.chk_verify.setChecked(False)
        self.window._save_settings_from_ui()
        import downloader as dl
        self.assertFalse(dl.load_config()["verify_checksum"])

    def test_remember_releases_maps_asset_url(self):
        rel = {"tag_name": "v1", "assets": [
            {"name": "app.zip", "browser_download_url": "https://x/app.zip"},
        ]}
        self.window._remember_releases("o/r", [rel])
        self.assertEqual(self.window.asset_releases["https://x/app.zip"], rel)
        self.assertEqual(self.window.current_release, rel)

    def test_asset_filter_by_ext_and_hidden_rows_excluded(self):
        assets = [
            {"name": "app-win.zip", "size": 10, "browser_download_url": "https://x/1"},
            {"name": "app-win.exe", "size": 20, "browser_download_url": "https://x/2"},
        ]
        self.window._set_assets(self.window.precise_assets, assets)
        bar = self.window.precise_filter
        self.assertTrue(any(bar.ext.itemText(i).startswith("ZIP") for i in range(bar.ext.count())))
        bar.ext.setCurrentIndex(bar.ext.findData("zip"))
        self.assertEqual(len(self.window.precise_assets.selected()), 1)
        self.assertEqual(self.window.precise_assets.selected()[0]["name"], "app-win.zip")
        bar.ext.setCurrentIndex(0)
        self.assertEqual(len(self.window.precise_assets.selected()), 2)

    def test_default_settings(self):
        self.assertTrue(self.window.chk_latest.isChecked())
        self.assertFalse(self.window.chk_pre.isChecked())
        import downloader as dl
        self.assertEqual(len(self.window.mirror_checks), len(dl.MIRRORS))
        self.assertGreaterEqual(len(dl.MIRRORS), 12, "线路池应该有足够多的备选线路")

    def test_settings_persist_to_config(self):
        self.window.chk_latest.setChecked(False)
        self.window.chk_pre.setChecked(True)
        self.window._save_settings_from_ui()
        import downloader as dl
        cfg = dl.load_config()
        self.assertFalse(cfg["latest_only"])
        self.assertTrue(cfg["include_prerelease"])

    def test_asset_table_check_and_filter(self):
        table = gui.AssetTable()
        table.set_assets([
            {"name": "app-windows-x64.zip", "size": 1024, "browser_download_url": "http://x/1"},
            {"name": "app-mac.dmg", "size": 2048, "browser_download_url": "http://x/2"},
        ])
        self.assertEqual(table.rowCount(), 2)
        self.assertEqual(len(table.selected()), 2)  # 默认全勾选
        table.set_all(False)
        self.assertEqual(len(table.selected()), 0)
        table.item(0, 0).setCheckState(__import__("PySide6").QtCore.Qt.CheckState.Checked)
        self.assertEqual(len(table.selected()), 1)

    def test_favorites_toggle(self):
        import favorites as fav
        # fav.load/save 已被 patch 到临时文件，直接调用即可（不碰真实 favorites.json）
        store = fav.load()
        key, action = fav.add(store, "octocat/Hello-World", stars=7)
        fav.save(store)
        self.assertEqual(action, "新增")
        self.assertEqual(fav.find_key(store, "OCTOCAT/hello-world"), key)  # 大小写不敏感
        self.window.fav_section.reload(store)
        self.assertEqual(self.window.fav_section.table.rowCount(), 1)
        # 再删一次，验证取消收藏逻辑
        self.assertIsNotNone(fav.remove(store, key))
        self.assertIsNone(fav.find_key(store, key))

    def test_search_heart_refreshes_favorites(self):
        """回归：模糊搜索点爱心收藏后，收藏夹列表必须实时刷新（曾经不刷新的 bug）。"""
        import favorites as fav
        items = [{"full_name": "microsoft/vscode", "owner": {"login": "microsoft"},
                  "stargazers_count": 170000, "description": "VS Code", "language": "TypeScript"}]
        self.window.search_section.set_results(items)
        self.assertEqual(self.window.fav_section.table.rowCount(), 0)
        btn = self.window.search_section.table.cellWidget(0, 4)  # 第 0 行的爱心按钮
        btn.click()  # 收藏
        self.assertIn("microsoft/vscode", fav.load().get("repos", {}))
        self.assertEqual(self.window.fav_section.table.rowCount(), 1)  # 收藏夹实时 +1
        btn.click()  # 取消收藏
        self.assertEqual(self.window.fav_section.table.rowCount(), 0)  # 实时 -1

    def test_view_button_enabled_after_selection(self):
        """回归：选中搜索结果行后，「查看文件」按钮应可用；未选中时禁用。"""
        items = [{"full_name": "microsoft/vscode", "owner": {"login": "microsoft"},
                  "stargazers_count": 170000, "description": "", "language": ""}]
        self.window.search_section.set_results(items)
        self.assertFalse(self.window.search_section.view_btn.isEnabled())
        self.window.search_section.table.selectRow(0)
        self.assertTrue(self.window.search_section.view_btn.isEnabled())
        self.assertEqual(self.window.search_section._current_full(), "microsoft/vscode")


if __name__ == "__main__":
    unittest.main()
