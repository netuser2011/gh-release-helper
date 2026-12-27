# GitHub Release Interactive Download Assistant

> **[English](README.en.md) · [简体中文](README.md)**
>
> A GitHub Release download tool: usable even when you don't know the author — just enter a repository name to search for candidate repos, then filter assets grouped by extension after selecting one, and download with one click. The terminal keeps the v1.2.0 numbered input menu (enter 1/2/3, no mouse clicking needed), and there's also a separate desktop GUI (PySide6); concurrent segmented downloads with resume support, multi-route speed testing to pick the best, automatic running of installers or extraction after download, full-screen viewing of release notes, one-click self-upgrade, and automatic trust of system certificates so it works even with proxy tools running.

Everything goes through the official GitHub REST API; no HTML page scraping.

[🌐 Open official website](https://netuser2011.github.io/gh-release-helper/)

[![CI](https://github.com/netuser2011/gh-release-helper/actions/workflows/ci.yml/badge.svg)](https://github.com/netuser2011/gh-release-helper/actions/workflows/ci.yml)

Related docs: [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Publishing steps](PUBLISHING.md)

```
GitHub Release Interactive Download Assistant  ·  Search · Favorites · One-click download
3 favorites     Token configured · local .github_token     Certs: system trust     Download dir: C:\Users\me\Downloads

  1.  Search repos      —  find a project by name, pick one to view Release assets and download
  2.  View favorites    —  show download links of saved repos
  3.  Add favorite      —  save a frequently used repo
  4.  Check updates     —  check this program + batch-check favorite repos
  5.  Configure Token   —  lift rate limits (stored locally in .github_token)
  0.  Exit              —  save favorites and quit
```

## Features

- **Find repos without knowing the author**: just enter a repository name keyword; candidates are listed sorted by stars (author/name, stars, language). After selecting one and entering its repo page, click "View Release Notes" to see the latest Release's Markdown body full-screen, scroll with arrow keys, press ESC to go back — no browser redirect.
- **Persistent favorites**: keyed by `owner/repo` and written to `favorites.json`, along with stars, description, and the last seen asset list; they survive restarts. You can delete them, and after a second confirmation the list and count update in sync.
- **Batch update check**: choose "Check for Updates" in the menu; it first checks whether this program has a new version, then iterates through the latest Releases of all favorite repos, compares the last seen tag with the newest version, and shows an update summary. Built-in rate-limit protection (max 40 without a Token, asks first if more than 30, auto-stops on 403/429); the terminal and GUI follow the same rules.
- **Program self-update**: when a new version is found you can download the installer directly — `Setup.exe` is preferred, falling back to the portable zip if absent. In the terminal, after confirmation it runs a `/VERYSILENT` silent install and writes back `version.txt`; in the GUI it goes through "post-download handling", asking you before launching the install wizard. Every step requires your confirmation; the program never replaces itself behind your back.
- **Three download methods, each doing one thing**: download to local disk in the terminal, launch the system default browser, or just print the download link. Enter a number in the terminal to choose, or click a button in the GUI.
- **Automatic post-download handling**: after exe/msi and other installers finish downloading, it asks whether to run them directly; zip files are automatically extracted to a folder of the same name and it asks whether to delete the archive.
- **Concurrent segmentation**: files ≥ 512 KB with server `Range` support are automatically split into segments and downloaded concurrently with asyncio (8 by default, `GHR_THREADS` adjusts 1-16), then verified by total byte count; if concurrency is limited by a mirror/proxy it automatically falls back to a single stream.
- **Resume support**: a network interruption or Ctrl+C keeps the `.part` file and progress record, so the next run only fills in unfinished segments; if the file changed (ETag / length mismatch) it restarts from scratch automatically, so you never get mixed content.
- **Multi-route speed testing**: a built-in HTTPS whitelist of 1 direct connection + 6 public mirrors; it concurrently probes each route's throughput (excluding time-to-first-byte to avoid misjudgment), picks the fastest, and shows route scores on the download page; when none work, it lists the reason for each. Mirrors don't accept temporary input, preventing files from being replaced by third parties.
- **Filter by type**: Release assets are first grouped by extension such as ZIP / EXE / MSI / TAR / APK; the directory lists only types and file counts, and after you pick a type it lists the specific files under it.
- **Two UIs sharing one business layer**: the desktop GUI (PySide6, four tabs, three-section layout) and the terminal numbered menu (v1.2.0 input style) each have their own entry point but share the same download/favorites/search logic. Double-clicking the exe enters the GUI, running from source in a terminal enters the numbered menu; `--gui` opens the graphical interface, `--tui` / `--text` opens the terminal menu.
- **Terminal menu**: numbered input with Enter to confirm, no mouse needed; release notes are viewed in a full-screen pager (↑/↓ to scroll, Q to go back), automatically degrading to plain text under pipes/CI. The old full-screen TUI (`tui.py`) is still in the repo but is no longer the default entry point.
- **A way forward even with no assets**: when a Release has no uploaded assets, it lists the Release page, the GitHub homepage, and the author's website for you to visit; after selecting a repo from search you can also visit the web page first before deciding whether to download.
- **No hassle with proxy tools**: on startup it uses `truststore` to directly trust the OS certificate store (including root certificates installed by proxy tools like Watt Toolkit / SteamTools), with no manual PEM export or quitting your proxy. If `REQUESTS_CA_BUNDLE` is already set it won't override it, and injection failures degrade silently. Proxy tools like to put IPv6 literals such as `[::1]` into `NO_PROXY`, which makes httpx throw `InvalidURL` and fail all downloads — the program temporarily strips such entries when constructing the download client and restores the environment variable immediately afterward, so you don't need to change system settings.
- **Selectable download directory**: before each download you can choose the default directory, change it for this time only, change it and remember it permanently, or restore the system default download directory with one click.
- **Copy link only**: you can also just print the download link and paste it into a browser or any downloader you prefer.
- **One-click rate-limit removal**: pressing `5` in the menu jumps to GitHub's Token creation page (the link already includes the `public_repo` scope parameter),
  pasting the result back only writes the local `.github_token`; the Token never enters the source code or logs, and isn't printed again after saving.
- **Terminal-friendly**: numbered menu + full-screen pager for release notes, tables and progress bars rendered in-house (mixed Chinese, English, and emoji stay aligned), automatically degrading to plain text with `NO_COLOR` or piped output.
- **Clear errors**: network down, timeout, SSL intercepted by a proxy, repo not found, no releases, and API rate limits each give a readable message instead of a raw traceback.
- **Errors don't vanish**: early failures (Python version / missing dependencies) write `crash.log` and wait for a keypress; errors in the menu stay at the top of the redrawn menu; unexpected crashes print the full traceback and save it to disk.
- **No learning curve**: all repo names, author names, file types, and save locations are chosen by number or typed in the terminal — no command-line arguments to memorize.
- **GUI self-update (v2.1.0)**: Settings shows the current version and a "Check for Updates" button; a new version triggers a dialog with "Download Now / Download Later". The GUI edition only ever updates to the GUI build, never the TUI build.
- **Favorites one-click update (v2.1.0)**: a button at the bottom-right of the Favorites tab checks the latest Release of every favorite repository in turn, with live progress, a result summary, and write-back of tags and asset cache, reusing the terminal's rate-limit protection.
- **Full TUI parity in GUI (v2.1.0)**: three download methods (local / browser / copy link), post-download handling (launch installer / extract zip / delete archive), release notes viewer, open Release page, and type filtering.
- **SHA-256 auto-verification (v2.1.0)**: automatically finds the hash in the Release body or checksum assets; manual input or skip when absent; refuses to auto-launch/extract on mismatch; can be disabled in Settings.
- **Path variables (v2.1.0)**: the download directory accepts `%APPDATA%` / `%USERPROFILE%` / `~` alongside a "Browse..." button.

## Requirements

- **Installer / portable build**: no Python installation needed, just run it
- **Running from source**: Python 3.10 or later; `requests` / `httpx` / `truststore` are required for the terminal, and the GUI additionally needs `PySide6` (`textual` is only for the optional full-screen TUI and can be skipped)

## Installation

### Method 1: Installer / portable build (recommended, Windows)

No Python installation needed — just download and double-click to run the install wizard. Since v2.0.0 it's split into **GUI / TUI editions** by interface; the features are identical, only the default entry point differs:

| Edition | Installer | Portable | Who it's for |
| --- | --- | --- | --- |
| **GUI edition** | [GHDownloader-GUI-V2.1.0-Setup.exe](https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-GUI-V2.1.0-Setup.exe) | [GHDownloader-GUI-Windows-V2.1.0.zip](https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-GUI-Windows-V2.1.0.zip) | Double-click to enter the graphical interface, click with the mouse |
| **TUI edition** | [GHDownloader-TUI-V2.1.0-Setup.exe](https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-TUI-V2.1.0-Setup.exe) | [GHDownloader-TUI-Windows-V2.1.0.zip](https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-TUI-Windows-V2.1.0.zip) | Double-click to enter the terminal numbered menu, type 1/2/3 with the keyboard |

The installer automatically creates desktop/Start Menu shortcuts and can be uninstalled from "Installed apps"; the portable build works right after extraction, and deleting its directory uninstalls it.

Command-line download:

```bash
# GUI edition installer
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-GUI-V2.1.0-Setup.exe"

# TUI edition installer
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-TUI-V2.1.0-Setup.exe"
```

> After extracting the portable build, `GH Downloader GUI.exe` / `GH Downloader TUI.exe` and the `_internal/` folder must stay in the same directory; don't move the exe by itself.

### Method 2: Running from source (developers / non-Windows)

```bash
git clone https://github.com/netuser2011/gh-release-helper
cd gh-release-helper
pip install -r requirements.txt
```

Requires Python 3.10+; the terminal menu depends on `requests` / `httpx` / `truststore`, and the GUI additionally needs `PySide6`; see `requirements.txt`.

## Usage

### Installer / portable build

Double-click `GH Downloader GUI.exe` (or its shortcut) to enter the **modern graphical interface** (PySide6) — no Python installation needed; if you installed the TUI edition it enters the terminal numbered menu. Four tabs at the top of the GUI window:

- **Exact download**: fill in `owner/repo` (one per line, multiple supported); after scanning it lists all Release assets of that repo, with a dropdown to switch between multiple repos.
- **Fuzzy search**: you can search knowing only the repo name; candidates (author + repo name) are listed sorted by stars, the heart on the right of each row toggles favorite, double-click to view the file list.
- **Favorites**: repos you've favorited; double-click to view cached assets.
- **Settings**: latest version only / include pre-releases, configure Token (password input isn't echoed), choose download directory, configure the speed-test route pool.

Every feature page uses a three-section layout: "input on top → list in the middle → progress bar + Start Download at the bottom". Clicking "Start Download" automatically runs speed testing in the background and picks the best route, with no popup. To use the terminal version you can run commands in PowerShell (see below).

### Running from source

If you don't want to touch the command line, just double-click `StartTUI.bat` (terminal numbered menu) or `StartGUI.bat` (graphical interface).
They first locate a local Python, automatically install dependencies from `requirements.txt` once if any are missing, and afterward any error stays in the window waiting for a keypress.

### Using the `ghd` command (recommended, just add arguments like nmap)

No need to type `python main.py` every time. Once installed, just run `ghd <arguments>` from any directory:

```bash
ghd                          # Default: terminal text menu (v1.2.0 numbered input)
ghd --tui                    # Full-screen terminal TUI (Textual)
ghd --gui                    # Graphical interface (PySide6)
ghd --f keyword              # Find repos, list candidates sorted by stars
ghd --d user/repo            # Download the latest Release assets of this repo
ghd --help                   # View all arguments
```

**Installing with pipx is recommended** (isolated environment, automatically registers the `ghd` command, doesn't pollute system Python):

```bash
python -m pip install --user pipx
python -m pipx ensurepath          # Takes effect after reopening the terminal
pipx install gh-release-helper    # After publishing to PyPI; currently can install from local: see below
```

Before it's on PyPI, you can install from a local directory (replace with your own path):

```bash
pipx install C:\path\to\gh-release-helper
```

To open the graphical interface / full-screen TUI from `ghd`, add dependencies as needed:

```bash
pipx inject gh-release-helper PySide6   # --gui
pipx inject gh-release-helper textual   # --tui
```

**Using the source directory directly**: the project includes a `ghd.cmd` launcher; add the project directory to PATH to run `ghd <arguments>` from any directory, or use `pip install -e .` to register a global `ghd` command via `pyproject.toml`.

All argument dispatch is centralized in `main()` of `ghd.py`, with each UI's code in its own place:
`main.py` (text menu), `tui.py` (full-screen TUI), `gui.py` (graphical interface), `cli.py` (search/download).

> Note: the winget package (`netuser2011.GHDownloader`) has a submitted PR that hasn't passed review, so it's unavailable for now; once approved you'll be able to install with the single command `winget install netuser2011.GHDownloader`.

### Entering the interactive interface (terminal menu / GUI, two options)

If you're not using `ghd`, calling the scripts directly works just as well:

```bash
python main.py            # Run from source: enter terminal numbered menu (v1.2.0 input style)
python main.py --gui      # Enter desktop GUI window (PySide6)
python main.py --tui      # Enter full-screen terminal TUI (Textual)
python main.py --text     # Enter terminal numbered menu
```

Double-clicking the packaged exe enters the GUI by default; running from source enters the terminal numbered menu. `ghd` and `python main.py` behave identically with `--gui` / `--tui` / `--text`; all UIs share one business layer and don't interfere with each other.

### Command-line mode: print download links directly

```bash
python cli.py files-community/Files
python cli.py cli/cli --ext exe msi zip      # Filter by extension
python cli.py microsoft/vscode --no-latest   # List the 5 most recent releases
```

### Skip the menu, one step to the finish

```bash
python main.py files-community/Files   # Known repo, go directly to the assets page
python main.py files                   # Only know the name, search first
```

## Download Guide

After selecting a file, the program asks "where to download"; four options cover every case:

| Option | Effect |
| --- | --- |
| 1 Current default directory | Use the existing default location directly; the path is shown in the option |
| 2 Change location (this time only) | Download elsewhere this time without changing the default |
| 3 Change location and remember | Download and write the new directory into `config.json`, making it the default from then on |
| 4 Restore system default download directory | Appears only if a default has been set; undo with one click |

- Path input supports `~` (home directory) and relative paths (resolved against the current working directory); nonexistent directories are created automatically; if creation fails it falls back to the default directory and explains why, without interrupting the download.
- Priority: environment variable `GHR_DOWNLOAD_DIR` > directory remembered in `config.json` > system "Downloads" directory (`~/Downloads`). For a one-time change use an environment variable: Windows `set GHR_DOWNLOAD_DIR=D:\Downloads`, PowerShell `$env:GHR_DOWNLOAD_DIR="D:\Downloads"`, Linux/macOS `export GHR_DOWNLOAD_DIR=~/Downloads`.
- Files with the same name aren't overwritten; `(1)`, `(2)` suffixes are added automatically.
- Downloads first write a `.part` temporary file and rename it only after verifying the byte count matches: both single-stream and segmented downloads support resume, so Ctrl+C or a dropped connection **keeps** progress and the next run continues; only permanent failures such as an expired link, an HTML page returned, or a byte-count mismatch clear the temp file, leaving no unopenable remnants.
- Routes can be set to "auto speed test" or a specific whitelisted route; local downloads test speed first, while choosing browser or print-link only skips the test.
- Asset filenames are sanitized, stripping path separators and illegal characters to prevent path traversal from malicious filenames.
- If you don't want a local download, you can also just launch the browser or print the link to paste elsewhere.

## Environment Variables and Local Files

The program reads nothing outside config files; all switches that change behavior are here:

| Environment variable | Effect |
| --- | --- |
| `GITHUB_TOKEN` | One Token source, lower priority than `--token` and higher than `.github_token` |
| `GHR_DOWNLOAD_DIR` | Overrides the default download directory, higher priority than `config.json` |
| `GHR_THREADS` | Concurrency for segmented downloads, 8 by default, clamped to 1-16, non-numeric values fall back to the default |
| `GHR_NO_TUI` | Legacy compatibility variable: when set, the terminal still uses the numbered menu (also automatic under pipes / CI); an explicit `--gui` is unaffected |
| `NO_COLOR` / `FORCE_COLOR` | Disable / force color; only non-zero values count; `NO_COLOR=0` doesn't enable it |
| `REQUESTS_CA_BUNDLE` | When you manually specify a certificate the program won't override it; truststore injection yields to it |

| Local file | Contents | Committed? |
| --- | --- | --- |
| `version.txt` | Single source of truth for the current version (`V2.1.0`); the version isn't hardcoded in source | Yes |
| `favorites.json` | Favorite repos, stars, descriptions, last seen tag and asset list | No |
| `config.json` | Remembered download directory | No |
| `.github_token` | Local Token | No |
| `crash.log` | Errors and tracebacks (no Token) | No |
| `<target file>.part` / `.part.meta` | Temporary data for resume; cleaned up automatically after a successful download | No |

If `favorites.json` is corrupted, the program backs it up as `favorites.json.bak` and rebuilds it, so your favorites aren't simply lost.

## System Certificates and Proxy Tools (Handled Automatically)

If proxy tools like Watt Toolkit / SteamTools are running on your machine, they perform HTTPS man-in-the-middle and install self-signed root certificates into the Windows system certificate store. HTTP libraries that only trust certifi by default will then report `SSL certificate verification failed`. The program handles this automatically at every startup:

- Via `truststore.inject_into_ssl()`, make `requests` / `httpx` directly trust the **operating system certificate store** (Windows / macOS / Linux); sites trusted by the browser are trusted by this tool too;
- No more exporting or merging PEM files, and no more writing `~/.gh-release-helper/ca-bundle.pem`;
- The main menu status line shows "Certificate: system certificates trusted (truststore)", so you can see at a glance whether it's active;
- If you've manually set `REQUESTS_CA_BUNDLE`, your config isn't overridden; injection failures are skipped silently without affecting use.

You don't need to export certificates or quit your proxy manually. Note: it trusts certificates **already trusted by this computer's system**, with the same security as a browser; system certificate updates take effect automatically, with no bundle refresh needed.

## Configuring a GitHub Token (Optional, for Removing Rate Limits)

| Status | Unauthenticated core API | Search API |
| --- | --- | --- |
| No Token | 60 requests/hour | 10 requests/minute |
| With Token | 5000 requests/hour | 30 requests/minute |

Four methods; pick any one (**don't write the Token into source code**):

1. **Press `5` in the menu** (recommended): the program prints the Token creation page address and asks whether to open it in your browser —
   the link already includes `scopes=public_repo`, so just click Create on the page. Paste the result back into the terminal;
   it's written only to the local `.github_token` (permissions tightened to current-user read/write on POSIX, determined by ACLs on Windows;
   the file is in `.gitignore`), and the Token isn't printed on screen again. On first launch without a Token
   it proactively asks the same thing.
2. **You just want the address, not the menu**: `python cli.py --token-url` prints the creation page link and exits,
   reading or writing no Token, ideal for helping someone troubleshoot remotely.
3. **Environment variable**: `set GITHUB_TOKEN=ghp_xxx` (in PowerShell use `$env:GITHUB_TOKEN="ghp_xxx"`).
4. **Command-line argument**: `python main.py --token ghp_xxx`.

Priority: `--token` > environment variable > `.github_token` file.

Directly clickable addresses (the first one is what `5` in the menu opens):

- Classic Token: <https://github.com/settings/tokens/new?scopes=public_repo&description=gh-release-helper>
- Fine-grained Token: <https://github.com/settings/personal-access-tokens/new> (Read-only for Public Repositories is enough)
- View / revoke issued Tokens: <https://github.com/settings/tokens>

Public repos only need the single `public_repo` scope; no extra permissions are required. Once configured it takes effect immediately in the current run, no restart needed.

> ⚠️ A Token is equivalent to your GitHub password. If it's accidentally committed to a repo or seen by someone else, immediately revoke it on the page above and regenerate it.

## Privacy

- The program only makes requests to `api.github.com` and `github.com`; it never uploads any of your local data and has no analytics or tracking.
- It won't go online or upgrade itself on its own: only when you choose "Check for Updates" in the menu does it check once for this program's latest Release.
  After that, every step needs your confirmation — once to download, once more to run the installer; skipping just leaves the file sitting in your download directory.
  If you've never clicked "Check for Updates", the program takes no self-update action at all.
- Favorites (`favorites.json`), download directory preference (`config.json`), and Token (`.github_token`) all live only on your own machine and are in `.gitignore`, so a normal commit won't include them.
- It only uses public read APIs and performs no write operations on your repos.
- When configuring a Token the program only opens the official page `https://github.com/settings/tokens/new?...`,
  which contains no account information of yours; the Token you paste back is written only to `.github_token`, isn't echoed on screen,
  and never enters `crash.log`.
- If you don't want to leave a Token on this machine, just delete `.github_token` (pressing `5` in the menu will ask again),
  or revoke it directly at <https://github.com/settings/tokens>.

## Project Structure

```
gh-release-helper/
├── ghd.py            # ghd command entry: main() centralizes argument dispatch (default menu/--tui/--gui/--f/--d)
├── ghd.cmd           # Windows launcher: add the project directory to PATH to run ghd <arguments> from any directory
├── main.py           # Interactive entry: exe defaults to gui.py, source enters numbered text menu; --gui enters GUI, --tui/--text enters terminal menu
├── gui.py            # PySide6 desktop GUI: exact download/fuzzy search/favorites/settings four tabs, three-section layout, automatic speed-test download
├── tui.py            # Full-screen terminal TUI (Textual), entered via ghd --tui (not the default)
├── flow_common.py    # Shared by both entries: three-level Token sources, rate-limit loop for batch update checks (40/30 caps, quota precheck, 403/429 stops batch)
├── self_update.py    # Program self-update: check latest Release, pick installer, download only after confirmation
├── post_download.py  # Post-download handling: launch installer, extract zip, delete archive
├── cli.py            # Command-line mode: only prints download links
├── pager.py          # Full-screen pager for viewing Release notes in the terminal (↑/↓ scroll, Q to go back)
├── github_api.py     # GitHub REST API wrapper, Token parsing, unified exceptions
├── downloader.py     # httpx + asyncio concurrent segmentation + resume, route speed testing, directory selection, filename sanitization, NO_PROXY compatibility
├── favorites.py      # favorites.json read/write and deduplication
├── syscert.py        # truststore for trusting system certificates, fixing SSL errors caused by proxy tools
├── ui.py             # rich tables/banners/progress bars, ANSI colors, UTF-8 output, crash logs
├── version.py        # Version number reading and comparison
├── bootstrap.py      # Startup prechecks: Python ≥ 3.10, terminal dependencies (requests/httpx/truststore), system certificates
├── StartTUI.bat      # Double-click to launch terminal numbered menu: detect Python, auto-install missing dependencies, pause on error
├── StartGUI.bat      # Double-click to launch graphical interface (PySide6)
├── GHDownloader.spec # PyInstaller packaging config: GHD_VARIANT=gui/tui switch, produces dist/GH Downloader GUI|TUI/
├── setup.iss         # Inno Setup script, produces Windows installer
├── icon.ico          # Application icon (shared by packaging and install wizard)
├── requirements.txt
├── version.txt       # Single source of truth for the version number (V2.1.0)
├── .gitignore        # Ignore favorites.json / config.json / crash.log / .github_token
├── .editorconfig     # Enforce UTF-8 and indentation, avoid corrupting Chinese comments
├── LICENSE           # MIT
├── README.md
├── CHANGELOG.md      # Changelog (Keep a Changelog format)
├── CONTRIBUTING.md   # Code conventions, how to run tests, PR self-check checklist
├── SECURITY.md       # Token and download security notes, private vulnerability reporting
├── PUBLISHING.md     # Full steps to turn this folder into a public repository
├── RELEASE_NOTES.md  # Source text for each version's Release body
├── docs/index.html   # Official website (GitHub Pages publishes this directory directly)
├── tests/            # Offline unit tests: no network, no personal files touched
│   ├── test_ui.py
│   ├── test_core.py
│   ├── test_tui.py
│   ├── test_error_visible.py
│   ├── test_mirrors_threads.py
│   ├── test_syscert.py
│   ├── test_pager.py
│   ├── test_check_updates.py
│   ├── test_self_update.py
│   ├── test_version.py
│   ├── test_release_notes.py
│   └── __init__.py
└── .github/
    ├── workflows/ci.yml              # 3.10/3.11/3.12/3.13 run tests + Windows smoke test
    ├── PULL_REQUEST_TEMPLATE.md
    └── ISSUE_TEMPLATE/               # Two templates: bug report / feature request
```

After running, these local files are generated automatically; none need to be committed: `favorites.json`, `config.json`, `.github_token`, `crash.log`.

## Development and Testing

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests        # 310 test cases, fully offline (GUI tests use offscreen)
```

Tests never hit the GitHub API (the network uses fake responses) and never read or write your `favorites.json` (disk writes point to a temporary directory).
Before changing code, it's recommended to read the code conventions in `CONTRIBUTING.md`; to release, follow `PUBLISHING.md` step by step.

> 🏫 The author is a middle school student, attending classes by day and writing code by night.
> If updates are slow, it's definitely because I'm rushing homework 😂. Experts of all kinds are welcome to submit Issues or PRs to help improve this project!
> If you find it useful, give it a Star ⭐ — your Stars are what keep me coding!
## FAQ

**Q: I get `SSL certificate verification failed`?**
A proxy tool on your machine (Watt Toolkit / SteamTools, Charles, Fiddler, a corporate gateway, etc.) is performing HTTPS man-in-the-middle. On startup the program uses `truststore` to make the HTTP libraries **automatically trust the system certificate store**, so normally it works with the proxy running; the "Certificate" line in the main menu shows the status. If the error persists: make sure the proxy tool's root certificate is installed in the system (not just in the browser), or manually set `REQUESTS_CA_BUNDLE` to point to its `.pem` file. Turning off the proxy tool usually fixes it immediately.

**Q: `This release has no asset files`?**
Not a bug. Some projects (e.g. VS Code) only publish tags and host installers on their own website; others attach assets to a different release. In that case the program lists the Release page, GitHub homepage, and author website for you to visit. You can also try `python cli.py owner/repo --no-latest` to see past releases.

**Q: Why does `latest` give me a different version than expected?**
GitHub's `releases/latest` excludes drafts and prereleases. If the author only published prereleases, you'll get a 404; use `--no-latest` to see the full list.

**Q: The search results aren't relevant?**
Search uses the `in:name` qualifier, matching only repository names and sorting by stars from high to low, so popular projects always come first. For precision, just enter `owner/repo`.

**Q: The terminal shows strings like `\033[31m` instead of colors?**
The old consoles in Windows 7/8 don't support ANSI. Windows 10 1511+ enables virtual terminals automatically; if you're still on an older environment, the program detects it and outputs plain text. You can also explicitly set `NO_COLOR=1` to disable color.

**Q: Should `favorites.json` be committed?**
No. It's your personal data and is in `.gitignore`. To share your list, copy the contents manually or create a separate `favorites.example.json`.

**Q: Can it remember the download directory I chose?**
Yes. Choose 3 "Change location and remember" during download to write it into `config.json`; to undo, choose 4 "Restore system default download directory", or simply delete the `download_dir` entry in `config.json`.

**Q: What if the network drops midway through a download?**
The program supports resume: an interruption keeps the `.part` file and progress record, so the next run of the same download only fills in unfinished segments (segmented) or continues from the breakpoint (single stream). Only permanent failures such as an expired link, an HTML page returned, or a byte-count mismatch clear the temp file. Same-name files aren't overwritten either; a `(1)` suffix is added automatically.

**Q: Can I avoid installing third-party libraries?**
No. The terminal menu depends on three libraries: `requests` (GitHub API), `httpx` (downloads and speed tests), and `truststore` (system certificates); the GUI additionally needs `PySide6`; `textual` is only for the optional full-screen TUI. `pip install -r requirements.txt` installs everything in one go. If you only run the terminal version you can skip PySide6 and textual.

**Q: Will the program update itself secretly?**
No. Self-update is only attached to the "Check for Updates" step: if you don't click it, the program won't check for its own new version. Even if you do, it asks you in turn "download the installer?" and "run the installer now?"; choosing no at either step just leaves the file in the download directory. The text menu path performs a `/VERYSILENT` silent install after confirmation, while the full-screen interface pops up the normal install wizard — both state which version is being installed.

**Q: With Watt Toolkit running I get `InvalidURL: Invalid port`?**
This was a pitfall fixed in v2.0.0: proxy tools write IPv6 literals like `[::1]` and `::1` into `NO_PROXY`, and httpx 0.28 parses them as URLs and throws an exception, causing all speed tests and downloads to fail. Now the program temporarily ignores these unparseable entries when constructing the download client and restores the environment variable immediately afterward. Just upgrade to v2.0.0; you don't need to change your system proxy settings.

**Q: The program shows itself as `V0.0.0`, or always says an update is available?**
The version comes from `version.txt` in the program directory (the single source of truth; it isn't hardcoded in source). If that file is missing or contains no digits, it falls back to `V0.0.0` — any real Release is newer, so you're prompted to update every time. For the portable build, make sure `GH Downloader GUI.exe` / `GH Downloader TUI.exe` and `_internal/` stay in the same directory; `_internal\version.txt` should contain the current version.

**Q: How do I view the release notes?**
After entering a repo page, click "View Release Notes" to see that repo's latest Release notes full-screen: Markdown formatting, ↑/↓ to scroll, ESC to go back, no browser redirect. Choosing "Check for Updates" in the menu batch-checks version changes across all favorite repos.

**Q: Double-clicking `main.py` just flashes and closes, with no error shown?**
Don't double-click the `.py` first: file associations may be taken over by an IDE (on my machine it points to PyCharm), and the error message disappears when the window closes. Three correct ways to open it:

1. **Double-click `StartTUI.bat`** (recommended for beginners) — it switches the console to UTF-8, changes to the script's directory, finds a usable Python on its own, installs from `requirements.txt` once if `requests` is missing, then runs `main.py`; when it finishes, any error stays in the window waiting for a keypress. To open the graphical interface, double-click `StartGUI.bat`.
2. **Run it in a terminal**, where the output won't disappear:
   ```
   cd /d your\path\gh-release-helper
   python main.py
   ```
3. The full traceback from a crash is appended to **`crash.log`** in the same directory and can be read anytime. When filing an issue, please include this file's contents.

By the way, the program forces standard output to UTF-8 on startup. Chinese Windows consoles default to GBK (cp936), and older versions would throw `UnicodeEncodeError` and crash when printing emoji — now it neither crashes nor swallows characters.

**Q: Why are the messages in `StartTUI.bat` / `StartGUI.bat` in English?**
Because they're executed after `chcp 65001`, and cmd.exe re-reads batch files by byte offset: if a line contains any Chinese, the line can be cut in the middle and the latter half executed as a command (tested locally: a cut-off Chinese fragment produced "not recognized as an internal or external command"). So these launcher scripts deliberately use ASCII only, leaving all Chinese messages to Python. Read `CONTRIBUTING.md` before modifying them.

**Q: Will error messages flash by and disappear?**
No, all three layers are handled:

| Scenario | Current behavior |
| --- | --- |
| Fails to start at all (Python too old, `requests` missing) | `bootstrap.py` prints a Chinese explanation + writes `crash.log` + waits for Enter; `StartTUI.bat` / `StartGUI.bat` add another `pause` |
| An operation fails in the menu (repo not found, rate limit, SSL, download interrupted) | The error shows as a banner at the top of the menu, **still there after the menu redraws**, disappearing only when you take the next action; no extra Enter press needed |
| Unexpected crash | Full traceback printed + appended to `crash.log` + waits for Enter before exiting |

It only waits for a keypress when a real person is at the keyboard; under pipes, scripted input, or CI it returns immediately without hanging.

**Q: Does `crash.log` contain any sensitive content?**
Only error text, timestamps, and the Python version — no Token (Tokens never go through the print path). Just give it a quick glance before pasting it.

## Known Limitations

- **`latest` isn't the same as the last release**: GitHub's `releases/latest` excludes drafts and prereleases, so if the author only publishes prereleases you'll get a 404; use `python cli.py owner/repo --no-latest`.
- **Some projects don't put packages in Releases**: e.g. VS Code only tags and hosts installers on its own website, so the asset list is empty — the program gives jump links in that case rather than pretending the download succeeded.
- **Integrity is checked by byte count only**: segmented downloads verify the total byte count at the end and resumes check ETag / Last-Modified, but there's no SHA-256 verification or code-signature validation. For files where provenance matters, check the official checksum yourself.
- **Using a mirror means the file passes through a third-party server**: mirror route availability depends on public proxies and could theoretically be replaced. Direct connection is the default, the mirror whitelist is fixed at 6, and the terminal doesn't accept temporary mirror addresses.
- **Can't overwrite itself when running from the install directory**: while `GH Downloader GUI.exe` / `GH Downloader TUI.exe` is running, the new installer can't overwrite it. The program first writes the new version number back to `version.txt`, then asks you to close it and complete the installation manually.
- **Rate limits are real**: 60 requests/hour anonymously, and one batch check of favorites takes several requests. More than 40 favorites is refused outright, and above 30 it asks you first — this isn't a bug, it prevents your quota from being wiped out by a single operation.

## License

MIT; see `LICENSE`. You may freely use, modify, and redistribute it as long as you keep the copyright notice.
To switch to Apache-2.0 or GPL-3.0, edit `LICENSE` and this section, and replace the copyright holder as described in step 2 of `PUBLISHING.md`.
