#!/usr/bin/env python3
"""Build offline pages and cumulative snapshots only inside this checkout."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
course = json.loads((ROOT / 'tools/course-source.json').read_text(encoding='utf-8'))
programs = {p.name: p.read_text(encoding='utf-8') for p in (ROOT / 'tools/programs').glob('*.py')}
manifest = {}
for lesson in course['lessons']:
    folder = ROOT / 'steps' / ('%02d' % lesson['id'])
    folder.mkdir(parents=True, exist_ok=True)
    for name, body in lesson['files'].items():
        body = programs.get(name, body)
        lesson['files'][name] = body
        out = folder / name
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open('w', encoding='utf-8', newline='\n') as stream:
            stream.write(body)
    if lesson['id'] == 13:
        failure = lesson['files']['.github/workflows/ci.yml'].replace(
            '      - run: echo "previous step succeeded"', '      - run: exit 1')
        assert 'exit 1' in failure
        (folder / 'failure-ci.yml').write_text(failure, encoding='utf-8')
    guide = ['# %02d %s' % (lesson['id'], lesson['title']), '',
             '本章只完成：' + lesson['goal'], '',
             '开始前：' + lesson['before'], '', '完成后：' + lesson['after'], '',
             '本地终端是Windows PowerShell；workflow中的run由远端Linux解释。', '',
             '![本章知识图](../../' + lesson['diagram'] + ')', '', '## 先理解', '', lesson['why'], '']
    for point in lesson['points']:
        guide += ['### ' + point['title'], '', point['text'], '']
    guide += ['## 按顺序做', '']
    for number, step in enumerate(lesson['steps'], 1):
        guide += ['### %d. %s' % (number, step['title']), '']
        if step.get('command'):
            guide += [step['shell_hint'], '', '```powershell', step['command'].rstrip(), '```', '']
        guide += ['%d. %s' % (i, item) for i, item in enumerate(step.get('actions', []), 1)]
        if step.get('url'):
            guide += ['', '页面：' + step['url'], '']
        guide += ['', '预期：' + step['expected'], '']
        if step.get('output'):
            guide += ['输出示意，以实际编号、架构、SHA与耗时为准：', '', '```text', step['output'], '```', '']
        if step.get('error'):
            guide += ['结果不同时：' + step['error'], '']
    guide += ['## 本章验收', '', lesson['check'], '']
    if lesson.get('finish'):
        guide += [lesson['finish'], '']
    guide += ['## 想一想', '', lesson['question'], '', lesson['answer'], '']
    (folder / 'GUIDE.md').write_text('\n'.join(guide), encoding='utf-8')
    manifest[str(lesson['id'])] = {
        name: hashlib.sha256(body.encode()).hexdigest() for name, body in lesson['files'].items()
    }
(ROOT / 'data/course.js').write_text('window.CI_COURSE = ' + json.dumps(course, ensure_ascii=False) + ';\n', encoding='utf-8')
(ROOT / 'tools/course-source.json').write_text(json.dumps(course, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
mapping = json.loads((ROOT / 'data/migration.json').read_text(encoding='utf-8'))
for name, record in mapping.items():
    record['body'] = course['lessons'][31]['files'][name]
    digest = hashlib.sha256(record['body'].encode()).hexdigest()
    record['known_hashes'] = sorted(set(record['known_hashes'] + [digest]))
(ROOT / 'data/migration.json').write_text(json.dumps(mapping, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(ROOT / 'data/step-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
pages = json.loads((ROOT / 'tools/windows-pages.json').read_text(encoding='utf-8'))
(ROOT / 'data/windows.js').write_text('window.CI_WINDOWS = ' + json.dumps(pages, ensure_ascii=False) + ';\n', encoding='utf-8')
index = ['# 全部36章', '', '从第24章继续前，先打开本地index.html的“换电脑后继续”。', '',
         '| 章节 | 本章唯一目标 |', '| --- | --- |']
for lesson in course['lessons']:
    index.append('| [%02d · %s](%02d/GUIDE.md) | %s |' % (lesson['id'], lesson['title'], lesson['id'], lesson['goal']))
(ROOT / 'steps/README.md').write_text('\n'.join(index) + '\n', encoding='utf-8')
print('Built 36 Windows chapters, offline pages, snapshots and manifests')
