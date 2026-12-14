"""Heuristic check of Git candidate paths and working tree bytes; never print matches."""
from pathlib import Path
import re
import subprocess

PATTERNS = re.compile(
    rb'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|(?:AKIA|ASIA)[A-Z0-9]{16}|'
    rb'(?:gh[pousr]_|github_pat_|sk-|npm_|hf_|xox[baprs]-)[a-zA-Z0-9_-]{18,}|'
    rb'(?i:https?://[^/\s:@]+:[^/\s@]+@)|'
    rb'''(?i:\b(?:api[_-]?key|secret|access[_-]?token|token|password|passwd|client_secret)\b["']?\s*[:=]\s*["']?(?!os\.environ\[|SENTINEL['"])[^\s"'${}(),;\[\]]{6,})'''
)


def main():
    root = Path(__file__).resolve().parents[1]
    names = subprocess.check_output(['git', 'ls-files', '--cached', '--others',
                                     '--exclude-standard', '-z'], cwd=root).split(b'\0')
    bad = 0
    for raw in filter(None, names):
        file = root / raw.decode('utf8')
        name = file.name.lower()
        if (file.is_symlink() or not file.is_file() or
                (name.startswith('.env') and name != '.env.example') or
                name in {'.npmrc', '.pypirc', 'id_rsa', 'id_ed25519', 'credentials.json'} or
                file.suffix.lower() in {'.key', '.pem', '.pfx', '.p12', '.har', '.sqlite3'} or
                PATTERNS.search(file.read_bytes())):
            print('Review:', file.relative_to(root))
            bad += 1
    print(f'{len(names)-1} paths; {bad} flagged')
    return int(bool(bad))


if __name__ == '__main__':
    raise SystemExit(main())
