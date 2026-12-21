---
name: Bug report
about: Program error, download failure, or broken UI
title: "[Bug] "
labels: bug
assignees: ""
---

<!-- Delete this line before submitting: crash.log normally contains no token, but check it yourself before pasting. -->

**What happened**
Describe the symptom in one sentence, e.g. "searched for `files`, picked option 1, got an SSL certificate verification error".

**How to reproduce**
1. Run `python main.py` (or `StartTUI.bat` / `StartGUI.bat` / `python cli.py xxx/yyy`)
2. Enter `1`, keyword `files`
3. Pick option `1`
4. See the error: ...

**Expected vs. actual behavior**


**Full error text**

```
Paste the entire error from the console here; if the window is gone, paste the last section of crash.log
```

**Environment**

- OS: Windows 11 / macOS / Ubuntu ... (include version)
- Python: output of `python -V`
- requests: the Version from `python -m pip show requests`
- Proxy tool running (SteamTools / Clash / Charles / corporate gateway): yes / no
- GitHub Token configured (no need to say which one, just yes or no):

**Additional context**

- For the same repo, can you see the files at `https://github.com/<owner>/<repo>/releases/latest` in a browser?
- Does it happen with a different repo too? (helps tell a network issue from a code issue)
- Download issues: which method was used (terminal / browser / copy link only), which line (auto speed test / direct / mirror), did a progress bar appear, and how big was the file?
- Did you set `GHR_THREADS` or `GHR_DOWNLOAD_DIR`? What values?
