#!/usr/bin/env python3
"""Advisory assignments and local file snapshots; never modifies a checkout."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe_relative(value):
    if not isinstance(value, str) or not value or '\\' in value:
        raise ValueError('invalid path')
    p = PurePosixPath(value)
    if p.is_absolute() or any(x in ('.', '..', '.git') for x in value.split('/')) or '//' in value:
        raise ValueError('unsafe path: ' + value)
    return p


def safe_file(root, rel):
    p = root
    for part in safe_relative(rel).parts:
        p = p / part
        if p.is_symlink():
            raise ValueError('symlink rejected: ' + rel)
    if not p.is_file():
        raise ValueError('not a regular file: ' + rel)
    return p


def destination(path, root):
    root = root.resolve()
    p = Path(path).absolute()
    if p.exists() or p.is_symlink():
        raise ValueError('destination must be new')
    parent = p.parent.resolve(strict=True)
    resolved = parent / p.name
    if resolved == root or root in resolved.parents:
        raise ValueError('destination must be outside checkout')
    probe = subprocess.run(['git', '-C', str(parent), 'rev-parse', '--is-inside-work-tree'], capture_output=True, text=True)
    if probe.returncode == 0 and probe.stdout.strip() == 'true':
        raise ValueError('destination must be outside any checkout')
    return resolved


def repo_root(path):
    output = subprocess.check_output(['git', '-C', path, 'rev-parse', '--show-toplevel'], text=True)
    return Path(output.strip()).resolve()


def snapshot(root):
    raw = subprocess.check_output(['git', '-C', str(root), 'ls-files', '-z'])
    entries, skipped = [], []
    for path in raw.decode('utf-8').split('\0'):
        if not path:
            continue
        p = root / path
        if not p.exists() and not p.is_symlink():
            skipped.append({'path': path, 'reason': 'missing from working tree'})
            continue
        data = safe_file(root, path).read_bytes()
        entries.append((path, data))
    return entries, skipped


def checkpoint(root, dest, create=False):
    out = destination(dest, root)
    entries, skipped = snapshot(root)
    manifest = {'version': 1, 'source_commit': subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip(), 'files': [{'path': p, 'sha256': digest(d), 'size': len(d)} for p, d in entries], 'skipped': skipped, 'excludes': ['untracked files', 'Git metadata', 'deleted tracked files', 'file permissions and symlinks']}
    if create:
        out.mkdir(mode=0o700)
        for p, data in entries:
            target = out / 'files' / Path(p)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        (out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


def restore(root, checkpoint_dir, dest, apply=False):
    out = destination(dest, root)
    source = Path(checkpoint_dir).resolve(strict=True)
    if source == root or root in source.parents:
        raise ValueError('checkpoint must be outside checkout')
    manifest_path = safe_file(source, 'manifest.json')
    manifest = json.loads(manifest_path.read_text())
    if manifest.get('version') != 1 or not isinstance(manifest.get('files'), list):
        raise ValueError('invalid manifest')
    paths, entries = set(), []
    for item in manifest['files']:
        path = item['path']
        safe_relative(path)
        if path in paths:
            raise ValueError('duplicate path')
        paths.add(path)
        data = safe_file(source, 'files/' + path).read_bytes()
        if digest(data) != item['sha256'] or len(data) != item['size']:
            raise ValueError('integrity mismatch: ' + path)
        entries.append((path, data))
    if apply:
        out.mkdir(mode=0o700)
        for p, data in entries:
            target = out / Path(p)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    return {'files': len(entries), 'destination': str(out), 'verified': True, 'source_commit': manifest.get('source_commit'), 'mode': 'sandbox restore' if apply else 'preview'}


def coordination(assignments):
    tasks = assignments.get('tasks', [])
    issues = []
    ids = [t['id'] for t in tasks]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate task id')
    for task in tasks:
        for path in task.get('paths', []):
            safe_relative(path)
        for dep in task.get('depends_on', []):
            if dep not in ids or dep == task['id']:
                issues.append({'type': 'invalid_dependency', 'task': task['id'], 'dependency': dep})
    def reaches(start, target, visited):
        if start in visited:
            return False
        visited.add(start)
        current = next((x for x in tasks if x['id'] == start), {})
        return any(x == target or reaches(x, target, visited) for x in current.get('depends_on', []) if x in ids)
    for t in tasks:
        if reaches(t['id'], t['id'], set()):
            issues.append({'type': 'dependency_cycle', 'task': t['id']})
    for i, a in enumerate(tasks):
        for b in tasks[i+1:]:
            if a.get('worktree') and a.get('worktree') == b.get('worktree'):
                issues.append({'type': 'shared_worktree', 'tasks': [a['id'], b['id']]})
            for x in a.get('paths', []):
                for y in b.get('paths', []):
                    if x == y or x.startswith(y.rstrip('/') + '/') or y.startswith(x.rstrip('/') + '/'):
                        issues.append({'type': 'path_overlap', 'tasks': [a['id'], b['id']], 'paths': [x, y], 'ordered': reaches(a['id'], b['id'], set()) or reaches(b['id'], a['id'], set())})
    return {'advisory_only': True, 'issues': issues, 'note': 'No locks acquired; confirm live worktree state and native Plan before parallel execution.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    c = sub.add_parser('coordination'); c.add_argument('manifest')
    c = sub.add_parser('checkpoint'); c.add_argument('--repo', default='.'); c.add_argument('--destination', required=True); c.add_argument('--create', action='store_true')
    c = sub.add_parser('restore'); c.add_argument('--repo', default='.'); c.add_argument('--checkpoint', required=True); c.add_argument('--destination', required=True); c.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'coordination':
            result = coordination(json.loads(Path(args.manifest).read_text()))
        elif args.command == 'checkpoint':
            result = checkpoint(repo_root(args.repo), args.destination, args.create)
        else:
            result = restore(repo_root(args.repo), args.checkpoint, args.destination, args.apply)
        print(json.dumps(result, indent=2))
    except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        print('Error:', exc, file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    sys.exit(main())
