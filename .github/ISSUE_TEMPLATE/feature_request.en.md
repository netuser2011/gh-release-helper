---
name: Feature request
about: A menu item, download method, or interaction you'd like added
title: "[Feature] "
labels: enhancement
assignees: ""
---

**What problem would this solve**
Describe the scenario first, not the implementation. E.g. "the projects I download often have multiple releases, but I can only get the latest one".

**How you imagine using it**
Spell out the interaction, especially how many input steps are needed:

```
1  Search repositories
2  View favorites
...
```

**Current workaround (optional)**
How you cope today without this feature.

**Would it break any existing conventions**
The project has a few standing rules. If your idea touches one, please explain why:

- Use only the official GitHub REST API; never parse HTML pages
- No GUI framework dependency for the terminal; keyboard-first, avoid requiring command-line flags
- As few third-party dependencies as possible (currently requests only)
- No hardcoded tokens, repo names, author names, or file types in the source
