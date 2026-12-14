# Contributing

Read [LICENSE](LICENSE), [architecture](AGENTS.md) and [security policy](SECURITY.md). Submit only material you can license under the project terms. Discuss changes to schemas, access checks, network destinations or packaging first. Use a topic branch and focused commits like `fix(storage): retain the last committed page` or `docs(fa): clarify backups`.

Follow the [development setup](README.md), then run from the repository root:

```sh
python -m pip install -r requirements-dev.txt
python tools/check_secrets.py
python -m pyflakes src tests release tools ai_plugins
QT_QPA_PLATFORM=offscreen python -m pytest -q
npm test
npm pack --dry-run --ignore-scripts
```

PowerShell: set `$env:QT_QPA_PLATFORM='offscreen'` before pytest. Use local synthetic fixtures only. Provide failing and passing evidence, environment, privacy impact and rollback. Never submit real exports, tokens or unredacted logs. Update translations, [changelog](CHANGELOG.md) and package allowlists when applicable. A Linux pass does not certify Windows.
