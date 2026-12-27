# GH Downloader v2.2.0

> **Dismiss the post-download dialog and still find the file later — a new "History" tab; double-clicking the GUI no longer opens a black console.**

v2.1.0 brought the GUI to parity with the terminal edition, but a real pain point remained: after a download completes, a dialog asks "Run / Extract / Preview" — if you're busy and dismiss it, the file becomes impossible to find later. v2.2.0 solves this with a new "History" tab, and also fixes the old annoyance where double-clicking the GUI opened a black console window.

---

## Highlights

- **History tab (highlight)**: a new "History" tab on the top bar, between Favorites and Settings. Every successful download is recorded immediately, so closing the dialog never loses the file. Each row shows name, author/repo, stars, download time, with four action buttons:
  - **Run** (exe/msi) or **Extract** (zip)
  - **Open in browser** — jumps back to the asset's Release page
  - **Show in Explorer** — locates the file in the file manager
  - **Delete** — prompts "delete the original file too / remove from history only"
- **GUI double-click, no black console**: `GHDownloader.spec` now builds the GUI variant as a Windows GUI subsystem binary (`console=False`), so double-clicking opens the window directly without a console, and closing the GUI no longer drags down a console. The TUI edition keeps its console.
- **GUI errors are visible now**: without a console, fatal errors are shown in a Windows message box and written to `crash.log`, so nothing is silently swallowed.
- **README language switch**: the GitHub home page now carries a "简体中文 · English" link row at the top, so the English documentation you already wrote is actually reachable.

---

## Download

Pick an edition (identical features, different default entry):

| Edition | Installer | Portable | Best for |
| --- | --- | --- | --- |
| **GUI** (graphical) | `GHDownloader-GUI-V2.2.0-Setup.exe` | `GHDownloader-GUI-Windows-V2.2.0.zip` | Mouse-driven, graphical operation |
| **TUI** (numbered menu) | `GHDownloader-TUI-V2.2.0-Setup.exe` | `GHDownloader-TUI-Windows-V2.2.0.zip` | Keyboard-driven, terminal workflow |

- **Installer (recommended)**: double-click, auto-creates desktop/Start-menu shortcuts and an uninstall entry.
- **Portable**: extract and run; delete the folder to uninstall, no residue.

---

## How history is stored

- Location: `history.json` next to the program (already git-ignored).
- Timing: written right after checksum passes and the file lands — before the dialog, so dismissing it never loses the record.
- Dedup: re-downloading the same path overwrites the old entry; at most 200 entries, oldest dropped automatically.
- Recovery: a corrupted `history.json` is renamed to `.bak` and rebuilt empty, never crashing the program.

---

## Full changelog

See [CHANGELOG.md](CHANGELOG.md) (中文) and [CHANGELOG.en.md](CHANGELOG.en.md) (English).
