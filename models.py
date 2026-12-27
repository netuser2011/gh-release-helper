#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""跨模块共享的数据结构类型定义（TypedDict）。

项目以前用裸 ``dict`` 传递 release / asset / favorite，字段名拼错要到运行时才暴露。
这里把这些「在多个模块间流转」的字典收成显式类型，让 mypy 能检查字段名与取值。

设计取舍：
- 全部字段用 ``total=False``（可选）：GitHub API 返回的字段并不稳定，本项目又全程用
  ``.get()`` 防御式取值，强行要求字段必填只会制造噪音。类型的价值在于「拼写检查」，
  而不是「逼调用方构造完整字典」。
- 取值类型按「本项目实际怎么用」来定，而不是 GitHub API 的官方 schema：很多字段我们
  从来没读过，就不写进来；确实会读的字段按实际出现的类型标注。
"""

from __future__ import annotations

from typing import TypedDict


class Asset(TypedDict, total=False):
    """一个 Release 资产（安装包 / 压缩包）。

    对应 GitHub API 返回的 ``release["assets"][i]``；收藏缓存里简化成只有 name/size/url
    三项（见 ``favorites.CachedAsset``），结构相近但更精简。
    """

    name: str
    size: int
    browser_download_url: str
    # 仅 Release 原始资产里才有，收藏缓存里没有；本项目只读不写。
    download_count: int
    content_type: str


class Release(TypedDict, total=False):
    """一个 GitHub Release。"""

    tag_name: str
    name: str
    body: str
    html_url: str
    prerelease: bool
    draft: bool
    assets: list[Asset]


class RepoMeta(TypedDict, total=False):
    """仓库元信息：搜索候选与 get_repo 返回的结构。"""

    full_name: str
    description: str
    language: str
    homepage: str
    stargazers_count: int


class CachedAsset(TypedDict, total=False):
    """收藏夹里缓存的资产快照（favorites.json 里存的精简版）。"""

    name: str
    size: int
    url: str


class FavoriteRecord(TypedDict, total=False):
    """favorites.json 里某一条收藏的记录。"""

    added_at: str
    updated_at: str
    stars: int
    description: str
    language: str
    last_tag: str
    assets: list[CachedAsset]


class FavoriteStore(TypedDict, total=False):
    """favorites.json 的顶层结构。``repos`` 以 ``owner/repo`` 为键。"""

    version: int
    repos: dict[str, FavoriteRecord]
    # 损坏重建时打的标记，提示界面「原文件已备份成 .bak」
    _recovered: bool


class HistoryRecord(TypedDict, total=False):
    """history.json 里某一条下载历史记录。

    每条对应一次「成功落盘」的下载：记录文件名、所属仓库、下载时间与文件路径，
    方便用户事后在「历史记录」标签页里找回当时下载的东西。
    """

    name: str           # 下载的文件名（如 PowerToysSetup.exe）
    owner: str          # 作者（owner）
    repo: str           # 仓库名（不含 owner）
    full_name: str      # owner/repo，便于显示
    stars: int          # 下载时的星标快照（拿不到时为 0）
    path: str           # 落盘后的绝对路径
    url: str            # 原始浏览器下载 URL
    kind: str           # launch / archive / other（由 post_download.kind_of 判定）
    downloaded_at: str  # 下载完成时间，YYYY-MM-DD HH:MM:SS


class HistoryStore(TypedDict, total=False):
    """history.json 的顶层结构。``items`` 是按时间倒序的列表。"""

    version: int
    items: list[HistoryRecord]
    # 损坏重建时打的标记，提示界面「原文件已备份成 .bak」
    _recovered: bool
