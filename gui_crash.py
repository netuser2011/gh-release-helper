#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""无控制台时的报错出口：用 Windows 原生消息框（MessageBox）弹致命错误。

背景：GUI 版 PyInstaller 打包时用 ``console=False``（双击无黑框），此时
``sys.stdout`` / ``sys.stderr`` 是 ``None``，任何 ``print`` 都会凭空消失或直接
抛 ``AttributeError``。bootstrap 在启动早期、PySide6 还没 import 时就要报「Python
太老 / 缺依赖」这类错，不能依赖 Qt。于是这里用 Windows API 原生弹窗，
零第三方依赖，只在 Windows 上有意义。

设计：
- 只在「确实没有控制台」时才弹窗（``sys.frozen`` 且 ``sys.stderr is None``）；
  源码运行（有终端）不打扰，仍走普通 print。
- 弹窗失败也不能挡住写 crash.log：所有路径都先落盘再弹。
"""

from __future__ import annotations

import sys


def has_console() -> bool:
    """当前进程是否真的连着一个控制台。

    console=False 打包时 sys.stderr 是 None；源码 / console=True 时是真的流。
    """
    return sys.stderr is not None


def show_message_box(title: str, message: str) -> None:
    """弹出 Windows 原生消息框（MB_ICONERROR）。失败则静默——crash.log 已落盘。

    用 ctypes 直接调 user32，不依赖任何第三方库；非 Windows 平台直接返回。
    """
    try:
        import ctypes

        # MB_ICONERROR(0x10) | MB_OK(0x0) | MB_TOPMOST(0x40000)
        ctypes.windll.user32.MessageBoxW(0, str(message), str(title), 0x10 | 0x40000)
    except Exception:  # noqa: BLE001 - 弹窗是增强，任何意外都不能挡住退出
        pass
