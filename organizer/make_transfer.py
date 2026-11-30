#!/usr/bin/env python3
"""Build a private Kali organizer handoff from separately staged release assets."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tempfile
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
README = '''# Doomsday CTF — organizer only

The outer ZIP contains private answers. Do not distribute it to students.

1. Copy only `01-Student-Lab/student-lab.zip` to the provided Kali x86-64 desktop and extract it into any writable folder. The student runs `bash start-lab.sh` from the extracted folder containing the script; offline Volatility and the local deterministic simulator are included. Open the **Ghidra already installed on Kali** from the applications menu. No Java, Ghidra installer, model download, API key, or instructor grading is needed.
2. `02-CTF-RPG-Imports/` contains the private theme and content imports and flag manifest. All five challenges award points automatically after flag submission. Use a fresh/backed-up CTF-RPG instance; imports may replace content. Flag recovery itself is offline. There are 350 points across five checkpoints.
3. `03-Challenge-Files/` contains the challenge files and private solutions for review. Keep this directory away from student accounts.

The organizer's Kali desktop and Ghidra GUI are not certified by building this archive. An offline classroom checker is not tamper-resistant; students may use their approved tools to solve the evidence.
'''


def validate_member(info):
    path = PurePosixPath(info.filename)
    if (not path.parts or path.is_absolute() or '..' in path.parts or '\\' in info.filename
            or stat.S_ISLNK(info.external_attr >> 16)):
        raise ValueError(f'unsafe archive member: {info.filename}')
    return path


def verify_student_archive(path, flags):
    tokens = [flag.encode('ascii') for flag in flags]
    overlap = max(map(len, tokens), default=1) - 1
    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError('duplicate student archive members')
        hashes = dict(line.split(None, 1)[::-1] for line in
                      archive.read('SHA256SUMS').decode('ascii').splitlines())
        if set(hashes) != set(names) - {'SHA256SUMS'}:
            raise ValueError('student checksum manifest does not cover the exact archive')
        for info in archive.infolist():
            name = info.filename
            rel = validate_member(info)
            if ('organizer' in rel.parts or rel.name in {'solution.md', 'reference_agent.py', 'grade.py'}
                    or rel.name.endswith('.private.json')):
                raise ValueError(f'private student archive member: {name}')
            if rel.parts[0] == 'tools' and not (len(rel.parts) == 3 and rel.parts[1] == 'wheels'
                                                and rel.suffix == '.whl'):
                raise ValueError(f'unexpected bundled tool: {name}')
            if name == 'SHA256SUMS':
                continue
            last = b''
            digest = hashlib.sha256()
            with archive.open(info) as member:
                for block in iter(lambda: member.read(1 << 20), b''):
                    data = last + block
                    if any(token in data for token in tokens):
                        raise ValueError(f'plaintext scoring flag in student archive member: {name}')
                    last = data[-overlap:] if overlap else b''
                    digest.update(block)
            if hashes[name] != digest.hexdigest():
                raise ValueError(f'student checksum mismatch: {name}')


def checksum(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build(stage, target):
    student = stage / 'student-lab.zip'
    platform = stage / 'platform'
    manifest = json.loads((platform / 'private-manifest.json').read_text())
    flags = list(manifest['flags'].values())
    if len(set(flags)) != 5 or manifest['maximum_points'] != 350:
        raise ValueError('expected five distinct flags and 350 points')
    verify_student_archive(student, flags)
    student_digest = checksum(student)
    for name, root in (('doom-content.zip', 'content.yaml'), ('doom-theme.zip', 'theme.yaml')):
        with ZipFile(platform / name) as pack:
            if root not in pack.namelist() or pack.testzip() is not None:
                raise ValueError(f'invalid platform archive: {name}')
            for info in pack.infolist():
                validate_member(info)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise FileExistsError(f'will not overwrite {target}')
    with tempfile.TemporaryDirectory(dir=target.parent, prefix='.organizer-') as scratch:
        candidate = Path(scratch) / target.name
        with ZipFile(candidate, 'x', ZIP_DEFLATED, compresslevel=6) as archive:
            archive.writestr('READ-ME-FIRST-PRIVATE.md', README)
            archive.write(student, '01-Student-Lab/student-lab.zip', compress_type=ZIP_STORED)
            archive.writestr('01-Student-Lab/SHA256SUMS', f'{student_digest}  student-lab.zip\n')
            for name in ('doom-content.zip', 'doom-theme.zip', 'challenges.yaml', 'private-manifest.json'):
                archive.write(platform / name, f'02-CTF-RPG-Imports/{name}')
            files = [ROOT / name for name in ('STUDENT_GUIDE.md', 'scripts/START-HERE.md',
                                              'scripts/start-lab.sh', 'lab/simulator.py')]
            for directory in ('borrowed-tools', 'relay-diagnostic', 'tool-said-so'):
                files.extend(p for p in (ROOT / 'missions' / directory).rglob('*')
                             if p.is_file() and not any(part.startswith('.') or part == '__pycache__'
                                                       for part in p.relative_to(ROOT).parts)
                             and p.suffix not in {'.pyc', '.zip', '.raw', '.env'})
            for file in sorted(files):
                if file.is_symlink():
                    raise ValueError(f'unexpected symbolic link: {file}')
                archive.write(file, '03-Challenge-Files/' + file.relative_to(ROOT).as_posix())
        with ZipFile(candidate) as archive:
            if archive.testzip() is not None:
                raise ValueError('outer archive CRC failed')
            with archive.open('01-Student-Lab/student-lab.zip') as packed:
                packed_digest = hashlib.sha256()
                for block in iter(lambda: packed.read(1 << 20), b''):
                    packed_digest.update(block)
                if packed_digest.hexdigest() != student_digest:
                    raise ValueError('embedded student archive hash mismatch')
        digest = checksum(candidate)
        candidate.chmod(0o600)
        os.link(candidate, target)
    target.with_name(target.name + '.sha256').write_text(f'{digest}  {target.name}\n')
    print(f'PRIVATE organizer package: {target}\nSHA256 {digest}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    build(args.stage, args.output)


if __name__ == '__main__':
    main()
