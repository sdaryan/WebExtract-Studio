# Windows build & verification — 1.0.0

Local commands below do not upload files. The separate [tag workflow](../.github/workflows/release.yml) requires a protected Windows 11 runner and prepares a draft only; read [the publication gates](../RELEASE.md) before enabling it. For a local npm handoff run `npm pack --ignore-scripts --pack-destination dist` after creating `dist/` and before `python release/source.py`. The checksum file includes the candidate tarball when present. Source archives allow only explicitly named repository metadata; Windows payloads still disallow hidden paths.

[Project map](../AGENTS.md) · [Status](../docs/PROJECT_STATUS.md) · [Version lock](windows.lock) · [Runtime lock](../requirements.lock)

Build locally from a trusted, freshly extracted Source ZIP, not a previous `dist`. No upload step. Prerequisites: Windows 11 AMD64, CPython 3.11.9 x64 with `py`, PowerShell 5.1, Inno Setup 6.4.3 and access to PyPI and Playwright browser downloads. Use short paths, e.g. `C:\wes`. Build machines need Python; test users must not. Run from project root; supply the actual compiler location:

```powershell
powershell -NoProfile -File .\release\build.ps1 -Iscc 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'
if ($LASTEXITCODE) { throw 'build failed' }
powershell -NoProfile -File .\release\check.ps1 -Dist .\dist
```

[Bootstrap](build.ps1) uses a fresh temporary environment. [Build](build.py) downloads both browser variants into a private staging directory, checks expected revision 1243, runs unittests and invokes [PyInstaller](studio.spec). Its one-directory mode keeps Qt plugins/translations, Playwright's Node driver and picker.js in their expected paths without extracting a browser at every launch. [Entry](desktop.py) sets the browser root to the adjacent `browsers` directory, not an external cache. No browser profile is bundled. Shell supports background runs; full Chromium supports the interactive picker. No cross-build or byte-for-byte reproducibility claim: version pins are not source hashes, and build paths, timestamps and vendor artifacts can vary.

The allowed files come from the fresh COLLECT dependency list, two isolated vendor payloads only, explicit documentation/assets and dependency notices. [Verification](verify.py) rejects unsafe paths, collisions, links and private file classes, writes only the inventory, checks ZIP CRC and hash-matches extracted files. `manifest.sha256` lists payload files, excluding itself. [Inno](setup.iss) consumes per-file entries generated from that same verified inventory. An extracted EXE smoke test must load the translation and picker, run local extraction, match CSV and JSONL and parse Excel XML before copying Windows artifacts to `dist/`. The installer is **not** automatically executed on the build machine. Back up and move previous Windows artifacts before rebuilding. A failed build is not a release. If a browser fetch fails, restore authorized CDN access and rerun; do not use a random browser version.

## Acceptance on an isolated clean Windows 11 x64 VM

Copy only the two Windows outputs, `checksums.sha256` (all in `dist`) and [check.ps1](check.ps1) under `release`. Use a standard user without Python, Node, Playwright cache or development tools; disconnect external networking, leave loopback enabled. Validate hashes against the trusted build report. Take a snapshot. Commands below are for testers only.

```powershell
.\release\check.ps1 -Dist .\dist
Expand-Archive .\dist\WebExtract-Studio-1.0.0-Windows-x64-Portable.zip -DestinationPath C:\WES-Test
.\release\check.ps1 -Dist .\dist -AppDir C:\WES-Test
```

Double-click `WebExtractStudio.exe`, run the [Persian walkthrough](../README.fa.md), save to a Persian path, open XLSX with a compatible reader, check four text-key rows, reopen history, close the app. The separate `--smoke` test reports its temporary output directory and expects three SKU-key rows. Check 100%/150% scaling, focus and native save/cancel. Restore the clean snapshot. Run Setup interactively and verify desktop and Start shortcuts, then:

```powershell
.\release\check.ps1 -Dist .\dist -AppDir "$env:LOCALAPPDATA\Programs\WebExtractStudio"
```

Repeat manual GUI steps. Uninstall with No; data must remain and shortcuts disappear. Reinstall, verify history, then uninstall with Yes **only in the disposable profile**; the data directory should be gone, external exports unchanged. Check silent uninstall separately for data retention. Record OS build, artifact hashes, observations and failures before approval. Roll back by restoring the snapshot. No signing key, publisher identity or product license is provided.

## Source-only fallback

On a prepared development system run `python -m pip wheel --no-build-isolation --no-deps --no-index . -w dist`, install that wheel in an isolated path, run `python -m webextract demo --out <new-dir>` from that installation, verify its output and copy only the synthetic `records.xlsx` as `dist/Demo-1.0.0.xlsx`. Run `python release/source.py` to create the explicit source ZIP and `local-checksums.sha256`. These files do not satisfy the Windows gates. `dist` is generated, never an input tree for the Windows build.
