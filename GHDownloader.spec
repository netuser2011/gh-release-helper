# -*- mode: python ; coding: utf-8 -*-
# 打包产物：dist/GH Downloader/GH Downloader.exe + _internal/（含 version.txt）
# 便携版 zip 与 setup.iss 的安装版都从这个目录出，路径一律相对 spec 所在目录。

a = Analysis(
    ['main.py'],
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
    name='GH Downloader',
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
    name='GH Downloader',
)
