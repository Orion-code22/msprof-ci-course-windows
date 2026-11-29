import json
import os
import platform
import tarfile
from pathlib import Path

# Windows 与 Linux 使用同一份源码，各自打包本机真正编译的程序。
native_name = 'native_sum.exe' if os.name == 'nt' else 'native_sum'
files = [Path('profiler.py'), Path('build') / native_name]
for source in files:
    if not source.is_file():
        raise FileNotFoundError('请先成功编译，再打包：' + str(source))
manifest = {
    'system': platform.system(),
    'arch': platform.machine(),
    'source_sha': os.environ.get('SOURCE_SHA', 'local-example'),
}
Path('build').mkdir(exist_ok=True)
Path('build/manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
Path('dist').mkdir(exist_ok=True)
with tarfile.open('dist/package.tar.gz', 'w:gz') as archive:
    for source in files + [Path('build/manifest.json')]:
        archive.add(source, arcname=source.name)
print('已创建 dist/package.tar.gz')
print(manifest)
