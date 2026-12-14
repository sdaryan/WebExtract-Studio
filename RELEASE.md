# WebExtract Studio v1.0.0 — release notes (draft)

WebExtract Studio turns permitted static lists into reviewable local datasets. Select a row in the Persian UI, preview the fields and export an Excel workbook. Resume interrupted jobs at committed pages. Schedules run only while the app is open. Optional source-only model enrichment is separate from collection.

## Download and verify

After approval, open **Releases → v1.0.0 → Assets** in the verified upstream repository. No Windows assets are available from this working tree. GitHub's source ZIP is not the portable app. Compare `Get-FileHash -Algorithm SHA256 .\filename` against the trusted release manifest before running anything; hashes alone do not authenticate the publisher.

| Artifact | SHA-256 |
|---|---|
| WebExtract-Studio-1.0.0-Windows-x64-Portable.zip | Pending Windows build |
| WebExtract-Studio-1.0.0-Windows-x64-Setup.exe | Pending Windows build |
| webextract_studio-1.0.0-py3-none-any.whl (local Linux build only) | `10aaee9cf98a5b376ea10c3efb528fd91aeec1b02a29afb0f6a0db06444a72c4` |
| webextract-studio-1.0.0.tgz (local npm candidate only) | `1783945eaa00d81d699a144ff82afba4af23845977dd5cc62e58ca9ec6a6fe08` |
| Demo-1.0.0.xlsx (local synthetic fixture) | `b0e88f82e798273c028763fa1913c550f8a87b9887f89759daae6bd76a3fc3d5` |

Local Node help passed. A clean bootstrap stopped at pip hash verification during downloads. Do not disable verification. Retry from a trusted source and verify the end-to-end demo before publishing the launcher.

The source ZIP digest is external in `local-checksums.sha256` to avoid a self-reference. Rebuilds may differ. For Windows use the attached `checksums.sha256`. Extract the **whole** portable ZIP and run `WebExtractStudio.exe`, or run Setup as the current user. Both share local data; back up before uninstall. See [acceptance](release/README.md) and [notices](THIRD_PARTY.md).

## Maintainer gates

Protect the v1.0.0 tag and `windows-release` environment with required reviewers. Restrict the disposable self-hosted runner group to this protected release workflow only (never PRs); install GitHub CLI, Git, Windows 11 x64, CPython 3.11.9 x64 and Inno Setup 6.4.3. Review CI for the exact commit. `git tag -s v1.0.0 -m v1.0.0` then `git push origin v1.0.0` triggers the draft job; a local tag alone does not. Only approve upload after redistribution review. Before publication, run offline clean-VM acceptance, replace pending hashes in the draft from the verified build, remove local-only notes, confirm licensing and document signing status. Never publish a failed or partial build.
