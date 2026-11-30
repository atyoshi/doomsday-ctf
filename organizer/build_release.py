#!/usr/bin/env python3
"""Package verified challenge artifacts; never synthesizes a RAM substitute."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE_FILES = {'README.md','agent.py','join_clues.py','check.py','check-config.json','case-memory.raw'}


def capture_entries(path):
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        if len(names)!=len(set(names)):
            raise ValueError('Duplicate archive entries')
        for item in z.infolist():
            p=PurePosixPath(item.filename)
            if p.is_absolute() or '..' in p.parts or (item.external_attr>>16)&0o170000==0o120000:
                raise ValueError('Unsafe archive path')
            if item.filename not in BASE_FILES and not (item.filename.startswith('symbols/linux/') and item.filename.endswith(('.json','.json.xz'))):
                raise ValueError('Unexpected/private capture archive entry: '+item.filename)
        if not BASE_FILES <= set(names):
            raise ValueError('Incomplete player capture ZIP')
        if z.getinfo('case-memory.raw').file_size<=1024*1024:
            raise ValueError('Placeholder capture refused')
        symbols=[n for n in names if n.startswith('symbols/linux/')]
        if not symbols or any(z.getinfo(n).file_size == 0 for n in symbols):
            raise ValueError('Missing/placeholder symbols')
        return {n:z.read(n) for n in names}


def checksum(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def build(capture, output, lotl, binary):
    output.mkdir(parents=True,exist_ok=True)
    admin=output/'admin';admin.mkdir(exist_ok=True)
    entries={'tool-said-so/'+k:v for k,v in capture_entries(capture).items()}
    # Current player handout/starter are authoritative; evidence remains capture-bound.
    primary=ROOT/'missions/tool-said-so'
    for n in ('README.md','agent.py','join_clues.py','check-config.json'):
        entries['tool-said-so/'+n]=(primary/'player'/n).read_bytes()
    entries['tool-said-so/check.py']=(primary/'organizer/check.py').read_bytes()
    lotl_player=ROOT/'missions/borrowed-tools/player'
    for n in ('README.md','check.py','answers.template.json'):
        entries['borrowed-tools/'+n]=(lotl_player/n).read_bytes()
    for n in ('auth.jsonl','process.jsonl','network.jsonl','maintenance.json'):
        entries['borrowed-tools/'+n]=(lotl/n).read_bytes()
    if not binary.is_dir():raise ValueError('Missing built player directory '+str(binary))
    for p in sorted(binary.rglob('*')):
        if not p.is_file() or '__pycache__' in p.parts:continue
        rel=p.relative_to(binary)
        if p.suffix == '.c' or any(s in ('organizer','solution.md','reference_agent.py','private-evidence.json','answers.json') for s in rel.parts):
            continue
        entries['relay-diagnostic/'+rel.as_posix()]=p.read_bytes()
    entries['README.md']=(ROOT/'STUDENT_GUIDE.md').read_bytes()
    entries['STUDENT_GUIDE.md']=entries['README.md']
    entries['START-HERE.md']=(ROOT/'scripts/START-HERE.md').read_bytes()
    entries['start-lab.sh']=(ROOT/'scripts/start-lab.sh').read_bytes()
    entries['lab/simulator.py']=(ROOT/'lab/simulator.py').read_bytes()
    wheels=sorted((ROOT/'downloads/toolchain/wheels').glob('*.whl'))
    if not any(p.name.startswith('volatility3-2.28.2-') for p in wheels) or not any(p.name.startswith('pefile-') for p in wheels):
        raise ValueError('Missing offline Volatility wheelhouse in downloads/toolchain/wheels')
    for wheel in wheels:
        entries['tools/wheels/'+wheel.name]=wheel.read_bytes()
    if not any(n.startswith('relay-diagnostic/') and data.startswith(b'\x7fELF') for n,data in entries.items()):
        raise ValueError('Actual Linux ELF missing')
    hashes={n:hashlib.sha256(data).hexdigest() for n,data in entries.items()}
    entries['SHA256SUMS']=''.join(f'{digest}  {n}\n' for n,digest in sorted(hashes.items())).encode()
    target=output/'student-lab.zip'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for n,data in entries.items():
            info=zipfile.ZipInfo(n)
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=(0o100755 if data.startswith(b'\x7fELF') else 0o100644)<<16
            z.writestr(info,data)
    manifest={'release_id':'dw26-v2','student_archive_sha256':checksum(target),'student_files':hashes,'capture_archive_sha256':checksum(capture),'original_kit_sha256':checksum(ROOT/'the-tool-said-so-organizer.zip') if (ROOT/'the-tool-said-so-organizer.zip').exists() else 'source ZIP not present; see provenance','platform_commit':'9dd8e4d8b869d0811071bdbeaab6a11184438614','volatility_version':'2.28.2','mode':'explicit training simulator by default; real model configurable'}
    (admin/'release-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (output/'SHA256SUMS').write_text(f'{checksum(target)}  student-lab.zip\n')
    print(f'Built {target}: {target.stat().st_size} bytes; {len(hashes)} player files')
    return target


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--capture',type=Path,default=ROOT/'build/tool-said-so-release/the-tool-said-so-player.zip')
    p.add_argument('--output',type=Path,default=ROOT/'release')
    p.add_argument('--lotl',type=Path,default=ROOT/'missions/borrowed-tools/player')
    p.add_argument('--binary',type=Path,default=ROOT/'missions/relay-diagnostic/player')
    args=p.parse_args()
    build(args.capture,args.output,args.lotl,args.binary)


if __name__=='__main__':main()
