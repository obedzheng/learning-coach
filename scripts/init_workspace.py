#!/usr/bin/env python3
"""Initialize private course notes, never replacing existing files."""
import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / 'assets' / 'templates'


def check_path(path):
    for part in (*reversed(path.parents), path):
        if part.is_symlink():
            # macOS exposes these system directories via /private.
            if (sys.platform == 'darwin' and part != path and str(part) in ('/tmp', '/var')
                    and part.resolve() == Path('/private') / part.name):
                continue
            raise ValueError(f'拒绝符号链接: {part}')
        if part != path and part.exists() and not part.is_dir():
            raise ValueError(f'父路径不是目录: {part}')


def initialize(args):
    topic, local = args.topic, args.local
    if not topic.strip() or not topic.isprintable():
        raise ValueError('主题必须为非空单行文本')
    if any(not re.fullmatch(r'[\w.-]+(?: [\w.-]+)*', p) or p.endswith('.')
           or p.casefold() in ('.git', '.gitignore', 'agents.md') for p in local.split('/')):
        raise ValueError('请指定安全的相对目录')
    raw = args.PROJECT
    project = Path(raw).expanduser()
    if (not raw.isprintable() or not raw.strip() or not project.name
            or any(p.casefold() == '.git' for p in project.parts)):
        raise ValueError('请明确指定单个课程项目目录')
    # Permit a sibling project from the documented invocation, not arbitrary traversal.
    if '..' in project.parts and (project.is_absolute() or project.parts[0] != '..'
                                  or project.parts.count('..') != 1 or len(project.parts) < 2):
        raise ValueError('仅允许使用一个上级目录前缀')
    project = project.absolute()
    check_path(project)
    project = project.resolve()
    private = project / local
    check_path(private)
    for directory in (project, private):
        if (directory == Path.home().resolve() or directory.parent == Path(directory.anchor)
                or directory == Path('/private/tmp') or directory == ROOT
                or ROOT in directory.parents or directory in ROOT.parents
                or (directory.exists() and not directory.is_dir())):
            raise ValueError(f'拒绝危险目录: {directory}')

    source = TEMPLATES / 'local'
    check_path(source)
    notes = sorted(source.glob('*.md'))
    if not notes:
        raise ValueError(f'缺少笔记模板: {source}')
    pending = {}
    for template in [TEMPLATES / 'entry.md', *notes]:
        check_path(template)
        if not template.is_file():
            raise ValueError(f'无效模板: {template}')
        entry = template.parent == TEMPLATES
        dest = project / 'AGENTS.md' if entry else private / template.name
        check_path(dest)
        if dest.exists():
            if not dest.is_file():
                raise ValueError(f'目标不是普通文件: {dest}')
            continue
        text = template.read_text(encoding='utf-8')
        if entry:
            text = text.replace('{{local}}', local)
        pending[dest] = text.replace('{{topic}}', topic)

    ignore = project / '.gitignore'
    check_path(ignore)
    if ignore.exists() and (not ignore.is_file() or ignore.stat().st_nlink != 1):
        raise ValueError('忽略文件必须是独立普通文件')
    old = ignore.read_bytes() if ignore.exists() else b''
    rule = f'/{local}/'.encode()
    if rule not in old.splitlines():
        print(f'append {ignore}: /{local}/')
        if not args.dry_run:
            project.mkdir(parents=True, exist_ok=True)
            with ignore.open('ab') as stream:
                prefix = b'\n' if old and not old.endswith(b'\n') else b''
                stream.write(prefix + rule + b'\n')
    for dest, text in pending.items():
        print(f'create {dest}')
        if not args.dry_run:
            dest.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with dest.open('x', encoding='utf-8') as stream:
                stream.write(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('PROJECT')
    parser.add_argument('--topic', default='待确认')
    parser.add_argument('--local', default='local')
    parser.add_argument('--dry-run', action='store_true')
    try:
        initialize(parser.parse_args())
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
