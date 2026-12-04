"""Create experiment notes and immutable file manifests; Python 3.10+, stdlib only."""
import argparse
import hashlib
import importlib.metadata
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path


def under(root, value):
    path = (root / value).resolve()
    path.relative_to(root)
    return path


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def writable(root, path):
    path.relative_to(root)
    if path == root or (root / 'data' / 'raw').resolve() in (path, *path.parents):
        raise ValueError('Output must be inside the project and outside data/raw')


def write_new(root, path, content):
    writable(root, path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(content)


def initialize(root):
    created = []
    for name in ('data/raw', 'data/processed', 'scripts', 'results', 'tasks', 'logs'):
        path = under(root, name)
        if not path.exists():
            path.mkdir(parents=True)
            created.append(name + '/')
    notes = {
        'HANDOVER.md': '# 实验交接\n\n当前阶段：待登记\n\n已完成与产物：待登记\n\n冻结输入/口径：待登记\n\n下一步：待登记\n',
        'METHODS.md': '# 方法与环境\n\n记录实际解释器、包版本、分析集、独立实验单位、方法、种子与复跑命令。\n',
        'lessons.md': '# 经验与纠错\n\n按日期追加：问题 / 原因 / 如何避免；无新问题无需追加。\n',
    }
    for name, content in notes.items():
        path = under(root, 'tasks/' + name)
        if not path.exists():
            write_new(root, path, content)
            created.append(path.relative_to(root).as_posix())
    return {'created': created, 'existing_files': 'preserved'}


def file_entry(root, path):
    return {'path': path.relative_to(root).as_posix(), 'bytes': path.stat().st_size,
            'sha256': sha256(path)}


def record(root, out, inputs, outputs, seeds, packages, command, elapsed=None):
    writable(root, out)
    paths = [under(root, name) for name in inputs + outputs]
    if out in paths:
        raise ValueError('Manifest cannot include itself')
    if out.exists():
        raise FileExistsError('Use a new manifest path; existing evidence is immutable')
    versions = {}
    for name in packages:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    payload = {
        'schema_version': 1,
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'python_version': platform.python_version(),
        'platform': platform.system(),
        'packages': versions, 'seeds': seeds, 'command': command,
        'elapsed_seconds': elapsed,
        'inputs': [file_entry(root, under(root, n)) for n in inputs],
        'outputs': [file_entry(root, under(root, n)) for n in outputs],
    }
    write_new(root, out, json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
    return {'manifest': out.relative_to(root).as_posix(),
            'inputs': len(inputs), 'outputs': len(outputs)}


def verify(root, manifest):
    payload = json.loads(manifest.read_text(encoding='utf-8-sig'))
    if payload.get('schema_version') != 1:
        raise ValueError('Unsupported manifest schema')
    entries = payload['inputs'] + payload['outputs']
    if not entries:
        raise ValueError('Empty manifest has no evidence to verify')
    failures = []
    for entry in entries:
        path = under(root, entry['path'])
        if not path.is_file():
            failures.append({'path': entry['path'], 'reason': 'missing'})
        elif path.stat().st_size != entry['bytes'] or sha256(path) != entry['sha256']:
            failures.append({'path': entry['path'], 'reason': 'changed'})
    return {'ok': not failures, 'checked': len(entries), 'failures': failures}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='action', required=True)
    init = sub.add_parser('init', help='Create missing directories and notes only')
    init.add_argument('--root', type=Path, required=True)
    rec = sub.add_parser('record', help='Record completed run; never executes --command')
    rec.add_argument('--root', type=Path, required=True)
    rec.add_argument('--out', required=True)
    rec.add_argument('--input', action='append', required=True)
    rec.add_argument('--output', action='append', default=[])
    rec.add_argument('--seed', type=int, action='append', default=[])
    rec.add_argument('--package', action='append', default=[])
    rec.add_argument('--command', required=True)
    rec.add_argument('--elapsed-seconds', type=float)
    check = sub.add_parser('verify', help='Read-only hash verification')
    check.add_argument('--root', type=Path, required=True)
    check.add_argument('--manifest', required=True)
    args = ap.parse_args()
    root = args.root.resolve()
    try:
        if args.action == 'init':
            result = initialize(root)
        elif args.action == 'record':
            if args.elapsed_seconds is not None and args.elapsed_seconds < 0:
                raise ValueError('Elapsed seconds must be non-negative')
            result = record(root, under(root, args.out), args.input, args.output,
                            args.seed, args.package, args.command, args.elapsed_seconds)
        else:
            result = verify(root, under(root, args.manifest))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get('ok', True) else 1
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
