"""Verify package contracts, meaningful failure paths, and safe resume behavior."""
import argparse
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(python, folder, script, expected=0, env=None):
    proc = subprocess.run([str(python), *script], cwd=folder, env=env, text=True, capture_output=True, encoding='utf-8')
    assert proc.returncode == expected, proc.stdout + proc.stderr
    print(proc.stdout + proc.stderr, end='')
    return proc.stdout + proc.stderr


def package_checks(folder, python):
    archive = folder / 'dist/package.tar.gz'
    native = 'native_sum.exe' if os.name == 'nt' else 'native_sum'
    with tarfile.open(archive) as stream:
        assert set(stream.getnames()) == {'profiler.py', native, 'manifest.json'}
        manifest = json.load(stream.extractfile('manifest.json'))
    assert 'SMOKE PASS:' in run(python, folder, ['smoke_artifact.py'])
    wrong = dict(os.environ, SOURCE_SHA='deliberately-wrong-test-sha')
    proc = subprocess.run([str(python), 'smoke_artifact.py'], cwd=folder, env=wrong, capture_output=True)
    assert proc.returncode != 0 and '源码版本不匹配'.encode() in proc.stderr
    with tempfile.TemporaryDirectory() as directory:
        broken = Path(directory) / 'broken.tar.gz'
        with tarfile.open(broken, 'w:gz') as output:
            with tarfile.open(archive) as source:
                for member in source.getmembers():
                    if member.name == 'manifest.json':
                        changed = dict(manifest, system='wrong-system')
                        raw = json.dumps(changed).encode()
                        member.size = len(raw)
                        output.addfile(member, io.BytesIO(raw))
                    else:
                        output.addfile(member, source.extractfile(member))
        proc = subprocess.run([str(python), 'smoke_artifact.py', str(broken)], cwd=folder, capture_output=True)
        assert proc.returncode != 0 and '系统不匹配'.encode() in proc.stderr
    print('PASS: package members, isolated smoke, wrong SHA and wrong system rejected')


def resume_checks():
    spec = importlib.util.spec_from_file_location('resume', ROOT / 'tools/resume.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    course = json.loads((ROOT / 'tools/course-source.json').read_text(encoding='utf-8'))
    migration = json.loads((ROOT / 'data/migration.json').read_text(encoding='utf-8'))
    with tempfile.TemporaryDirectory() as directory:
        repo = Path(directory)
        for args in [['init', '-b', 'lesson/windows-resume-23'], ['config', 'user.name', 'Fixture'],
                     ['config', 'user.email', 'fixture@example.invalid'],
                     ['remote', 'add', 'origin', 'https://github.com/Orion-code22/myprof-ci-02.git']]:
            subprocess.run(['git', '-C', str(repo), *args], check=True, stdout=subprocess.DEVNULL)
        for name in ['profiler.py', 'summary.cpp']:
            (repo / name).write_text(course['lessons'][22]['files'][name], encoding='utf-8')
        (repo / '.pre-commit-config.yaml').write_text(migration['.pre-commit-config.yaml']['body'], encoding='utf-8')
        for args in [['add', '.'], ['commit', '-m', 'fixture']]:
            subprocess.run(['git', '-C', str(repo), *args], check=True, stdout=subprocess.DEVNULL)
        module.migrate(repo, True)
        assert not (repo / 'package_artifact.py').exists(), 'Never complete chapter24 in resume'
        assert (repo / '.gitattributes').exists()
        subprocess.run(['git', '-C', str(repo), 'add', '.'], check=True)
        subprocess.run(['git', '-C', str(repo), 'commit', '-m', 'fixture: attributes'], check=True, stdout=subprocess.DEVNULL)
        (repo / 'package_artifact.py').write_text('# custom later work\n', encoding='utf-8')
        before = hashlib.sha256((repo / 'package_artifact.py').read_bytes()).hexdigest()
        try:
            module.migrate(repo, True)
        except AssertionError:
            pass
        else:
            raise AssertionError('Dirty work must stop migration')
        assert hashlib.sha256((repo / 'package_artifact.py').read_bytes()).hexdigest() == before
        subprocess.run(['git', '-C', str(repo), 'add', '.'], check=True)
        subprocess.run(['git', '-C', str(repo), 'commit', '-m', 'fixture: custom later work'], check=True, stdout=subprocess.DEVNULL)
        try:
            module.migrate(repo, True)
        except AssertionError:
            pass
        else:
            raise AssertionError('Unknown committed later logic must stop migration')
        assert hashlib.sha256((repo / 'package_artifact.py').read_bytes()).hexdigest() == before
    print('PASS: resume preserves history, does not add chapter24, rejects dirty and unknown later work')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--lab', type=Path)
    args = parser.parse_args()
    resume_checks()
    if args.lab:
        package_checks(args.lab.resolve(), sys.executable)
