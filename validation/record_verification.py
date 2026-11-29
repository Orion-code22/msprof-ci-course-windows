"""Maintainer-only readback of one completed run. Requires gh; never triggers CI."""
import argparse
import hashlib
import json
import subprocess
import tarfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = 'Orion-code22/msprof-ci-course-windows'


def gh(*args):
    # GitHub occasionally closes an otherwise valid read request early.
    for attempt in range(3):
        result = subprocess.run(['gh', *map(str, args)], capture_output=True, timeout=60)
        if result.returncode == 0:
            return result.stdout
    raise RuntimeError(result.stderr.decode('utf-8', errors='replace')[:500])


def api(path):
    return json.loads(gh('api', 'repos/' + REPO + '/' + path))


parser = argparse.ArgumentParser()
parser.add_argument('run_id', type=int)
args = parser.parse_args()
run = api('actions/runs/' + str(args.run_id))
assert run['status'] == 'completed' and run['conclusion'] == 'success'
jobs = api('actions/runs/%s/jobs?per_page=100' % args.run_id)['jobs']
assert len(jobs) == 8 and all(job['conclusion'] == 'success' for job in jobs)
folder = ROOT / '.qa' / ('run-' + str(args.run_id))
folder.mkdir(parents=True, exist_ok=True)
if not list(folder.iterdir()):
    gh('run', 'download', args.run_id, '--repo', REPO, '--dir', folder)
windows = []
for item in sorted(folder.glob('windows-*/windows-result.json')):
    data = json.loads(item.read_text(encoding='utf-8-sig'))
    assert data['status'] == 'passed'
    windows.append(data)
assert {item['edition'] for item in windows} == {'Desktop', 'Core'}
browser_files = list(folder.glob('windows-pwsh-*/browser-result.json'))
assert len(browser_files) == 1
browser = json.loads(browser_files[0].read_text(encoding='utf-8-sig'))
assert browser['status'] == 'passed' and browser['platform'] == 'win32' and browser['chapters'] == 36
assert browser['app_sha256'] == hashlib.sha256((ROOT / 'assets/app.js').read_bytes()).hexdigest()
artifacts = []
for file in sorted(folder.glob('mini-*/package.tar.gz')):
    with tarfile.open(file, 'r:gz') as archive:
        assert set(archive.getnames()) == {'profiler.py', 'native_sum', 'manifest.json'}
        manifest = json.load(archive.extractfile('manifest.json'))
    assert manifest['system'] == 'Linux' and manifest['source_sha'] == run['head_sha']
    artifacts.append(dict(name=file.parent.name, manifest=manifest,
                          sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
assert {item['manifest']['arch'] for item in artifacts} == {'x86_64', 'aarch64'}
payload = dict(
    date=datetime.now(timezone(timedelta(hours=8))).strftime('%Y-%m-%d Asia/Shanghai'),
    checks=[
        'Windows PowerShell 5.1与PowerShell 7：全部本机命令块通过原生语法解析，实际执行Git往返及第23、24、26、32章关键命令。',
        '两种Windows Shell实际运行4个UT、MSVC编译、Windows归档、隔离目录冒烟与pre-commit。',
        '真实Windows Chrome离线检查36章、36张SVG、3张AI图、复制、搜索、进度、增量/完整文件、原文地图与390px布局。',
        '45份累计示例workflow及2份教材验证workflow通过actionlint，章节引用按独立项目解析；未执行ShellCheck。',
        'Linux Runner实际运行Docker例子与UT，真实x86和ARM分别编译、上传及下载制品冒烟；两份清单的测试SHA相同。',
        '接续保护检查通过：不提前加入第24章文件，不覆盖未提交或未知后续修改，不提交、推送或改写练习历史。',
        '独立Windows执行步骤已包含检测、缺项安装、虚拟环境、MSVC初始化、克隆与验收；安装命令块在两种PowerShell中通过语法解析，安装器仍需现场执行。',
    ],
    run=dict(id=args.run_id, url=run['html_url'], conclusion=run['conclusion'], test_sha=run['head_sha'],
             jobs=[dict(name=job['name'], conclusion=job['conclusion'], url=job['html_url']) for job in jobs]),
    windows=windows, browser=browser, artifacts=artifacts,
    limits=[
        '公司电脑的安装、权限、重启、联网与GitHub登录由现场检查；Runner通过不代表已安装公司环境。',
        'Git往返使用隔离本地bare服务器；未替学习者在myprof-ci-02创建PR或完成第24章。',
        '未触发新的compile评论实验、正式msprof流水线或NPU系统测试。',
    ],
)
(ROOT / 'validation/results.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(ROOT / 'data/step-validation.js').write_text('window.CI_STEP_VALIDATION = ' + json.dumps(payload, ensure_ascii=False) + ';\n', encoding='utf-8')
report = ['# Windows版实际验证', '', payload['date'], '',
          '[真实成功运行](%s)，测试提交：`%s`。8个任务全部成功。' % (run['html_url'], run['head_sha']), '',
          '## 实际执行', '']
report += ['- ' + text for text in payload['checks']]
report += ['', '## 原生Windows结果', '']
report += ['- %s %s：解析%d个命令块并完成关键本地操作。' % (item['edition'], item['shell'], item['parsed_blocks']) for item in windows]
report += ['', '## 两份Linux制品', '']
for item in artifacts:
    report += ['- `%s`：%s，来源SHA `%s`，文件SHA256 `%s`。' % (
        item['name'], item['manifest']['arch'], item['manifest']['source_sha'], item['sha256'])]
report += ['', '## 发生过的修正', '',
           '首次运行两种Windows Shell与Windows浏览器通过，静态校验器把章节复用引用误当作教材根目录引用而失败；修正为逐章独立项目解析后，完整运行通过。未放宽或跳过引用校验。', '',
           '## 未覆盖范围', '']
report += ['- ' + text for text in payload['limits']]
report += ['', '结果JSON保留Windows原始测试摘要、浏览器摘要、制品清单与各任务链接。Mac本地可移植测试不计作Windows验证。', '']
(ROOT / 'validation/REPORT.md').write_text('\n'.join(report), encoding='utf-8')
print('Recorded 8 successful jobs, native Desktop/Core shells, Windows browser and two source-matched Linux artifacts')
