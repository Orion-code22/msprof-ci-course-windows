import json
import os
import platform
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

native_name = 'native_sum.exe' if os.name == 'nt' else 'native_sum'
archive_path = sys.argv[1] if len(sys.argv) > 1 else 'dist/package.tar.gz'
with tempfile.TemporaryDirectory() as directory:
    target = Path(directory)
    with tarfile.open(archive_path, 'r:gz') as archive:
        expected = {'profiler.py', native_name, 'manifest.json'}
        members = archive.getmembers()
        if len(members) != 3 or {member.name for member in members} != expected:
            raise ValueError('包内容不完整，或不是当前操作系统的程序')
        for member in members:
            if not member.isfile():
                raise ValueError('unexpected archive member')
            with archive.extractfile(member) as stream:
                (target / member.name).write_bytes(stream.read())
    manifest = json.loads((target / 'manifest.json').read_text(encoding='utf-8'))
    assert manifest['system'] == platform.system(), '系统不匹配'
    assert manifest['arch'] == platform.machine(), 'CPU 架构不匹配'
    if os.environ.get('SOURCE_SHA'):
        assert manifest['source_sha'] == os.environ['SOURCE_SHA'], '源码版本不匹配'
    python_result = subprocess.check_output([sys.executable, 'profiler.py'], cwd=target, text=True)
    binary = target / native_name
    if os.name != 'nt':
        binary.chmod(0o755)
    native_result = subprocess.check_output([str(binary)], cwd=target, text=True)
    assert python_result.strip() == 'total_us = 20'
    assert native_result.strip() == '20'
    print('SMOKE PASS:', manifest)
