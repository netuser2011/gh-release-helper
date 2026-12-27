# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/lang/zh-CN/).

## [2.2.0] - 2026-12-27

### Added

- **GUI "History" tab (highlight)**: A new "History" tab on the top bar, placed between Favorites and Settings. Every successful download is automatically recorded to `history.json` (file name, author/repo, stars snapshot, saved path, original download URL, file kind, download time). Even if you dismiss the post-download "Run/Extract/Preview" dialog, the file can always be found here later. The list is reverse-chronological; each row shows name, author/repo, stars, download time, and an action button group:
  - **Run** (exe/msi) or **Extract** (zip) — reuses `post_download.launch/extract`
  - **Open in browser** — opens the asset's Release page (falls back to the repo page when no URL)
  - **Show in Explorer** — locates the file in File Explorer
  - **Delete** — prompts "Delete the original file too? / Remove from history only"; auto-degrades to "remove from history only" when the file no longer exists on disk
- **Non-blocking writes**: a failed history write only shows a status-bar message and never affects whether the download itself counts as successful.
- **Dedup & cap**: re-downloading the same path overwrites the old entry; the store keeps at most 200 entries, dropping the oldest automatically.
- **Corruption recovery**: a corrupted `history.json` is renamed to `.bak` and rebuilt empty, matching `favorites.json`.

### Changed

- **Version bump**: `version.txt` is now `V2.2.0`; `pyproject.toml`, `setup-gui.iss`, and `setup-tui.iss` updated in sync.
- **GUI build switched to Windows GUI subsystem**: `GHDownloader.spec` now uses `console=False` for the GUI variant (TUI keeps `console=True`). Double-clicking the GUI no longer opens a black console window, and closing the GUI no longer drags down a console.
- **GUI error fallback without console**: new `gui_crash.py` — when frozen and there is no console, `bootstrap.fatal_exit` shows a Windows message box and writes `crash.log`, so errors are never silently swallowed.
- **README language switch**: both README.md and README.en.md now carry a "简体中文 · English" link row at the top, so the GitHub home page can jump to the English version (previously it only showed Chinese).
- **Typing coverage**: `models.py` adds `HistoryRecord` / `HistoryStore` TypedDicts; `downloads_history.py` joins the mypy scope; `py-modules` and the CI compile list are updated.

### Docs

- Bilingual README / CHANGELOG / RELEASE_NOTES / PUBLISHING synced to 2.2.0; 318 offline test cases (including the history module and tab-bar assertion).

## [2.1.0] - 2026-12-26

### Added

- **GUI self-update (highlight)**: A new "Program Version / Update" section at the top of Settings shows the current version and a "Check for Updates" button. Clicking it checks the latest Release in a background thread; when a newer version exists, a dialog displays "New version found: old → new" with release notes and offers "Download Now / Download Later". After downloading it asks whether to run the installer, and if running from the install directory advises closing the program to complete the upgrade. The GUI edition only ever picks a GUI installer and never falls back to the TUI build (if no GUI package exists in the new release, it reports an error instead).
- **TUI features brought back to GUI (highlight)**:
  - **Favorites "One-Click Update"**: A button at the bottom-right of the Favorites tab checks the latest Release of every favorite repository in turn, shows live progress in the status bar, then presents a summary of "last tag → latest tag · status" and writes back `last_tag` and the asset cache. Reuses the exact `flow_common` rate-limit protection from the terminal/TUI (40-item cap without a token, confirmation above 30, quota precheck, 0.5 s interval, stop on 403/429).
  - **Three download methods**: The download bar dropdown offers "Download locally / Open in browser / Copy link only", matching the terminal version.
  - **Post-download handling**: exe/msi installers ask whether to launch; zip archives are extracted automatically and ask whether to delete the archive (reusing `post_download`).
  - **Release notes / Release page**: Two buttons on the download bar load the Release body in a dialog in the background, or open the Release page in the browser.
  - **Type filtering**: A platform and extension filter bar above the asset list lists each type with its file count, ordered by `TYPE_ORDER`.
- **SHA-256 verification**: After download, automatically finds the hash in the Release body or in `SHA256SUMS` / `checksums.txt` / `*.sha256` assets and verifies the file. When no hash is found, a dialog lets the user paste an official hash or skip. On mismatch it shows expected vs. actual hashes and asks whether to delete the file, and never auto-launches or extracts it. A Settings toggle disables all checks and prompts.
- **Path variable expansion**: The download directory accepts `%APPDATA%` / `%USERPROFILE%` / `~` alongside a "Browse..." button that opens the system folder picker; terminal and GUI share `downloader.expand_path()`.

### Changed

- **Version bump**: `version.txt` is now `V2.1.0`; `setup-gui.iss`, `setup-tui.iss`, and `pyproject.toml` updated in sync.
- **Status bar version display**: Removed the redundant `v` prefix so `vV2.0.0` no longer appears.
- **Hidden rows excluded from download**: `AssetTable.selected()` skips rows hidden by filters, preventing accidental downloads.

### Fixed

- `set_default_download_dir()` no longer treats `%APPDATA%` as a relative path appended to the current directory.
- Added `checksum` to `py-modules` in `pyproject.toml` so pipx installs include it.

### Documentation

- Bilingual README / CHANGELOG / RELEASE_NOTES / CONTRIBUTING / PUBLISHING / SECURITY and the website updated for 2.1.0; 310 offline test cases (including checksum, GUI updates, and filtering).

## [2.0.0] - 2026-12-20

### Added

- **`ghd` command-line entry point**: Install once like `nmap` and run `ghd <arguments>` anywhere, no need to type `python main.py` again. Argument dispatch is centralized in `main()` of `ghd.py`, with each interface's code in its own place. On Windows, add the project directory to PATH to use `ghd.cmd`; you can also use `pip install -e .` to register a global `ghd` command via `pyproject.toml`.
- **`--f` / `--d` direct search and download**: `ghd --f <keyword>` searches repositories by name and lists candidates by stars, while `ghd --d user/repo` goes straight into the download flow for that repository's latest Release; both are implemented by `find()` / `download()` in `cli.py`.
- **GUI repository address box changed to multi-line**: Switched from a single-line `QLineEdit` to a wrappable `QTextEdit` (about 4 lines tall), so the label's "one per line" now truly holds — you can paste multiple repositories at once for a batch scan.
- **Three interfaces kept independent**: `main.py` (terminal text menu), `tui.py` (terminal full-screen TUI), `gui.py` (desktop GUI), and `cli.py` (search/download) are layered, with modules lazily imported on demand, so not having PySide6 / textual installed does not affect the other modes.
- **GUI / TUI dual distributions**: Release packages are split into two sets by default entry point — the GUI edition opens the graphical interface on double-click, the TUI edition opens the terminal numbered menu, each with an installer and a portable build; `GHDownloader.spec` uses the `GHD_VARIANT` environment variable to switch the entry point and output name.
- **`ghd` command-line installation**: `pyproject.toml` declares the `ghd` console command, which can be installed as a single command with pipx (`pipx install gh-release-helper`), letting you run `ghd <arguments>` from any directory. The winget manifest has been submitted as a PR, but validation did not pass, so it is not available yet.

### Changed

- **Terminal default returns to the v1.2.0 numbered-input style**: Running from source now enters the text menu by default — just type 1/2/3, no mouse clicks needed; the full current feature set is retained (resumable downloads, concurrent segmentation, multi-line speed testing, batch update checks, program self-update, and more). The full-screen TUI is now entered explicitly via `--tui` and is no longer the default.
- **Terminal startup no longer hard-depends on textual**: `bootstrap`'s required dependencies dropped from four to three — `requests` / `httpx` / `truststore`; `textual` only serves the optional `--tui`, and `PySide6` only serves `--gui`.
- **Version bump**: `version.txt` is the single source of truth, raised to `V2.0.0` for this release, with packaging and installer configuration updated in sync.

### Documentation

- README / CONTRIBUTING / PUBLISHING / SECURITY and the website were rewritten to match the current code: added `ghd` usage and PATH configuration, interface layering documentation, and removed the old statement that "the full-screen TUI is the default".
- Completed the changelog entry for this version and synced the release body to `RELEASE_NOTES.md`.

## [1.3.1] - 2026-11-24

### Changed

- **Menu numbers unified across the two interfaces**: The text menu under `GHR_NO_TUI` / pipes / CI previously had "4 exit, 5 check updates, 0 configure Token", which clashed with the full-screen TUI's "4 check updates, 5 configure Token, 0 exit" — the same number did different things in the two interfaces. Now both interfaces assign the same action to the same number, and all "press 0 to configure Token" prompts in the status line, rate-limit messages, and Token guidance have been changed to press 5; the CI Windows smoke test was updated accordingly to feed `0`.
- Removed the `mas` / `kmassix` suffixes, which do not actually exist, from the asset-type priority display table; suffixes not on the list still rank after common types by count, and filtering behavior is unchanged.

### Improved

- **Startup dependency checks aligned with requirements.txt**: `bootstrap` now checks the four dependencies requests / httpx / textual / truststore and reports whichever is missing, instead of discovering a missing library only after entering the menu.
- **Batch-check quota preflight runs only once**: `/rate_limit` is checked once before entering the loop and decremented locally inside it, instead of being called once per repository (same behavior, half the network round-trips).

### Fixed

- Fixed downloads failing across the board when proxy tools are running: proxy tools often write IPv6 literals (`[::1]`, `::1`) into `NO_PROXY`, and httpx 0.28 parses each entry as a URL and throws `InvalidURL: Invalid port`, so neither line speed testing nor terminal downloads could run at all. Now `NO_PROXY` is temporarily cleaned while constructing the httpx client, and the environment variable is restored immediately afterward; the `requests` path is unaffected.
- Fixed the TUI "check updates" silently trimming results when there are many favorites: without a Token, more than 40 would quietly check only the first 40, and more than 30 would be cut to 30 without asking — inconsistent with the CLI menu's "reject outright / ask first" behavior. Both interfaces now share `flow_common.plan_favorite_check`, with identical rejection conditions, confirmation dialogs, and message text (confirmation must happen on the main thread, so the TUI now computes the targets first and then starts the background request).
- Fixed non-reproducible release artifacts: `GHDownloader.spec` previously used single-file packaging, neither included `version.txt` nor matched the actually released onedir directory layout (packaging from it would produce a bundle missing the version file in `_internal`, causing the program to report `V0.0.0` and always prompt for updates). Now only one spec consistent with the published artifact is kept, and the leftover `ghfind.spec` has been removed.
- Fixed three version-controlled files hard-coding the local username and Desktop path (the icon in `GHDownloader.spec`, the icon in `ghfind.spec`, and the packaging source directory in `setup.iss`): all were changed to paths relative to the repository root, so switching machines requires no file edits; the "do not hard-code the local username" self-check in step 0 of `PUBLISHING.md` had previously missed `*.spec` / `*.iss`, which is now covered as well.
- Fixed the TUI "check updates" lacking rate-limit protection: the 40-item cap without a Token, 30-item trim with a Token, 0.5-second interval, early stop on low quota, and batch halt on 403/429 now share `flow_common.iter_favorite_repos` with the CLI menu, so both paths use the same safeguards.
- Fixed the timeout/exception paths of concurrent speed testing in `probe_lines`: tasks with exceptions in `done` no longer have bare `result()` calls throw through the download flow (they are converted into a "speed test exception" detail for that line), and cancellation of unfinished tasks now waits until `asyncio.wait` wraps up, so no more "Task was destroyed" warnings are left behind.
- Fixed `open()` failing outright when an asset filename matches a Windows reserved device name (CON / NUL / COM1, etc.): an underscore is now appended automatically when a sanitized name contains one of these reserved names.
- Fixed the TUI self-update recognizing only exe files: it now shares `self_update.pick_installer` with the CLI, so a zip can serve as a fallback when there is no Setup.exe.
- Fixed a leftover old key binding in the `version.py` docstring ("press 5 in the terminal to update automatically"): self-update is attached to menu 4 "check updates" in both interfaces.

### Documentation

- README rewritten to match the current code: added the two capabilities "program self-update" and "the same key bindings in both interfaces", added an environment variable table (`GITHUB_TOKEN` / `GHR_DOWNLOAD_DIR` / `GHR_THREADS` / `GHR_NO_TUI` / `NO_COLOR` / `FORCE_COLOR` / `REQUESTS_CA_BUNDLE`) and a local files table (including the version source of truth `version.txt`, `.part` / `.part.meta` for resumable downloads, and `.bak` backups of corrupted favorites), plus a "Known Limitations" section spelling out that SHA-256 is not verified, that the program cannot overwrite itself when run from the installation directory, and that mirror lines pass through third-party servers.
- The privacy statement no longer claims "no automatic updates": self-update has been a real feature since v1.3.0, so it now explains that it only triggers after the user clicks "check updates" and that both downloading and installing each require one confirmation.
- Added `GHDownloader.spec`, `setup.iss`, `icon.ico`, `docs/index.html`, and `RELEASE_NOTES.md` to the project structure, and removed post-download processing from the `downloader.py` responsibility description, since that work is actually handled by `post_download.py`.
- Added three feature cards to the website (proxy tool compatibility, program self-update, and no crash-on-error), with copy consistent with the code.
- Corrected the release dates of v1.1.0 / v1.1.1 in the changelog to match the actual GitHub publish times (formerly 2025-06-15 and 2026-11-21).

## [1.3.0] - 2026-11-22

### Added

- **Textual full-screen interactive interface (TUI)**: The main menu, search, repositories, assets, downloads, favorites, update check, and release notes are all now full-screen pages operable by clicking or arrow keys, with a status line at the top and key hints at the bottom; network requests run in background workers, so the interface no longer freezes.
- **Filter assets grouped by type**: Release assets are first grouped by extensions such as ZIP / EXE / MSI / TAR / APK; the list shows only types, and after you pick one it lists the specific files of that type, instead of dumping dozens of links at once.
- **Three buttons for download methods**: "Download locally in the terminal / Download with the system browser / Only print the download link" — three buttons, one click each, no need to type 1/2/3.
- **Visualized download progress and line speed testing**: The terminal download page shows the speed-test results for all 7 lines and the automatically selected line, and displays progress during download with a progress bar plus real-time speed text (progress is injected via `progress_hook`, so it is no longer swallowed by the full-screen buffer).
- **Post-download processing**: After an installer package (exe/msi, etc.) finishes downloading, a dialog asks whether to run it directly; choosing yes launches the installation wizard. After a zip finishes downloading, it is automatically extracted to a folder of the same name and you are asked whether to delete the archive. It does not write back this program's version number, nor reuse the self-update's synchronous input.
- **Copyable download-link page**: Clicking "only print download links" opens a dedicated page where an input box shows the full URL, which you can select and copy with Ctrl+C; there is also a "Copy to clipboard" button with clear feedback, instead of writing to a main-interface status bar hidden behind dialogs.
- **Favorite deletion**: Added a "Delete selected favorite" button to the favorites list; after a second confirmation it deletes the entry and refreshes the list and the top count; an empty state is shown when there are no favorites.
- **Unified back navigation**: Every page has a "← Back to previous level" button at the top, while ESC key navigation is still supported.
- **mypy type checking**: Added `pyproject.toml` and incremental type checking in CI, initially covering the four core modules `github_api.py` / `downloader.py` / `version.py` / `favorites.py`.

### Improved

- **Faster and more stable downloads**: Speed testing excludes first-byte latency (high-latency links are no longer misjudged as slow); default concurrency went from 4 to 8 lines and the cap from 8 to 16, the segmentation threshold from 2 MB to 512 KB, the read chunk from 64 KB to 256 KB, and the httpx decoding layer is skipped; when concurrency is restricted by a proxy/mirror, it automatically falls back to a single stream instead of failing outright.
- **Packaging and documentation**: The installer and portable build are consistently named `GHDownloader-Windows-V1.3.0-Setup.exe` / `.zip`.

### Fixed

- Fixed the issue where the download progress bar was swallowed by the screen buffer in the full-screen interface, leaving no speed information visible after returning to the assets page once the download finished.
- Fixed the issue where clicking "only print download links" produced no output.
- Fixed the issue where focus stayed in the input box after search results appeared, so pressing Enter could not open the repository page.
- Fixed the issue where refreshing the main interface's status line while a dialog was open threw `NoMatches` and caused background task errors.

## [1.2.0] - 2026-11-21

### Added

- **Menu 5 "check updates"**: Batch-check the latest Releases of favorite repositories, showing the previous/latest tag and update summary, then write back the tags and asset cache when done; built-in safeguards include a no-Token cap, confirmation above 30, early stop on low quota, and rate-limit interruption on 403/429.
- **Full-screen release notes viewing**: In search results, type `d` plus a number (e.g. `d3`) to view that repository's Release Markdown body in a new window, scroll with ↑/↓, press Q to go back, without opening a browser.

### Improved

- **rich-rendered interface**: Tables, banners, and progress bars now use rich, with more reliable automatic column widths and Chinese/emoji alignment; release notes are laid out with rich Markdown.
- **System certificate trust via truststore**: Replaced hand-written certificate export and merging with `truststore.inject_into_ssl()`, so running a proxy no longer causes SSL errors; an already-set `REQUESTS_CA_BUNDLE` is not overridden.
- **downloader rewritten with asyncio + httpx**: Removed threading/ThreadPoolExecutor/Lock, switched speed testing and segmented downloads to `asyncio.gather`; progress bars are handled by rich, reducing the code by 30% compared with before. Added the `httpx` dependency (`requests` is still used for the GitHub API).

## [1.1.1] - 2026-11-19

### Added

- **Windows installer (Inno Setup)**: Provides `GHDownloader-Windows-V1.1.1-Setup.exe`; double-click to install,
  which automatically creates Desktop/Start Menu shortcuts and registers an uninstall entry in "Installed apps". No Python required.
- **Portable build repackaged**: The main executable was renamed from `ghfind.exe` to `GH Downloader.exe`,
  and now consistently uses a custom application icon (dark terminal style + green download arrow).
- **Command-line download entry point**: Both the README and the website provide a one-line `wget` command to download the installer directly.
- **Winget distribution (in progress)**: Submitted an inclusion PR for `netuser2011.GHDownloader`
  to `microsoft/winget-pkgs` ([winget-pkgs#484224](https://github.com/microsoft/winget-pkgs/pull/484224)).
  That PR was closed and the manifest was not merged into the main branch, so **`winget install` does not work yet**; it will be resubmitted in a future release.

### Improved

- The main button on the website (GitHub Pages) now downloads the installer directly instead of redirecting to the Release page.
- Rewrote the "Installation" section of the README: installer / portable build come first, and running from source is now a developer option.
- Unified the version identifier as v1.1.1, eliminating the previous mix of V1.0.0 / V1.1.0.

---

## [1.1.0] - 2026-11-18

### Added

- **Resumable downloads**: An interrupted download (network loss / Ctrl+C) no longer deletes the partial file; instead `.part` +
  `.part.meta` record the completed bytes and segments, and rerunning the same download only fetches the unfinished parts.
  If the URL, total length, or ETag / Last-Modified does not match, it downloads from scratch to avoid mixing content from a changed file.
  Permanent failures (HTTP errors, an HTML page being returned, byte count mismatches) are still cleaned up completely.
- **Web page fallback when there are no assets**: When a Release has no assets, it no longer just prints one line and ends; instead it lists
  the Release page, the GitHub repository homepage, and the project website filled in by the author for you to open; after selecting a repository from search, it also
  asks first whether to download directly or visit the web page.
- **Automatic system certificate trust**: On startup, certifi certificates are merged with Windows system certificates (including root certificates installed by proxy tools such as Watt Toolkit /
  SteamTools) and deduplicated, written to `~/.gh-release-helper/ca-bundle.pem`
  and used to set `REQUESTS_CA_BUNDLE`, so SSL errors no longer occur while proxy tools are running. Only the standard library `ssl` is used,
  with no new dependencies; an already-set environment variable is not overridden, and export failures degrade silently. The main menu status line shows the certificate status.
- **Multi-threaded segmented terminal downloads**: When a file is ≥ 2 MB and the server supports `Range`, it is split into 4 segments downloaded concurrently
  (`GHR_THREADS` can be adjusted to 1-8, values outside the range are clamped). Each segment writes only its own offset, and the total byte count is verified at the end;
  if any segment fails or the byte count does not match, the `.part` file is deleted and the download starts over, leaving no partial installer behind.
- **7 lines with automatic speed testing**: The whitelist `downloader.MIRRORS` contains 1 direct GitHub connection + 6 public mirrors
  (`ghproxy.net`, `gh-proxy.com`, `ghfast.top`, `gh-proxy.org`, `gh-proxy.eu.org`,
  `ghp.keleyaa.com`), all forced to `https://`, and the terminal does not accept ad-hoc mirror addresses. When automatic speed testing is selected,
  each line concurrently fetches the first 128 KB for a throughput comparison, the table is sorted by speed and marks "◀ Selected"; manually specifying a line skips the test and uses it directly.
  If none of the lines work, the failure reason for each of the 7 lines is listed line by line instead of silently waiting until timeout.
- **Speed tests run concurrently**: Testing the seven lines serially could take up to 7 × the timeout in the worst case, making the interface look frozen; now they are all sent at once,
  and the whole thing takes only about 8 seconds; lines that do not respond are recorded as "no response after N seconds in speed test", while the rest take part in the comparison as usual.
- **`downloader.fetch()`**: The unified entry point for terminal downloads, which decides on its own whether to use multiple threads or fall back to a single stream,
  returning (file, actual method), so the interface layer no longer needs to care about segmentation details.

### Changed

- **Download methods reduced from four to three**: download locally in the terminal / launch the browser to download / only print the download link.
  The first option used to be "launch browser + download locally directly", which downloaded the same file twice —
  an issue pointed out that this did more harm than good, so now each option does only one thing.
- The former "download locally only" was upgraded to a terminal download with speed testing and concurrency, so a separate option is no longer needed;
  "open in browser only" and "print link only" remain as options 2 and 3.

### Security

- Mirror prefixes are forced to `https://`, line IDs are only accepted from the whitelist, and the terminal does not accept ad-hoc mirror addresses.
  When using a mirror, the file does pass through a third-party server and could theoretically be replaced; this trade-off is spelled out in both README and SECURITY;
  the default remains a direct connection, and you can manually specify a line at any time.
- System certificate trust includes only CAs **already trusted** on this computer (equivalent to the browser's trust decisions),
  without lowering the security baseline; the bundle is written to the user's own `~/.gh-release-helper/`,
  not to the program directory and with no hard-coded local paths, so packaged copies distributed to other computers work independently.
- The `.meta` file for resumable downloads records the URL / total length / ETag, so old progress is not reused after a file changes,
  avoiding writing new file content at offsets from the old file.

## [1.0.0] - 2026-11-17

The first version fit for public release: upgraded from "getting a link" to "getting the whole thing done in the terminal".

### Added

- **Interactive main menu**: four options — `1 search repositories / 2 view favorites / 3 add favorite / 4 exit` — all operated by number throughout,
  with no command-line arguments to memorize.
- **Search repositories by name**: enter only a repository name keyword, and the GitHub Search API lists candidates sorted by stars
  (owner/name, stars, language, description); type the number to select one, with no need to look up the owner first.
- **Persistent favorites**: entries are written to `favorites.json` keyed by `owner/repo`, along with stars, description,
  and the most recently seen tag and asset list; differences in the case of `owner` or `repo` are treated as the same entry, so no duplicates occur.
- **Two download methods**: `webbrowser` launches the system default browser, and `requests` streams directly to disk (with a
  single-line progress bar showing percentage / speed / remaining time); you can also use only the browser or only print the link.
- **Selectable download directory**: four choices before downloading — use the current default directory, change the directory for this time only, change it and remember permanently
  (written to `config.json`), or restore the system default download directory; paths support `~` and relative paths.
- **Filter by type**: first asks whether ZIP or EXE, and other types (MSI, DMG, DEB, AppImage…) are added dynamically based on the extensions actually
  present in the assets; the last option is always "All".
- **Command-line mode `cli.py`**: without entering the menu, a single command prints all links, supporting `--ext`, `--no-latest`,
  `--limit`, `--token`, and `--token-url`.
- **One-step direct access**: `python main.py files-community/Files` goes straight to the assets page;
  `python main.py files` searches first and then lets you pick a number.
- **Guided Token configuration**: on first run without a Token, it asks you to paste one, then writes it to the local `.github_token`
  (permission 600 on POSIX), with no real Token appearing anywhere in the source.
- **Menu `0` jumps straight to the Token page**: prints the official GitHub creation page address (the link already includes
  `scopes=public_repo&description=gh-release-helper`), and after confirmation hands it to the system browser to open;
  when you paste the Token back, it is stored only in the local `.github_token`, is not echoed on screen again, and takes effect immediately in this run without a restart.
  The addresses for the fine-grained Token page and the revocation page are also provided.
- **`python cli.py --token-url`**: get the creation page address without entering the menu, useful when helping someone troubleshoot remotely;
  this command only prints the address and neither reads nor writes a Token.
- **Rate-limit message tells you exactly what to do**: `API rate limit exceeded` now directly includes a clickable Token page link and
  "press 0 in the menu", instead of merely saying "configuring a Token can raise the limit".
- **`Run.bat`**: double-click to launch. It first switches the console to UTF-8 and changes to the script's directory, then finds a usable
  Python on its own (`py -3` first, `python` as fallback, both determined by checking `errorlevel` at runtime), installs `requests` from
  `requirements.txt` if it is missing, and finally uses `pause` to keep the window open. The file itself is deliberately ASCII-only, with all Chinese prompts printed by
  Python.
- **Offline unit tests**: 100+ cases under `tests/` that require no network and do not touch personal files in the project,
  all run with a single `python -m unittest discover -s tests`.

### Fixed

- **Crashes on Chinese Windows consoles**: the console's default code page is cp936 (GBK), so printing an emoji throws
  `UnicodeEncodeError` and exits immediately. On startup, stdout/stderr are reset to UTF-8
  (with `errors="replace"` as a fallback), eliminating this class of crashes entirely.
- **Errors flashing by too quickly**:
  - After the main flow raised an exception, the menu was redrawn immediately, and the first thing a redraw did was clear the screen, erasing the error message the moment it appeared.
    Now the error is reattached as a notice strip at the top of the menu after the screen is cleared, and will not be wiped away before you have read it.
  - Two early failures — an outdated Python version and `requests` not being installed — previously went through `sys.exit(message)`; when double-clicked, the
    window and the message disappeared together. Now `bootstrap.py` handles all of them uniformly: printing an explanation, writing to `crash.log`, and waiting for a keypress.
  - Any unexpected exception prints the full traceback, appends it to `crash.log`, and requires pressing Enter before exiting.
- **Misaligned tables**: when mixing Chinese, English, and emoji, columns are now aligned by display width (East Asian full-width characters and emoji count as 2 columns).
- **`NO_COLOR=0` / `FORCE_COLOR=0`** were treated as "enabled"; now only non-zero values are recognized.
- **Temp files left behind on save failure**: atomic writes of `favorites.json` and `config.json` now clean up
  `.tmp` on failure, leaving no junk files behind.
- **Ctrl+C in command-line mode dumping a traceback**: replaced with a readable message and exit code 130.
- **An invalid menu number wasting a single Enter press**: now the menu is simply redrawn, and pressing Enter directly is also treated as a refresh.
- **`Run.bat`'s `where python` fallback not taking effect**: when `%errorlevel%==0` was written inside an `if errorlevel 1 (...)` block,
  the variable was expanded to a fixed value during parsing, so the runtime check actually used the old code. Changed to a label jump +
  a runtime `if errorlevel 1 goto`, so it correctly falls back to `python` when the Python Launcher is absent.
- **Chinese text in `Run.bat` splitting commands**: after `chcp 65001`, cmd.exe rereads the batch file by byte offset,
  so lines containing Chinese break in the middle and the latter half is executed as a command (observed output included a cut-off Chinese fragment reported as `not recognized as an
  internal or external command`, along with fragments like `rlevel` / `ython` / `fined`); another line with a Chinese
  `echo` also left ERRORLEVEL at 1, causing the "dependency installation failed" branch to trigger out of nowhere. Now the entire file is ASCII-only,
  all Chinese prompts are printed by Python, and `.editorconfig` locks in CRLF.

### Security

- Tokens always come from external sources (`--token` > environment variable `GITHUB_TOKEN` > `.github_token`),
  and all three personal data files are written into `.gitignore`.
- Neither menu `0` nor the first-run guidance prints the user's pasted Token again, nor writes it to `crash.log`;
  it opens the official GitHub page, whose link contains only the permission scopes and this project's name, with no account or machine information.
- Publishing documentation no longer contains the local username or absolute home directory paths: paths in `PUBLISHING.md` are uniformly written as
  `your path/gh-release-helper`, the `icacls` example uses `$env:USERNAME`,
  and test and tool cache directories are added to `.gitignore`.
- Asset filenames are sanitized: only the last segment is taken and illegal characters are removed, so a malicious name like
  `../../etc/passwd` becomes just `passwd` in the directory and cannot traverse paths.
- Downloads are written to `.part` first and renamed only after the byte count is verified; interruption, timeout, or Ctrl+C all delete the partial file.
- Removed wording aimed at specific download tools, replacing it with the generic "just print the download link and you can paste it into any download tool".

### Known Limitations

- `releases/latest` does not include drafts and pre-releases: if the author only publishes pre-releases it returns 404, so use
  `python cli.py owner/repo --no-latest`.
- Some projects (such as VS Code) only publish tags and host installers on their own websites, so the asset list will be empty.
- If this machine has an HTTPS man-in-the-middle proxy (SteamTools, Charles, a corporate gateway), SSL verification will fail;
  you need to supply its root certificate to requests via `REQUESTS_CA_BUNDLE`, see the README FAQ for details.

[Unreleased]: https://github.com/netuser2011/gh-release-helper/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/netuser2011/gh-release-helper/compare/v1.3.1...v2.0.0
[1.3.1]: https://github.com/netuser2011/gh-release-helper/compare/v1.3.0...v1.3.1
[1.3.0]: https://github.com/netuser2011/gh-release-helper/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/netuser2011/gh-release-helper/compare/v1.1.1...v1.2.0
[1.1.1]: https://github.com/netuser2011/gh-release-helper/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/netuser2011/gh-release-helper/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/netuser2011/gh-release-helper/releases/tag/v1.0.0
