# -*- mode: python ; coding: utf-8 -*-
# 一个 spec 打两个界面版本，用环境变量 GHD_VARIANT 切换：
#   GHD_VARIANT=gui （默认）→ 入口 main.py，frozen 默认进 GUI → dist/GH Downloader GUI/
#   GHD_VARIANT=tui          → 入口 ghd.py，默认进终端编号菜单 → dist/GH Downloader TUI/
# 便携版 zip 与 setup.iss 的安装版都从对应目录出，路径一律相对 spec 所在目录。
import os

_variant = os.environ.get('GHD_VARIANT', 'gui').lower()
_is_tui = _variant == 'tui'
_entry = 'ghd.py' if _is_tui else 'main.py'
_appname = 'GH Downloader TUI' if _is_tui else 'GH Downloader GUI'

a = Analysis(
    [_entry],
    pathex=[],
    binaries=[],
    datas=[('version.txt', '.')],
    hiddenimports=['truststore._api', 'truststore._windows', 'truststore._openssl'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

# GUI 版 console=False：双击直接出图形窗口、无黑框，关 GUI 不会牵连控制台。
# 无控制台时 bootstrap.fatal_exit 会改用 Windows 消息框弹错误（见 gui_crash.py），
# 不会再出现「报错无处显示」。TUI 版必须保留 console=True（终端界面本身依赖控制台）。
# 即：只有 TUI 变体才要控制台窗口，GUI 变体不要。
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=_appname,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=_is_tui,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icon.ico'],
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name=_appname,
)
