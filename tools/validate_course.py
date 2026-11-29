"""Static checks for the complete offline course and cumulative workflows."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def validate(actionlint=None):
    course = json.loads((ROOT / 'data/course.js').read_text(encoding='utf-8')[len('window.CI_COURSE = '):].rstrip(';\n'))
    manifest = json.loads((ROOT / 'data/step-manifest.json').read_text(encoding='utf-8'))
    assert len(course['lessons']) == 36 and course['resume_chapter'] == 24
    previous = {}
    workflows = []
    for lesson in course['lessons']:
        n = lesson['id']
        assert lesson['goal'] and lesson['check'] and 1 <= len(lesson['points']) <= 3
        assert lesson['changed'] == [name for name, body in lesson['files'].items() if previous.get(name) != body]
        previous = lesson['files']
        for name, body in lesson['files'].items():
            file = ROOT / 'steps' / ('%02d' % n) / name
            assert file.read_text(encoding='utf-8') == body, (n, name)
            assert hashlib.sha256(body.encode()).hexdigest() == manifest[str(n)][name]
            if name.endswith('.py'):
                compile(body, str(file), 'exec')
            if name.startswith('.github/workflows/'):
                wf = yaml.load(body, Loader=yaml.BaseLoader)
                assert 'jobs' in wf and 'on' in wf
                assert '${{ github.sha }}' in body or '${{ inputs.source_sha }}' in body or n < 24 or name.endswith('comment.yml')
                workflows.append(file)
        assert (ROOT / lesson['diagram']).is_file()
        for step in lesson['steps']:
            assert step['expected']
            if step.get('command'):
                assert step['shell_hint'].startswith('本机')
                assert '/Users/' not in step['command']
                assert 'mkdir -p' not in step['command'] and '\nsource ' not in step['command']
    workflows.append(ROOT / 'steps/13/failure-ci.yml')
    if actionlint:
        # Each chapter is a standalone future repository. Resolve its local
        # workflow_call references against that chapter, not this textbook root.
        with tempfile.TemporaryDirectory(prefix='course-actionlint-') as directory:
            for lesson in course['lessons']:
                source = ROOT / 'steps' / ('%02d' % lesson['id'])
                if not (source / '.github/workflows').exists():
                    continue
                project = Path(directory) / ('%02d' % lesson['id'])
                shutil.copytree(source / '.github', project / '.github')
                subprocess.run(['git', 'init', '-q', '-b', 'main', str(project)], check=True)
                files = sorted((project / '.github/workflows').glob('*.yml'))
                if lesson['id'] == 13:
                    shutil.copyfile(source / 'failure-ci.yml', project / 'failure-ci.yml')
                    files.append(project / 'failure-ci.yml')
                subprocess.run([str(actionlint.resolve()), '-shellcheck=', *map(str, files)], cwd=project, check=True)
        subprocess.run([str(actionlint.resolve()), '-shellcheck=', *map(str, (ROOT / '.github/workflows').glob('*.yml'))], cwd=ROOT, check=True)
    reference = json.loads((ROOT / 'data/reference.js').read_text(encoding='utf-8')[len('window.CI_REFERENCE = '):].rstrip(';\n'))
    for source in reference['sources']:
        assert source['text']
        for block in source['blocks']:
            assert all(1 <= number <= 36 for number in block['lessons'])
    for relative in ['WINDOWS_SETUP_FOR_CODEX.md', 'WINDOWS_EXECUTION_STEPS.md', 'README.md', 'data/windows.js', 'requirements.txt']:
        assert (ROOT / relative).is_file()
    for file in [ROOT / 'data/course.js', ROOT / 'assets/app.js', ROOT / 'data/windows.js']:
        text = file.read_text(encoding='utf-8')
        assert '/Users/' not in text and 'Orion-code22/msprof-ci-02' not in text
    print('PASS: 36 cumulative chapters, %d workflow files, portable programs and offline references' % len(workflows))
    return len(workflows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--actionlint', type=Path)
    args = parser.parse_args()
    validate(args.actionlint)
