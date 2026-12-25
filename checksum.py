# -*- coding: utf-8 -*-
"""Release 资产的 SHA-256 校验：自动查找校验文件 / 正文哈希，并核验已下载文件。

查找顺序：
1. Release 正文里的 `SHA256SUMS` 片段或「文件名 + 64 位十六进制」；
2. 同 Release 里名字像 SHA256SUMS / checksums / *.sha256 的资产（逐一下载解析）。

纯逻辑、可离线单测：抓取校验文件文本通过 fetch_text 注入，不直接联网。
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

HEX64 = re.compile(r"\b([0-9a-fA-F]{64})\b")
_NAME_HINTS = ("sha256sum", "sha256", "checksum", "hash")
_NAME_EXTS = (".sha256", ".sha256sum", ".sha256.txt")

# SHA256 (file.zip) = <hex>  /  <hex>  file.zip  /  <hex> *file.zip
_BSD_LINE = re.compile(r"SHA256\s*\(([^)]+)\)\s*=\s*([0-9a-fA-F]{64})", re.I)
_HEX_FIRST = re.compile(r"^\s*([0-9a-fA-F]{64})\s+\*?(.+?)\s*$")
_NAME_FIRST = re.compile(r"^\s*(.+?)\s+([0-9a-fA-F]{64})\s*$")


def looks_like_sha256(text: str) -> bool:
    """判断输入是否是一个合法的 64 位十六进制 SHA-256。"""
    return bool(HEX64.fullmatch(str(text or "").strip()))


def sha256_of(path: Path | str) -> str:
    """流式计算文件 SHA-256，不把整个文件读进内存。"""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _base(name: str) -> str:
    return str(name or "").replace("\\", "/").rsplit("/", 1)[-1].strip().lower()


def parse_checksum_text(text: str) -> dict[str, str]:
    """解析 SHA256SUMS 风格的文本，返回 {小写文件名: 十六进制哈希}。"""
    out: dict[str, str] = {}
    for line in str(text or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = _BSD_LINE.search(line)
        if m:
            out[_base(m.group(1))] = m.group(2).lower()
            continue
        m = _HEX_FIRST.match(line)
        if m:
            out[_base(m.group(2))] = m.group(1).lower()
            continue
        m = _NAME_FIRST.match(line)
        if m:
            out[_base(m.group(1))] = m.group(2).lower()
    return out


def find_in_body(body: str, filename: str) -> str:
    """从 Release 正文里找目标文件对应的 SHA-256；找不到返回空串。"""
    target = _base(filename)
    if not target:
        return ""
    table = parse_checksum_text(body)
    if target in table:
        return table[target]
    # 正文里直接写「xxx.zip 的 SHA256 是 <hex>」这类自由文本：按行找同时含文件名和哈希的行
    for line in str(body or "").splitlines():
        if target in _base(line):
            m = HEX64.search(line)
            if m:
                return m.group(1).lower()
    return ""


def checksum_assets(release: dict) -> list[dict]:
    """挑出同 Release 里可能存放校验和的资产，按名字明显程度排序。"""
    from github_api import release_assets
    out = []
    for asset in release_assets(release):
        name = str(asset.get("name") or "")
        low = name.lower()
        if low.endswith(_NAME_EXTS) or any(h in low for h in _NAME_HINTS):
            out.append(asset)
    out.sort(key=lambda a: (0 if "sha256" in str(a.get("name", "")).lower() else 1))
    return out


def find_checksum(release: dict, filename: str, fetch_text=None) -> str:
    """自动查找目标文件的 SHA-256；fetch_text(url) 用于读取校验文件文本。

    找不到或抓取失败都返回空串，不抛异常——由调用方决定是否让用户手动输入。
    """
    target = _base(filename)
    if not target or not isinstance(release, dict):
        return ""
    got = find_in_body(release.get("body", ""), filename)
    if got:
        return got
    for asset in checksum_assets(release):
        url = str(asset.get("browser_download_url") or "")
        if not url or fetch_text is None:
            continue
        try:
            text = fetch_text(url)
        except Exception:  # noqa: BLE001 - 校验文件抓不到不算下载失败
            continue
        got = parse_checksum_text(text).get(target, "")
        if got:
            return got
    return ""


def verify_file(path: Path | str, expected: str) -> bool:
    """实际哈希与期望值比对（大小写不敏感）。"""
    want = str(expected or "").strip().lower()
    return bool(want) and looks_like_sha256(want) and sha256_of(path) == want
