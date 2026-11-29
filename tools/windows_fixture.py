"""Create disposable D-drive fixtures on a GitHub Windows Runner only."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

assert os.name == 'nt' and os.environ.get('GITHUB_ACTIONS') == 'true'
ROOT = Path(__file__).resolve().parents[1]
book = Path(r'D:\CI\msprof-ci-course-windows')
lab = Path(r'D:\CI\myprof-ci-02')
assert not book.exists() and not lab.exists(), 'Never replace existing work'
shutil.copytree(ROOT, book, ignore=shutil.ignore_patterns('.git', '.qa', '.venv', '__pycache__'))
subprocess.run([sys.executable, '-m', 'venv', str(book / '.venv')], check=True)
python = book / '.venv/Scripts/python.exe'
subprocess.run([str(python), '-m', 'pip', 'install', '-r', str(book / 'requirements.txt')], check=True)
lab.mkdir()
course = json.loads((book / 'tools/course-source.json').read_text(encoding='utf-8'))
for name, body in course['lessons'][22]['files'].items():
    dest = lab / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(body, encoding='utf-8')
(lab / 'README.md').write_text('# Disposable Windows fixture\n', encoding='utf-8')
for args in [
    ['init', '-b', 'main'], ['config', 'user.name', 'Windows fixture'],
    ['config', 'user.email', 'fixture@example.invalid'], ['add', '.'],
    ['commit', '-m', 'fixture: completed chapter 23'],
    ['remote', 'add', 'origin', 'https://github.com/Orion-code22/myprof-ci-02.git'],
]:
    subprocess.run(['git', '-C', str(lab), *args], check=True)
print('Prepared disposable D-drive course environment and chapter23 lab')
