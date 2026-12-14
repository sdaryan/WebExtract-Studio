# Node entry points

[Map](../AGENTS.md). `webextract.js` forwards CLI arguments without a shell; the first demo or run downloads dependencies into a per-user Python environment under `~/.webextract-studio` and installs the browser shell in Playwright’s cache. Start one bootstrap at a time. For a broken cache move the matching environment aside and retry. `mpx` is a repository-local alias only; use `node bin/mpx webextract-studio --help`. Verify launcher help with `npm test`.
