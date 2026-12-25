# Publishing to GitHub: Full Walkthrough

Go through these steps in order to take "a folder on my machine" to "a public repo others can clone, install, and file issues on". Commands run in Git Bash or PowerShell (`git` is installed: 2.52).

Throughout, `netuser2011` is used as the GitHub username — taken from the part before `@` in the local `git config user.email` (for a noreply address, drop the leading numeric ID and the plus sign). The repo URL, CI badge, changelog compare links, and issue-template contact all use this name; public docs need only the username, never your email, user ID, or local path. If it's wrong, do a global replace:

```bash
sed -i 's/netuser2011/your-username/g' PUBLISHING.md CHANGELOG.md SECURITY.md \
    .github/ISSUE_TEMPLATE/config.yml

# verify nothing remains (this should print nothing)
grep -rn "netuser2011" . --include="*.md" --include="*.yml" | grep -v "^./.git/"
```

The `https://github.com/<owner>/<repo>/releases/latest` in `.github/ISSUE_TEMPLATE/bug_report.md` **intentionally** keeps the angle brackets: that is the repo the reporter is describing, not this project.

---

## Step 0: Four things to confirm before publishing

```bash
cd "your-path/gh-release-helper"      # this folder itself, don't run from elsewhere

# 1) personal data and secrets are all ignored
git check-ignore -v .github_token favorites.json config.json crash.log

# 2) no token in the source (should only list explanatory text in README/SECURITY, no ghp_ strings)
grep -rn "ghp_[A-Za-z0-9]" --include="*.py" .

# 3) no local username hardcoded in docs or code (this must print nothing)
#    includes *.spec and *.iss: these store packaging paths, the easiest place to miss
grep -rn "$(basename "$HOME")" --include="*.md" --include="*.py" --include="*.yml" --include="*.bat" --include="*.spec" --include="*.iss" .

# 4) nothing unexpected in the pending commit list
ls -a
```

Acceptance criteria:

- Check 1 prints four lines (meaning those four files won't be committed).
- Check 2 **must not match any `.py` file**. A real token was once written into the source — make sure it has been revoked at <https://github.com/settings/tokens>; replacing a leaked token is cheaper than hoping nobody saw it.
- Same for check 3: write absolute paths as `your-path/gh-release-helper`, use `$env:USERNAME` in PowerShell examples instead of the real name; no desktop path or `C:/Users/...` in the public repo.
- `.github_token` holds a real token; before publishing it's best to delete it (`rm .github_token`): the program falls back to anonymous mode, and pressing `5` in the menu asks again, writing the token only to the local file. If you keep it, its permissions are usually `0666`; tighten on PowerShell:
  ```powershell
  icacls .github_token /inheritance:r /grant:r "$env:USERNAME:F"
  ```

## Step 1: Initialize the repo

```bash
git init -b main
git add .
git status          # read it line by line: favorites.json / .github_token / crash.log must not appear
```

If those files show up after `git add .`, `.gitignore` isn't working — don't commit, go back and check.

## Step 2: First commit

```bash
git commit -m "feat: Interactive GitHub Release downloader v1.0.0

Four-step terminal menu: search repos, view favorites, add favorite, exit.
Favorites keyed by owner/repo in favorites.json; downloads support browser
launch and requests streaming, with temporary or remembered save directory.
All through the official REST API, requests only."

git log --oneline
git show --stat HEAD
```

Before committing, replace the copyright holder on line 1 of `LICENSE` with your name or GitHub username (optional; `gh-release-helper contributors` is also valid). If switching to Apache-2.0 or GPL-3.0, change the README License section and that line together.

## Step 3: Create the repo on GitHub

Web → `+` → New repository:

| Field | Suggested |
| --- | --- |
| Repository name | `gh-release-helper` |
| Description | `Search GitHub repos in the terminal, manage favorites, one-click download of release assets, requests only` |
| Visibility | **Public** |
| Initialize with a README | **No** (README exists locally; checking this causes a conflict) |
| .gitignore / License | both **None** (already present locally) |

Or via CLI (after `gh auth login`):

```bash
gh repo create netuser2011/gh-release-helper --public \
  --description "Search GitHub repos in the terminal, manage favorites, one-click download of release assets, requests only" \
  --source . --remote origin --push
```

## Step 4: Push

```bash
git remote add origin https://github.com/netuser2011/gh-release-helper.git
git remote -v
git push -u origin main
```

When asked for a password: GitHub no longer accepts account passwords — use a Personal Access Token (classic, with `repo`) as the password, or switch to an SSH URL. If Windows Credential Manager has an old password saved, delete that entry first.

## Step 5: Repo settings (five places on the web)

1. **About** (gear at lower right)
   - Description: the sentence above
   - Website: leave empty
   - Topics: `github-release` `download` `cli` `terminal` `python` `github-api` `release-assets` `windows-console` `interactive-cli` `favorites`
2. **README badge**: add once CI is green
   ```markdown
   ![CI](https://github.com/netuser2011/gh-release-helper/actions/workflows/ci.yml/badge.svg)
   ```
3. **Issues**: confirm "Allow multiple issue templates" is on so `.github/ISSUE_TEMPLATE/` takes effect (new issues will ask which template to use).
4. **Security → Advanced Security**: enable Private vulnerability reporting so the private-report entry in SECURITY.md works.
5. **Settings → Branches**: protect `main` requiring CI to pass before merge (optional when working alone).

## Step 6: Check CI

After pushing, open **Actions** and look for two jobs:

- `Offline unit tests · Python 3.10 / 3.11 / 3.12 / 3.13`
- `Windows console smoke · errors stay visible`

Everything must be green. The second has a specific check: with `PYTHONUTF8` / `PYTHONIOENCODING` unset, run the menu exit once under the system default encoding — that's the exact trigger of the old "double-click crash"; break it and the job goes red.

## Step 7: Package the Windows artifacts

From v2.1.0 there are **two editions, GUI / TUI**, four assets total, produced by the same `GHDownloader.spec` switched via environment variable. All paths are relative to the repo root; no machine-specific edits needed:

```powershell
python -m pip install pyinstaller

# GUI edition (entry main.py, double-click opens the graphical UI)
$env:GHD_VARIANT='gui'
python -m PyInstaller --clean --noconfirm GHDownloader.spec   # → dist\GH Downloader GUI\
Compress-Archive -Path "dist\GH Downloader GUI\*" `
  -DestinationPath "Output\GHDownloader-GUI-Windows-V2.1.0.zip"
iscc setup-gui.iss        # → Output\GHDownloader-GUI-V2.1.0-Setup.exe

# TUI edition (entry ghd.py, double-click opens the numbered menu)
$env:GHD_VARIANT='tui'
python -m PyInstaller --clean --noconfirm GHDownloader.spec   # → dist\GH Downloader TUI\
Compress-Archive -Path "dist\GH Downloader TUI\*" `
  -DestinationPath "Output\GHDownloader-TUI-Windows-V2.1.0.zip"
iscc setup-tui.iss        # → Output\GHDownloader-TUI-V2.1.0-Setup.exe

Remove-Item Env:\GHD_VARIANT
```

Four version numbers must match; missing any one yields 404 download links or "there's always an update":

| Location | Value |
| --- | --- |
| `version.txt` | single source of truth (`V2.1.0`); no hardcoded version in source |
| `setup-gui.iss` / `setup-tui.iss` | `AppVersion=2.1.0` + `OutputBaseFilename=GHDownloader-{GUI,TUI}-V2.1.0-Setup` |
| README / RELEASE_NOTES links | `.../releases/download/v2.1.0/GHDownloader-{GUI,TUI}-V2.1.0-Setup.exe` |
| `docs/index.html` button links | same, update portable zips too |

After building, verify three things offline:

- Both `dist\GH Downloader GUI\_internal\version.txt` and `dist\GH Downloader TUI\_internal\version.txt` exist with the new version. Without it the program thinks it's `V0.0.0` and always prompts for an update.
- Double-click `GH Downloader GUI.exe` opens the graphical UI; `GH Downloader TUI.exe` opens the numbered menu.
- After extracting a portable zip, the exe and `_internal\` must stay in the same directory; don't move the exe alone.

## Step 8: Tag and publish a Release

```bash
git tag -a v2.1.0 -m "v2.1.0: ghd command / UI layering / terminal numbered menu by default"
git push origin v2.1.0
```

Web → Releases → Draft new release → pick `v2.1.0`:

- **Release title**: `v2.1.0 ghd command · UI layering · terminal numbered menu`
- **Describe what this release does**: paste the body of `RELEASE_NOTES.md`, not just "see changelog"
- **Upload four binary assets** (Step 7 output; names must match README/site links character for character):
  `GHDownloader-GUI-V2.1.0-Setup.exe`, `GHDownloader-GUI-Windows-V2.1.0.zip`,
  `GHDownloader-TUI-V2.1.0-Setup.exe`, `GHDownloader-TUI-Windows-V2.1.0.zip`
- Leave source archives to GitHub's built-in `Source code (zip/tar.gz)`; no need to upload your own `git archive`

## Step 9: Help people find it

The README's first screen already states the "find it even if you don't know the author" selling point. Consider posting to (use your judgment):

- V2EX, Reddit `r/commandline`, `r/Python`, Zhihu / Sspai
- PRs to list repos like `awesome-cli-apps`, `awesome-python`

One-line pitch:
> Works even when you don't know the author — type a repo name to get candidates, pick by number in the terminal, choose type and line, download in one click, resume after interruption. There's also a desktop GUI, and Python-free installers on Windows.

## Post-publish checklist

- [ ] On a clean machine (or fresh venv): `git clone` → `pip install -r requirements.txt` → `python main.py`
- [ ] `Double-click StartTUI.bat` enters the menu: it finds Python, installs `requests` from `requirements.txt` if missing; set a deliberately wrong `GITHUB_TOKEN` and the error must stay on screen awaiting a keypress. `StartGUI.bat` opens the GUI
- [ ] `StartTUI.bat` / `StartGUI.bat` are still pure ASCII: `grep -nP '[^\x00-\x7F]' StartTUI.bat` prints nothing. If Chinese gets into these scripts, cmd.exe re-reads by byte offset and executes half a sentence as a command — don't edit them
- [ ] Anonymous (delete `.github_token`), search 15 times in a row, check the rate-limit message is clear
- [ ] Actions all green; badge renders
- [ ] New-issue page shows the "Bug report / Feature request" templates
- [ ] `git log --all -p -S "ghp_"` prints nothing (no token in history)
- [ ] The four asset names on the Release page match README / RELEASE_NOTES / site links character for character, and none 404
- [ ] Run both installers and portable zips once: GUI title-bar version equals `version.txt`, and "Check for updates" no longer reports a newer build
- [ ] Download once with a proxy tool running: with IPv6 literals like `[::1]` in `NO_PROXY`, speed test and download must not raise `InvalidURL`
