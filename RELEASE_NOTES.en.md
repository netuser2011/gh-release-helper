# GH Downloader v2.1.0

> **Self-update comes to the GUI, and every TUI feature returns to the GUI.** This release brings the desktop interface to full parity with the terminal edition and adds real SHA-256 verification.

v2.0.0 split the distribution into GUI / TUI editions, but the GUI lacked self-update, favorites batch update, and the three download methods. v2.1.0 brings all of them into the GUI, adds download integrity checks, and fixes several issues found in real use.

---

## Highlights

- **GUI self-update (highlight)**: A "Program Version / Update" section at the top of Settings shows the current version and a "Check for Updates" button. One click checks the latest Release in the background; when a newer version exists, a dialog shows "New version found" with release notes and offers "Download Now / Download Later", then asks whether to install. The GUI edition only ever updates to the GUI build, never the TUI build.
- **Favorites "One-Click Update" (highlight)**: A button at the bottom-right of the Favorites tab checks the latest Release of every favorite repository in turn, shows live progress, then lists "last tag → latest tag" and writes back the cache. Reuses the terminal edition's full rate-limit protection.
- **All TUI features back in GUI**: three download methods (local / browser / copy link), post-download handling (launch installer / extract zip / delete archive), release notes viewer, open Release page, and type filtering.
- **SHA-256 auto-verification**: automatically finds the hash in the Release body or checksum assets and verifies the download; when none is found, paste an official hash or skip; on mismatch it refuses to auto-launch/extract. Can be turned off in Settings.
- **Path variables**: the download directory accepts `%APPDATA%` / `~` alongside a "Browse..." button.

---

## Download

Pick an edition (identical features, different default entry):

| Edition | Installer | Portable | Best for |
| --- | --- | --- | --- |
| **GUI** (graphical) | `GHDownloader-GUI-V2.1.0-Setup.exe` | `GHDownloader-GUI-Windows-V2.1.0.zip` | Mouse-driven, graphical operation |
| **TUI** (numbered menu) | `GHDownloader-TUI-V2.1.0-Setup.exe` | `GHDownloader-TUI-Windows-V2.1.0.zip` | Keyboard-driven, terminal workflow |

- **Installer (recommended)**: double-click, auto-creates desktop/Start-menu shortcuts and an uninstall entry.
- **Portable**: extract and run; delete the folder to uninstall, no residue.

None of the four require Python. The website <https://netuser2011.github.io/gh-release-helper/> serves same-origin direct downloads — one click starts the download.

### Download from the command line (wget / curl)

```bash
# GUI installer
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-GUI-V2.1.0-Setup.exe"

# TUI installer
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.1.0/GHDownloader-TUI-V2.1.0-Setup.exe"
```

> For the portable builds, replace `-Setup.exe` in the names above with `-Windows-V2.1.0.zip`.

---

## Install the `ghd` command (pipx)

Want the `apt install` experience — one command to install, then a plain `ghd <args>`? Use **pipx**: it gives CLI tools an isolated environment, registers `ghd` on PATH automatically, and doesn't touch your system Python.

```powershell
python -m pip install --user pipx
python -m pipx ensurepath          # reopen the terminal to apply
pipx install gh-release-helper    # once published to PyPI
```

Then, in a new terminal, from any directory:

```bash
ghd                      # numbered terminal menu (type 1/2/3)
ghd --f keyword          # find repositories, sorted by stars
ghd --d user/repo        # download the latest release assets of a repo
ghd --help               # show all options
```

For the graphical UI / full-screen TUI, inject the extra dependency: `pipx inject gh-release-helper PySide6` (GUI) or `pipx inject gh-release-helper textual` (full-screen TUI).

> **Note**: until the package is on PyPI, `pipx install gh-release-helper` won't find it; install from a local directory instead: `pipx install C:\path\to\gh-release-helper`. The winget package (PR #512361) failed validation and is not available yet; the installers and portable builds above are unaffected.

---

## Full changelog

### Added

- **GUI self-update**: "Program Version / Update" section in Settings, current version display, "Check for Updates" button, "New version found" dialog (Download Now / Download Later), post-download install guidance. Strictly picks the installer matching the current interface variant — GUI never upgrades to TUI.
- **Favorites "One-Click Update"**: checks the latest Release of every favorite repository in turn, shows live progress and a result summary, writes back `last_tag` and the asset cache, reusing `flow_common` rate-limit protection.
- **GUI three download methods**: download locally / open in browser / copy link only.
- **GUI post-download handling**: ask whether to launch installers, automatically extract zip archives and ask whether to delete them.
- **GUI release notes viewer / open Release page**: background fetch of Release body in a dialog, or open the Release page in the browser.
- **GUI type filtering**: platform and extension filter bar listing each type with its file count, ordered by `TYPE_ORDER`.
- **SHA-256 auto-verification** (`checksum.py`): searches the Release body and `SHA256SUMS` / `checksums.txt` / `*.sha256` assets; manual hash input or skip when absent; mismatch prompts deletion and blocks auto-launch/extract; Settings toggle disables it entirely.
- **Path variable expansion** (`downloader.expand_path`): supports `%VAR%` and `~` for both terminal and GUI.

### Changed

- `version.txt` bumped to `V2.1.0`; `setup-gui.iss`, `setup-tui.iss`, and `pyproject.toml` updated in sync.
- Status bar version display no longer doubles the `v` prefix.
- `AssetTable.selected()` skips rows hidden by filters.

### Fixed

- `set_default_download_dir()` expands `%APPDATA%` and other variables instead of treating them as a relative path.
- Added `checksum` to `py-modules` in `pyproject.toml`.

### Tests & docs

- 310 offline unit tests pass (including checksum, GUI update, and filtering tests).
- Bilingual docs and website updated for 2.1.0.

---

## Installation

**Installer (recommended):**

1. Double-click the matching `GHDownloader-*-V2.1.0-Setup.exe`
2. Choose an install path in the wizard (defaults to the current user's program directory)
3. Shortcuts appear on the desktop and Start menu
4. Uninstall: Settings → Apps → Installed apps → search "GH Downloader" → Uninstall

**Portable:**

1. Extract the ZIP anywhere
2. Double-click `GH Downloader GUI.exe` or `GH Downloader TUI.exe`
3. Delete the folder to uninstall, no residue

> Note: the exe and `_internal/` must stay in the same directory; don't move the exe alone.
> `_internal\version.txt` is the single source of truth for the version — delete it and the program thinks it's `V0.0.0` and always prompts for updates.

---

## Running from source

Requires Python 3.10+ and `requests` / `httpx` / `truststore` (GUI also needs `PySide6`, full-screen TUI also needs `textual`):

```bash
git clone https://github.com/netuser2011/gh-release-helper
cd gh-release-helper
pip install -r requirements.txt
ghd                      # numbered terminal menu (add the project dir to PATH first), or just python main.py
```

Full changelog: [CHANGELOG.md](https://github.com/netuser2011/gh-release-helper/blob/main/CHANGELOG.md). Issues welcome.
