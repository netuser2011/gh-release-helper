#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""入口前置检查：Python 版本与第三方依赖。

这个模块有两条例外规矩，别随手改：

1. 只用标准库，且不写 ``from __future__ import annotations``。它是「Python 太老」
   和「requests 没装」这两类问题的报错出口，自己必须先能跑起来。
2. 失败时不能直接 ``sys.exit(消息)``。双击运行时命令行窗口会在打印的同一瞬间关闭，
   用户看到的是「闪退」而不是一句话说明，所以这里坚持打印 + 落盘 + 等按键。
"""

import os
import sys
import time
import traceback

MIN_PYTHON = (3, 10)

# 终端文本菜单必需的依赖；缺任意一个都启动不了。
# textual 只给留在仓库里的旧全屏 TUI（tui.py）用，终端默认不再进它，故不强制检查。
# PySide6 只给 GUI 版本用，且 gui.py 延迟导入 + 自行提示，所以也不列入强制检查。
REQUIRED_MODULES = ("requests", "httpx", "truststore")


def _crash_log_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "crash.log")


def _append_log(message):
    try:
        with open(_crash_log_path(), "a", encoding="utf-8") as fh:
            fh.write("\n[%s] Python %s\n%s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"),
                                                 sys.version.split()[0], message))
        return _crash_log_path()
    except OSError:
        return ""


def _wait_for_enter():
    """有人坐在键盘前时才等按键；管道和自动化输入要立刻返回，否则会卡住。"""
    if not (sys.stdin and sys.stdin.isatty()):
        return
    try:
        input("\n按回车键退出 ...")
    except (EOFError, KeyboardInterrupt):
        pass


def fatal_exit(message, err=None, code=1):
    """打印致命错误、写进 crash.log、等用户按键后再退出。

    console=False 打包的 GUI 版没有控制台（sys.stderr 为 None）：此时 print 无处
    可显示，改为同时用 Windows 消息框弹出错误，保证用户看得见、不会闪退成「什么都没发生」。
    """
    # 先拼好完整文本：print 和弹窗共用一份，crash.log 也用它。
    import io
    buf = io.StringIO()
    buf.write("\n" + str(message) + "\n")
    if err is not None:
        import traceback
        buf.write("\n")
        buf.write("".join(traceback.format_exception(type(err), err, err.__traceback__)))
    full = buf.getvalue()

    if hasattr(sys.stderr, "write"):
        # 源码 / console=True：照原样打印到终端，开发时看得见。
        print(full, file=sys.stderr)
    saved = _append_log(message)
    if saved and hasattr(sys.stderr, "write"):
        print("（上面的内容也已写入 %s）" % saved, file=sys.stderr)

    # 无控制台（console=False 打包的 GUI 版）：用原生消息框弹出来。
    if not hasattr(sys.stderr, "write"):
        try:
            import gui_crash

            gui_crash.show_message_box(
                "GitHub Release 下载助手 - 启动失败",
                full + ("\n\n（详细日志已写入 %s）" % saved if saved else ""),
            )
        except Exception:  # noqa: BLE001 - 弹窗失败也不影响退出
            pass

    if hasattr(sys.stderr, "write"):
        sys.stderr.flush()
        _wait_for_enter()
    raise SystemExit(code)


def ensure_runtime():
    """检查 Python 版本与终端必需的第三方依赖，通过则返回 requests 模块。"""
    if sys.version_info < MIN_PYTHON:
        fatal_exit(
            "需要 Python %d.%d 或更高版本，当前是 %s。\n"
            "升级 Python 后再运行即可，代码本身没有问题。"
            % (MIN_PYTHON[0], MIN_PYTHON[1], sys.version.split()[0])
        )
    missing = []
    for module in REQUIRED_MODULES:
        try:
            __import__(module)
        except ImportError as err:
            missing.append(module)
    if missing:
        hint = ""
        if "requests" in missing:
            # 顺带覆盖「Python 自带 _ssl 编译坏了导致 requests 装不上」这种
            hint = "\n（若安装时报 _ssl / OpenSSL 缺失，属于装 Python 时的问题，重装一次官方安装包通常就好。）"
        fatal_exit(
            "缺少第三方依赖：%s\n请先执行：pip install -r requirements.txt\n"
            "如果本机装了多个 Python，用这条更稳：python -m pip install -r requirements.txt\n"
            "双击 Run.bat 会在首次运行时自动执行上面这条；手动运行请先确认它装成功了。"
            + hint,
        )
    import requests
    # 让 requests / httpx 信任系统证书：Watt Toolkit 等代理工具的根证书装在系统里，
    # certifi 不认会报 SSL 错误。truststore 注入失败也不影响运行，所以顺带做。
    try:
        import syscert

        syscert.ensure_system_certs()
    except Exception:  # noqa: BLE001  证书是增强项，任何意外都不能挡住启动
        pass
    return requests
