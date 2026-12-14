"""Source-only handoff. Never masquerades as a Windows binary package."""
from pathlib import Path
from tempfile import TemporaryDirectory
from verify import archive, report

FILES = '''AGENTS.md README.md README.fa.md START-HERE.fa.md run.bat CHANGELOG.md THIRD_PARTY.md pyproject.toml requirements.lock
 docs/README.md docs/DECISIONS.md docs/ERRORS.md docs/LEARNINGS.md docs/PROJECT_STATUS.md docs/UI.png docs/Demo.gif
 release/README.md release/desktop.py release/build.ps1 release/check.ps1 release/build.py release/verify.py
 release/setup.iss release/studio.spec release/windows.lock release/source.py release/licenses/GPL-3 release/licenses/LGPL-3
 src/README.md src/webextract/README.md src/webextract/__init__.py src/webextract/__main__.py
 src/webextract/actions.py src/webextract/backup.py src/webextract/browser.py src/webextract/cli.py
 src/webextract/demo.py src/webextract/engine.py src/webextract/gui.py src/webextract/library.py
 src/webextract/model.py src/webextract/network.py src/webextract/output.py src/webextract/picker.js
 src/webextract/rules.py src/webextract/schedule.py src/webextract/selection.py src/webextract/storage.py
 src/webextract/worker.py tests/README.md tests/bench.py tests/capture.py tests/test_desktop.py
 tests/test_engine.py tests/test_phase3.py tests/test_release.py tests/test_repository.py
 LICENSE CONTRIBUTING.md SECURITY.md RELEASE.md requirements-dev.txt package.json .env.example .gitignore .gitattributes
 .github/GUIDE.md .github/ISSUE_TEMPLATE/bug_report.md .github/ISSUE_TEMPLATE/feature_request.md
 .github/PULL_REQUEST_TEMPLATE.md .github/workflows/README.md .github/workflows/ci.yml .github/workflows/release.yml
 bin/README.md bin/webextract.js bin/mpx ai_plugins/README.md ai_plugins/__init__.py ai_plugins/__main__.py
 ai_plugins/example_plugin.py release/licenses/README.md docs/assets/README.md docs/assets/architecture.svg
 docs/assets/flow.gif docs/assets/schematic-demo.gif docs/i18n/README.md
 tools/README.md tools/generate_schematic_gif.py tools/check_secrets.py'''.split()
FILES.extend(f'docs/i18n/README.{lang}.md' for lang in 'fa zh es ar ru fr de ja pt hi'.split())

if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    dist = root/'dist'
    dist.mkdir(exist_ok=True)
    source = dist/'WebExtract-Studio-1.0.0-Source.zip'
    with TemporaryDirectory() as tmp:
        archive(root, FILES, source, Path(tmp)/'source', source=True)
    outputs = [source, dist/'webextract_studio-1.0.0-py3-none-any.whl', dist/'Demo-1.0.0.xlsx']
    node_package = dist/'webextract-studio-1.0.0.tgz'
    if node_package.exists():
        outputs.append(node_package)
    report(outputs, dist/'local-checksums.sha256')
