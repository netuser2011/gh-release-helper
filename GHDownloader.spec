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
    # GUI 骨架阶段保持 console=True：TUI 与 bootstrap 报错都依赖控制台。
    # 等 GUI 界面定型、并安装 PySide6 后，再改 console=False 实现「双击无黑框」，
    # 届时 bootstrap.fatal_exit 需改为弹窗呈现（见 gui.py 的 ImportError 兜底）。
    console=True,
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
