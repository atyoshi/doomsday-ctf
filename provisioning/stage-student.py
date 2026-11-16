#!/usr/bin/env python3
"""Stage a trusted, hash-verified student-only ZIP; never reset existing work."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import pwd
import shutil
import stat
import tempfile
import zipfile
from guest_setup import verify_digest, prerequisites

ROOTS = {'tool-said-so', 'borrowed-tools', 'relay-diagnostic', 'STUDENT_GUIDE.md',
         'README.md', 'SHA256SUMS', 'lab'}
FORBIDDEN = {'organizer', 'admin', '.git', '.hermes', '.env', 'reference_agent.py',
             'flags.private.json', 'private-manifest.json', 'solution.md', 'solutions',
             'expected-answers.json'}


def inspect_archive(archive):
    with zipfile.ZipFile(archive) as z:
        names = set()
        for item in z.infolist():
            path = PurePosixPath(item.filename)
            if (path.is_absolute() or '..' in path.parts or not path.parts
                    or '\\' in item.filename or path.parts[0] not in ROOTS
                    or any(p in FORBIDDEN for p in path.parts)
                    or stat.S_ISLNK(item.external_attr >> 16)
                    or str(path) in names):
                raise ValueError('Student ZIP contains unsafe, duplicate, or non-public path')
            names.add(str(path))
        if 'STUDENT_GUIDE.md' not in names or not any(n.startswith('tool-said-so/') for n in names):
            raise ValueError('Expected flat student-lab.zip with STUDENT_GUIDE.md and mission roots')


def stage(archive, digest, sources, workspace):
    verify_digest(archive, digest)
    inspect_archive(archive)
    source = sources / digest
    marker = workspace / '.doomsday-release.json'
    if workspace.is_symlink() or sources.is_symlink() or source.is_symlink():
        raise ValueError('Refusing symlink staging targets')
    if workspace.exists():
        if not marker.is_file() or json.loads(marker.read_text()).get('sha256') != digest:
            raise ValueError('Existing workspace is unrelated or a different release; manual backup/reset required')
        return False  # Never overwrite student edits, even on a repeated apply.
    sources.mkdir(parents=True, exist_ok=True)
    if not source.exists():
        with tempfile.TemporaryDirectory(prefix='.stage-', dir=sources) as tmp:
            unpacked = Path(tmp) / 'public'
            unpacked.mkdir()
            with zipfile.ZipFile(archive) as z:
                z.extractall(unpacked)
                for item in z.infolist():
                    if not item.is_dir():
                        target = unpacked / item.filename
                        target.chmod(0o555 if (item.external_attr >> 16) & 0o111 else 0o444)
            for directory in sorted(unpacked.rglob('*'), reverse=True):
                if directory.is_dir():
                    directory.chmod(0o755)
            unpacked.rename(source)
    workspace.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.workspace-', dir=workspace.parent) as tmp:
        pending = Path(tmp) / 'doomsday'
        shutil.copytree(source, pending)
        for p in pending.rglob('*'):
            if p.is_file():
                p.chmod(p.stat().st_mode | 0o200)
        (pending / '.doomsday-release.json').write_text(json.dumps({'sha256': digest}) + '\n')
        pending.rename(workspace)
    return True


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive', type=Path, required=True)
    p.add_argument('--sha256', required=True, help='approved release SHA256 from organizer manifest')
    p.add_argument('--apply', action='store_true')
    args = p.parse_args()
    verify_digest(args.archive, args.sha256)
    inspect_archive(args.archive)
    if not args.apply:
        print('STUDENT_ARCHIVE_VERIFIED: no writes; --apply stages public sources and an unsolved workspace.')
        return
    if os.geteuid() != 0 or not all(prerequisites().values()):
        raise ValueError('--apply requires root in the Debian 12 amd64 desktop guest')
    student = pwd.getpwnam('student')
    if student.pw_dir != '/home/student':
        raise ValueError('Expected ordinary student account with home /home/student')
    workspace = Path('/home/student/doomsday')
    changed = stage(args.archive, args.sha256, Path('/opt/doomsday/sources'), workspace)
    if changed:
        for item in [workspace, *workspace.rglob('*')]:
            os.chown(item, student.pw_uid, student.pw_gid)
    print('STUDENT_WORKSPACE_STAGED' if changed else 'STUDENT_WORKSPACE_UNCHANGED: student edits preserved')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as exc:
        print(f'STAGING_FAILED: {exc}', file=__import__('sys').stderr)
        raise SystemExit(1)
