#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""下载历史持久化：每次成功落盘的文件都记一条，存进 history.json。

设计动机：下载完成时弹窗问「运行/解压/预览」，若用户当时没空处理，
关掉弹窗就很难再找回那个文件。历史记录把文件名、所属仓库、星标、
落盘路径、下载时间都记下来，让用户事后能在「历史记录」标签页里
重新运行 / 解压 / 预览 / 删除。

与 favorites.py 保持一致的：
- 文件不存在 → 返回空结构，不报错。
- 文件损坏 → 改名备份成 .bak 后返回空结构，绝不让程序崩在这里。
- 写入走「先 .tmp 再 replace」的原子写，避免写到一半损坏。
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import cast

import models

HISTORY_FILE = Path(__file__).resolve().with_name("history.json")
SCHEMA_VERSION = 1
# 最多保留多少条；超出时最旧的会被丢弃，避免 history.json 无限膨胀
MAX_ENTRIES = 200


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def load(path: Path = HISTORY_FILE) -> models.HistoryStore:
    """读取历史。文件不存在给空结构；损坏时改名备份后重建。"""
    if not path.is_file():
        return {"version": SCHEMA_VERSION, "items": []}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        try:
            path.replace(path.with_name(path.name + ".bak"))
        except OSError:
            pass
        return {"version": SCHEMA_VERSION, "items": [], "_recovered": True}

    if not isinstance(raw, dict) or not isinstance(raw.get("items"), list):
        return {"version": SCHEMA_VERSION, "items": []}
    raw.setdefault("version", SCHEMA_VERSION)
    raw["items"] = [v for v in raw["items"] if isinstance(v, dict)]
    return cast(models.HistoryStore, raw)


def save(store: models.HistoryStore, path: Path = HISTORY_FILE) -> None:
    """原子写入：先落临时文件再替换；失败时不留垃圾文件。"""
    payload = {"version": store.get("version", SCHEMA_VERSION),
               "items": store.get("items", [])}
    tmp = path.with_name(path.name + ".tmp")
    try:
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8")
        tmp.replace(path)
    except OSError:
        tmp.unlink(missing_ok=True)
        raise


def add(store: models.HistoryStore, *, name: str, owner: str = "", repo: str = "",
        full_name: str = "", stars: int = 0, path: str = "", url: str = "",
        kind: str = "other") -> models.HistoryRecord:
    """新增一条历史（插到最前）。同路径已存在时先删掉旧记录再插，避免重复。

    达到上限时丢弃最旧的若干条。返回刚写入的记录，方便界面立刻刷新。
    """
    items = store.setdefault("items", [])
    # 同路径去重：如果之前已经记过同一个落盘路径，先删掉旧的
    if path:
        items[:] = [r for r in items if r.get("path") != path]
    record: models.HistoryRecord = {
        "name": name,
        "owner": owner,
        "repo": repo,
        "full_name": full_name or (f"{owner}/{repo}" if owner and repo else full_name),
        "stars": stars,
        "path": path,
        "url": url,
        "kind": kind,
        "downloaded_at": _now(),
    }
    items.insert(0, record)
    # 超限：丢掉最旧的（列表已按时间倒序，最旧在尾部）
    if len(items) > MAX_ENTRIES:
        del items[MAX_ENTRIES:]
    return record


def remove(store: models.HistoryStore, index: int) -> models.HistoryRecord | None:
    """按序号删除一条历史，返回被删掉的记录（调用方据此决定要不要删原文件）。"""
    items = store.get("items", [])
    if 0 <= index < len(items):
        return items.pop(index)
    return None


def entries(store: models.HistoryStore) -> list[models.HistoryRecord]:
    """按下载时间倒序返回全部历史（最新的在前）。"""
    return list(store.get("items", []))


def count(store: models.HistoryStore) -> int:
    return len(store.get("items", []))
