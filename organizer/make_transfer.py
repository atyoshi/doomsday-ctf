#!/usr/bin/env python3
"""Create a PRIVATE organizer transfer kit, never a student distribution."""
import hashlib
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    public=ROOT/'release/student-lab.zip'
    if not public.is_file():raise SystemExit('Build genuine release/student-lab.zip first')
    include=[]
    for name in ('README.md','AGENT_SETUP.md','STUDENT_GUIDE.md','VALIDATION.md','.gitignore','requirements-lab.txt','requirements-organizer.txt'):
        include.append(ROOT/name)
    for directory in ('missions','organizer','provisioning','deployment','scripts','tests','tools'):
        for p in (ROOT/directory).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ('.pyc','.env'):
                include.append(p)
    for p in (ROOT/'release').rglob('*'):
        if p.is_file() and p.name not in ('doomsday-organizer-transfer.zip','TRANSFER-SHA256SUMS'):
            include.append(p)
    target=ROOT/'release/doomsday-organizer-transfer.zip'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(set(include)):
            rel=p.relative_to(ROOT)
            if p.is_symlink() or '..' in rel.parts:raise ValueError('Unsafe source path')
            z.write(p,'doomsday-ctf/'+rel.as_posix(),compress_type=zipfile.ZIP_STORED if p.suffix=='.zip' else zipfile.ZIP_DEFLATED)
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    (ROOT/'release/TRANSFER-SHA256SUMS').write_text(digest+'  '+target.name+'\n')
    print(f'PRIVATE organizer transfer kit: {target} ({target.stat().st_size} bytes)\nSHA256 {digest}')


if __name__=='__main__':main()
