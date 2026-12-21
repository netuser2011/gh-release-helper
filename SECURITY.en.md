# Security Policy

## What this tool touches

| Data | Location | Committed to Git? |
| --- | --- | --- |
| GitHub Token | `.github_token` (mode 600 on POSIX) | `.gitignore`d |
| Favorites list | `favorites.json` | `.gitignore`d |
| Download directory preference | `config.json` | `.gitignore`d |
| Crash log | `crash.log` | `.gitignore`d |

There are only two network destinations: `api.github.com` (read APIs) and `github.com` (download assets, open browser). No analytics, no telemetry, and no write operations (only `GET`, effectively read-only). Self-update only triggers after you explicitly choose "Check for updates"; download and install each require a confirmation, so it never upgrades silently — see the README privacy section.

## How the Token is used

- There is no real token in the source, and there never will be. Lookup order is fixed: `--token` argument > `GITHUB_TOKEN` environment variable > local `.github_token` file.
- The token only appears in the request header to `api.github.com` (`Authorization: Bearer ...`).
- The configuration entry (menu option `5`, first-run prompt) does only three things: print GitHub's official token-creation URL, hand it to the default browser, and write what you paste into `.github_token`. The pasted token is not echoed on screen or written to `crash.log`; the printed URL contains only `scopes=public_repo` and this project's name, no account info or local paths.
- To stop keeping a token on this machine: delete `.github_token` and the program falls back to anonymous mode (60 req/hour); press `5` next time to configure again. To fully revoke it, use the page below.
- Grant only the minimum default scope (public repos need no scope at all).
- **If a token is accidentally committed, pasted into an issue, or shared in chat**: treat it as leaked. Immediately revoke it at <https://github.com/settings/tokens> and generate a new one, then replace your local `.github_token`. Revoking takes a minute and costs far less than dealing with a leak later.
- To confirm history is clean: `git log --all --stat -- .github_token` should print nothing.

## Download protections

- Asset filenames are sanitized first: only the last path segment is kept, `< > : " / \ | ? *` and control characters are removed, empty names fall back to `release-asset`, and length is capped at 150 characters. `../../etc/passwd` becomes just `passwd` in the target directory and cannot escape it.
- Files with the same name are never overwritten; `(1)`, `(2)`, etc. are appended.
- Data is written to `.part` first and renamed only when the byte count matches `Content-Length`. A length mismatch, an HTML response, Ctrl+C, or a dropped connection removes the temp file, so no "looks complete but won't open" leftover is kept.
- Only the `browser_download_url` returned by the API is trusted. If a release's asset is replaced, the GitHub-side link changes too — this layer trusts GitHub, so keep verifying against the official domain as usual.

## Reporting a vulnerability

Please do not open a public issue. Prefer GitHub's private vulnerability report:
repo page → **Security → Report a vulnerability** (requires the maintainer to enable it under Security → Advanced Security).

If that entry is not available, you may open a minimal issue saying "security issue found, details attached" to get attention, or leave a message at <https://github.com/netuser2011/gh-release-helper/issues>; the maintainer will follow up privately.

## Known non-vulnerabilities

- `os.system("")` is only used to enable ANSI escape sequences on the Windows console; it executes no user input.
- `StartTUI.bat` / `StartGUI.bat` run `chcp 65001` to change the code page, affecting only the current console window.
- "Open in browser" simply hands the link to the system default browser; it injects no script and downloads nothing silently.
