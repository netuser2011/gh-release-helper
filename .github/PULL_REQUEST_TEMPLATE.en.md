## What this PR changes

One sentence on the motivation, then bullet points. For bug fixes, include the issue number (`Fixes #123`).

-

## How to verify

List the commands you actually ran, not just "tests pass":

```bash
python -m unittest discover -s tests
python main.py
```

## Checklist

- [ ] `python -m unittest discover -s tests` is all green
- [ ] `python -m py_compile main.py cli.py github_api.py downloader.py favorites.py ui.py bootstrap.py` produces no output
- [ ] Manually run once in a Chinese Windows console (default GBK): UI does not crash, errors stay visible
- [ ] Any new user-visible behavior is noted under `[Unreleased]` in `CHANGELOG.md`
- [ ] No new third-party dependency; if there is one, it is documented in README and CI
- [ ] No hardcoded token, repo name, author name, or file type
- [ ] Did not commit `favorites.json` / `config.json` / `.github_token` / `crash.log`
- [ ] If download logic changed: `.part` cleanup, filename sanitization, and no-overwrite-on-name-collision still hold

## Screenshots / recordings (when the UI changes)
