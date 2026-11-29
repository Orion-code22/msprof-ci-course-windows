import os
import subprocess
import sys

if sys.argv[1:2] == ['--git']:
    # CI 中比较明确的两个提交；-z 能保留文件名中的空格。
    raw = subprocess.check_output(['git', 'diff', '--name-only', '-z', sys.argv[2], sys.argv[3]])
    paths = [value.decode() for value in raw.split(b'\0') if value]
else:
    # 本地只需传文件名，不必先创建 Git 仓库。
    paths = sys.argv[1:]
need_build = any(not path.endswith(('.md', '.rst')) for path in paths)
result = 'yes' if need_build else 'no'
print('need_build=' + result)
if os.environ.get('GITHUB_OUTPUT'):
    with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as stream:
        stream.write('need_build=' + result + '\n')
