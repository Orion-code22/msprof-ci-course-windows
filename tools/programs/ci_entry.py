import os
import subprocess
import sys
from pathlib import Path


def run_stage(mode, archive='dist/package.tar.gz'):
    if mode == 'build':
        Path('build').mkdir(exist_ok=True)
    if os.name == 'nt':
        compile_command = [
            'cl.exe', '/nologo', '/EHsc', '/MT',
            '/Febuild\\native_sum.exe', '/Fobuild\\summary.obj', 'summary.cpp',
        ]
        binary = str(Path('build/native_sum.exe').resolve())
    else:
        compile_command = ['c++', '-std=c++11', 'summary.cpp', '-o', 'build/native_sum']
        binary = str(Path('build/native_sum').resolve())
    commands = {
        'test': [[sys.executable, '-m', 'unittest', '-v']],
        'build': [compile_command, [binary], [sys.executable, 'package_artifact.py']],
        'smoke': [[sys.executable, 'smoke_artifact.py', archive]],
    }
    for command in commands[mode]:
        print('统一入口调用:', ' '.join(command), flush=True)
        subprocess.run(command, check=True)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'test'
    run_stage(mode, sys.argv[2] if len(sys.argv) > 2 else 'dist/package.tar.gz')
