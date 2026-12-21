# Contributing

Thanks for improving this little tool. Reading these rules first saves a round of back-and-forth.

## Setup

```bash
git clone <your repo URL>
cd gh-release-helper
python -m pip install -r requirements.txt
python main.py                              # enter the interactive menu
```

- Python 3.10+ (`.github/workflows/ci.yml` runs on 3.10 / 3.11 / 3.12 / 3.13; verify 3.10 locally for syntax compatibility).
- The terminal menu needs three third-party packages: `requests` (GitHub REST API reads), `httpx` (downloads / speed tests, asyncio concurrency), `truststore` (injects system-trusted CAs into ssl, matching the browser's trust baseline). `textual` is only for the legacy full-screen TUI kept in the repo (`tui.py`); it is not the default and can be skipped.
- The GUI is a separate surface using `PySide6` (`gui.py`, imported lazily). The terminal UI renders its own tables / banners / progress bars — do not add `colorama` / `tqdm` / `urwid` or similar rendering dependencies.

## Running tests

```bash
python -m unittest discover -s tests          # full suite, 284 cases
python -m unittest tests.test_ui -v           # one file
python -m unittest tests.test_core.DownloadTest.test_bytes_land_in_one_file
```

All tests are offline: network calls use fake responses (`patch_get` / `patch_stream`), and disk writes use temp directories. Keep this constraint for new tests — CI has no GitHub token, so any test hitting the real API will flake red on rate limits.

## Code conventions

- **Comments and user-facing text are in Chinese**; comments explain *why*, not *what the line does*.
- Prefer mature libraries to reduce code: the existing `requests` / `httpx` / `rich` / `truststore` choices follow this principle. Before adding a dependency, explain its value in an issue, keep the total under 5, and update `requirements.txt`, the README "Requirements" section, and CI.
- Minimum Python is 3.10, so `Path | None` style syntax is fine; no need for `from __future__ import annotations`.
- `bootstrap.py` is an exception: it uses only the standard library and no `from __future__ import annotations`, because it is the error path for "Python too old / missing dependency" and must run first.
- Convert all expected failures into typed exceptions with Chinese explanations: `gh.GitHubError` / `dl.DownloadError`. The UI layer displays them; don't `print` and `return None`, and don't swallow errors with a bare `except:`.
- Anything written to the user's disk must be atomic: write `.tmp` then `replace()`, and on failure delete the temp file and re-raise. `favorites.json` and `config.json` both follow this.
- Never put a token, repo name, author name, or file type in the source. These come only from CLI arguments, environment variables, local files, or terminal input.
- Use `ui.pad` / `ui.truncate` for tables and truncation — they compute display width so mixed Chinese/English text stays aligned.
- **`StartTUI.bat` / `StartGUI.bat` must be ASCII-only, CRLF line endings, and use `if errorlevel N` for exit codes.** Both rules came from real bugs: after `chcp 65001`, cmd.exe re-reads the batch file by byte offset, so a Chinese character can split a line and the tail gets executed as a command; `%errorlevel%` inside a `(...)` block expands at parse time to the old value. Chinese prompts are always printed by Python; `.editorconfig` pins these files to CRLF.

## Adding features

- **New menu item**: edit `MENU_ITEMS` and `dispatch()` in `main.py`. The terminal is the only default entry; `tui.py` is the legacy full-screen surface — if still maintained, keep its `MENU` numbering in sync (historical pitfall: 4 check updates / 5 config token / 0 exit, while the fallback menu once had 4 exit / 5 check updates / 0 config token). `dispatch` returns only `pause` / `again`. The main menu clears and redraws, so anything the user must read has to go through `notice`, not a bare `print`.
- **Options 1-4 are the four core flows — don't add more there**: put support features in `SUPPORT_ITEMS` (`5` configure token, `0` exit), handled by separate branches in the main loop, not in `dispatch()`. This keeps the README's "four menu items" promise in sync with the UI.
- **New download method**: edit the option table in `do_download()`; keep the disk-writing logic in `downloader.py`, the UI layer never touches HTTP.
- **New API capability**: API wrappers go only in `github_api.py`, all through `request_json()`, so rate-limit / SSL / proxy error branches aren't duplicated.

## Before opening a PR

```bash
python -m py_compile main.py cli.py tui.py flow_common.py self_update.py post_download.py pager.py github_api.py downloader.py version.py favorites.py ui.py syscert.py bootstrap.py
python -m unittest discover -s tests
```

Manually run `StartTUI.bat` once in a Chinese Windows console (default GBK) and confirm:

1. The UI doesn't crash and emoji render correctly;
2. Deliberently mistype a repo name — the error stays on screen instead of being wiped by the next redraw;
3. All four download-directory branches work.

Record user-visible changes under `[Unreleased]` in `CHANGELOG.md`.

## Opening an issue

Use the templates in `.github/ISSUE_TEMPLATE/`. For bugs include: Python version, OS, the full command, and the contents of `crash.log` (delete token-related lines first — normally none are present, but a quick check is safer).
