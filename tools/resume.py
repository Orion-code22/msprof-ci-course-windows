"""Inspect/migrate known tutorial files on a clean learner branch; never commit or push."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True, encoding='utf-8').strip()


def digest(body):
    return hashlib.sha256(body.encode('utf-8')).hexdigest()


def migrate(repo, prepare=False):
    repo = repo.resolve()
    assert Path(git(repo, 'rev-parse', '--show-toplevel')).resolve() == repo, '请指定练习仓库根目录'
    url = git(repo, 'remote', 'get-url', 'origin')
    if url.startswith('https://'):
        parsed = urlsplit(url)
        identity = (parsed.hostname or '') + parsed.path
    else:
        identity = url.split('@')[-1].replace(':', '/', 1)
    assert identity.rstrip('/').removesuffix('.git').lower() == 'github.com/orion-code22/myprof-ci-02', 'origin不是当前练习库，停止'
    assert not git(repo, 'status', '--porcelain'), '存在未提交或未跟踪改动；先处理自己的工作，不自动覆盖'
    assert (repo / 'profiler.py').is_file() and (repo / 'summary.cpp').is_file(), '尚未到第23章，先核对进度'
    later = [name for name in ['package_artifact.py', 'smoke_artifact.py', 'ci_entry.py'] if (repo / name).exists()]
    print('练习仓库：Orion-code22/myprof-ci-02')
    print('分支：' + git(repo, 'branch', '--show-current'))
    print('当前提交：' + git(repo, 'rev-parse', 'HEAD'))
    print('已存在的后续文件：' + (', '.join(later) or '无；可以准备第24章'))
    if not prepare:
        print('这里只检查。未改动任何练习文件。')
        return []
    assert git(repo, 'branch', '--show-current') == 'lesson/windows-resume-23', '先建立lesson/windows-resume-23分支'
    known = json.loads((ROOT / 'data/migration.json').read_text(encoding='utf-8'))
    changes = []
    for name, record in known.items():
        target = repo / name
        if not target.exists():
            if name == '.gitattributes':
                changes.append((target, record['body']))
            continue  # 不提前加入第24/26/32章的新程序。
        body = target.read_text(encoding='utf-8-sig')
        if body == record['body']:
            continue
        assert digest(body) in record['known_hashes'], '文件有额外修改，请Codex先检视再移植：' + name
        changes.append((target, record['body']))
    # 所有检查完成后才写入；只改已知兼容文件，保持原workflow与业务代码。
    for target, body in changes:
        with target.open('w', encoding='utf-8', newline='\n') as stream:
            stream.write(body)
        print('兼容调整：' + target.name)
    if not changes:
        print('当前文件已经兼容；没有需要提交的改动。')
    print('没有提交、推送或生成打包产物。请用git diff核对。')
    return [target.name for target, _ in changes]


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', type=Path, default=Path(r'D:\CI\myprof-ci-02'))
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    try:
        migrate(args.repo, args.prepare)
    except (AssertionError, subprocess.CalledProcessError) as error:
        raise SystemExit('停止：' + str(error))
