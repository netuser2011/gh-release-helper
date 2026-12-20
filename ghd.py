#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ghd —— GitHub Release 下载助手的统一命令行入口。

所有参数分派都集中在本文件的 main() 里；各界面代码各归其位：
    main.py  终端文本菜单 + 共享业务流程
    gui.py   桌面 GUI（PySide6）
    tui.py   终端全屏 TUI（Textual）
    cli.py   查找仓库 / 打印与下载链接

用法：
    ghd                        默认：终端文本菜单
    ghd --tui                  终端全屏 TUI
    ghd --gui                  图形界面
    ghd --f 关键词             查找仓库
    ghd --d user/repo          下载该仓库最新 Release 资产
    ghd --help                 查看全部参数
"""

import argparse
import sys

import ui

# 必须在 import 业务模块之前：bootstrap 的中文报错不能乱码。
ui.setup_streams()

import bootstrap

bootstrap.ensure_runtime()

import flow_common as fc

# 各界面模块延迟导入：没装 PySide6 / textual 时，文本菜单和查找下载照样能用。
# 只有真正选到某个模式才 import 对应模块，互不影响。


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ghd",
        description="GitHub Release 下载助手：搜索、收藏、一键下载",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例：\n"
            "  ghd                      # 终端文本菜单\n"
            "  ghd --tui                # 终端全屏 TUI\n"
            "  ghd --gui                # 图形界面\n"
            "  ghd --f vscode           # 查找仓库\n"
            "  ghd --d microsoft/vscode # 下载最新 Release 资产\n"
        ),
    )
    parser.add_argument("--gui", action="store_true", help="打开图形界面（PySide6）")
    parser.add_argument("--tui", action="store_true", help="进入终端全屏 TUI（Textual）")
    parser.add_argument("--text", action="store_true", help="进入终端文本菜单（默认）")
    parser.add_argument("-f", "--find", metavar="关键词", help="按名字查找仓库，按星标列出候选")
    parser.add_argument("-d", "--download", metavar="user/repo", help="下载该仓库最新 Release 资产")
    parser.add_argument("--token", default="", help="本次运行使用的 GitHub Token")
    parser.add_argument("repo", nargs="?", help="兼容写法：owner/repo 直接下载，关键词先查找")
    return parser


def main(argv: list[str] | None = None) -> int:
    """统一入口：解析参数，分派到各界面/业务模块。"""
    args = build_parser().parse_args(argv)
    token, source = fc.pick_token(args.token)

    # 显式模式优先；互斥时按命令行里更具体的选项走，先 gui 后 tui 再文本。
    if args.gui:
        import gui

        return gui.main(token, source)
    if args.tui:
        import tui

        tui.main(token, source)
        return 0

    if args.find:
        import cli

        return cli.find(args.find, token)
    if args.download:
        import cli

        return cli.download(args.download, token)

    # 位置参数兼容：owner/repo 直接下载，关键词则先查找。
    if args.repo:
        import cli

        return cli.download(args.repo, token)

    # 默认：终端文本菜单（v1.2.0 编号输入方式）。
    import main as app

    return app.run_menu(token, source)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n  已强制退出。\n")
        sys.exit(130)
    except Exception as exc:  # noqa: BLE001  兜底：落盘可读报错，而不是闪退
        ui.report_crash(exc)
        sys.exit(1)
