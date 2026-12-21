# GH Downloader v2.0.0

> One tool, two forms: the **GUI edition** opens a graphical interface, the **TUI edition** opens the numbered terminal menu. `ghd` gets you straight to a download in one command.

This release is about **a command-line entry point and UI layering**: a new `ghd` command centralizes argument dispatch and puts each interface in its own module; the terminal is back to the v1.2.0 style of typing 1/2/3, with no features lost; the GUI repo-address box is now multiline, so you can paste several repos at once. The distribution is split into **GUI / TUI editions**, pick the one you need.

---

## Highlights

- **`ghd` command**: like `nmap`, install once and run `ghd <args>` from any directory — no more `python main.py`.
- **Numbered terminal menu returns**: source runs now default to the v1.2.0-style menu, but all features remain — resumable downloads, concurrent segments, multi-line speed tests, type filtering, batch update checks, self-update, and more.
- **UI layering**: `ghd.py` dispatches centrally; `main.py` / `tui.py` / `gui.py` / `cli.py` each own one surface, imported lazily.
- **Two distributions**: GUI and TUI editions install independently and don't interfere.

---

## Download

Pick an edition (identical features, different default entry):

| Edition | Installer | Portable | Best for |
| --- | --- | --- | --- |
| **GUI** (graphical) | `GHDownloader-GUI-V2.0.0-Setup.exe` | `GHDownloader-GUI-Windows-V2.0.0.zip` | Mouse-driven, graphical operation |
| **TUI** (numbered menu) | `GHDownloader-TUI-V2.0.0-Setup.exe` | `GHDownloader-TUI-Windows-V2.0.0.zip` | Keyboard-driven, terminal workflow |

- **Installer (recommended)**: double-click, auto-creates desktop/Start-menu shortcuts and an uninstall entry.
- **Portable**: extract and run; delete the folder to uninstall, no residue.

None of the four require Python.

### Download from the command line (wget / curl)

```bash
# GUI installer
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.0.0/GHDownloader-GUI-V2.0.0-Setup.exe"

# TUI installer
wget "https://github.com/netuser2011/gh-release-helper/releases/download/v2.0.0/GHDownloader-TUI-V2.0.0-Setup.exe"
```

> For the portable builds, replace `-Setup.exe` in the names above with `-Windows-V2.0.0.zip`.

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

> **Note**: until the package is on PyPI, `pipx install gh-release-helper` won't find it; install from a local directory instead: `pipx install C:\path\to\gh-release-helper`. The winget package (PR #512361) was submitted but failed validation and is not available yet; the installers and portable builds above are unaffected.

---

## Full changelog

### Added

- **`ghd` command-line entry**: argument dispatch centralized in `ghd.py`'s `main()`, each interface in its own module.
- **`--f` / `--d` find and download**: `ghd --f keyword` searches by name sorted by stars; `ghd --d user/repo` goes straight to that repo's latest release assets, implemented in `cli.py`'s `find()` / `download()`.
- **Multiline repo-address box in GUI**: about four lines tall; paste multiple repos to scan them in batch.
- **GUI / TUI dual distributions**: two independent installers and portable packages, pick as needed.

### Changed

- **Terminal defaults back to the v1.2.0 numbered input**: source runs default to the text menu; the full-screen TUI is now entered explicitly with `--tui`.
- **UI layering, each in its place**: `main.py` (text menu), `tui.py` (full-screen TUI), `gui.py` (graphical UI), `cli.py` (find/download).
- **Terminal no longer hard-depends on textual**: required dependencies reduced to `requests` / `httpx` / `truststore`.

### Docs

- All Markdown docs and the site rewritten for current code: `ghd` usage and pipx install, UI layering, GUI/TUI dual distributions.

---

## Installation

**Installer (recommended):**

1. Double-click the matching `GHDownloader-*-V2.0.0-Setup.exe`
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
