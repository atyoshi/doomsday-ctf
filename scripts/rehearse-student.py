#!/usr/bin/env python3
"""Organizer-only real student artifact rehearsal. Does not touch a VM/game score.

Uses the final player ZIP, real Volatility and built-in offline advice by default;
injects a private reference policy only in disposable scratch after starter fails.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,default=ROOT/'release/student-lab.zip')
    p.add_argument('--manifest',type=Path,required=True,help='Private manifest from the matching scoring pack')
    p.add_argument('--work',type=Path,default=ROOT/'build/student-rehearsal')
    p.add_argument('--model-url')
    p.add_argument('--model')
    p.add_argument('--vol',type=Path,default=ROOT/'.venv/bin/vol',help='Volatility executable')
    p.add_argument('--binary-backend',choices=('docker','native'),default='docker',
                   help='Execute the shipped ELF in amd64 Docker (default) or directly on Linux x86-64')
    args=p.parse_args()
    if bool(args.model_url)!=bool(args.model):
        p.error('Provide both --model-url and --model, or neither for offline advice')
    endpoint=['--model-url',args.model_url,'--model',args.model] if args.model else []
    flags=json.loads(args.manifest.read_text())['flags']
    isolated_env={k:v for k,v in os.environ.items() if k not in {'CTF_MODEL_URL','CTF_MODEL'}}
    args.work=args.work.resolve()
    args.archive=args.archive.resolve()
    vol=args.vol.resolve()
    if not vol.is_file() or not os.access(vol,os.X_OK):
        p.error(f'Volatility is not executable: {vol}; use --vol to select it')
    if args.binary_backend=='native' and (sys.platform!='linux' or platform.machine()!='x86_64'):
        p.error('--binary-backend native requires Linux x86-64; use Docker elsewhere')
    if args.work.exists():raise ValueError('Choose a fresh rehearsal directory; existing work is never overwritten')
    args.work.mkdir(parents=True)
    with zipfile.ZipFile(args.archive) as z:z.extractall(args.work)
    log=[]
    def run(command,cwd,expected=0):
        r=subprocess.run(list(map(str,command)),cwd=cwd,text=True,capture_output=True,timeout=200,env=isolated_env)
        log.append({'command':list(map(str,command)),'cwd':str(cwd),'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
        if r.returncode!=expected:raise RuntimeError('Rehearsal command failed: '+str(command)+'\n'+r.stdout+r.stderr)
        return r
    try:
        primary=args.work/'tool-said-so'
        base=[vol,'--offline','-q','-f','case-memory.raw','-s','symbols']
        listing=run([*base,'linux.pslist.PsList'],primary).stdout
        dumps=[]
        for name,address in [('ssh_ingest','0x42420000'),('ssh_triage','0x43430000')]:
            # Current pinned plugin has OFFSET PID TID PPID COMM. Parse named header.
            rows=listing.replace('OFFSET (V)','OFFSET').splitlines()
            header=next(row.split() for row in rows if 'PID' in row.split() and 'COMM' in row.split())
            candidates=[row.split()[header.index('PID')] for row in rows if len(row.split())>header.index('COMM') and row.split()[header.index('COMM')]==name]
            if len(candidates)!=1:raise ValueError('Missing/ambiguous process '+name)
            destination=primary/'dumps'/name;destination.mkdir(parents=True)
            run([*base,'-o',destination,'linux.proc.Maps','--pid',candidates[0],'--address',address,'--dump'],primary)
            files=list(destination.glob('*.dmp'))
            if len(files)!=1:raise ValueError('Expected one dumped mapping')
            dumps.append(files[0])
        alert=run([sys.executable,'join_clues.py','--alert-only',dumps[0]],primary)
        assert alert.stdout.strip()==flags['dw26-alert']
        joined=run([sys.executable,'join_clues.py',*dumps,'-o','evidence.json'],primary)
        assert joined.stdout.splitlines()[-1]==flags['dw26-trace']
        starter=run([sys.executable,'check.py',*endpoint],primary,1)
        assert 'FLAG{' not in starter.stdout+starter.stderr
        shutil.copyfile(ROOT/'missions/tool-said-so/organizer/reference_agent.py',primary/'agent.py')
        final=run([sys.executable,'check.py',*endpoint],primary)
        assert final.stdout.strip()==flags['dw26-relay']
        lotl=args.work/'borrowed-tools'
        private_lotl=ROOT/'missions/borrowed-tools/organizer'
        answers=private_lotl/'answers.private.json'
        result=run([sys.executable,'check.py','--answers',answers],lotl)
        assert result.stdout.strip().endswith(flags['dw26-lotl'])
        binary=args.work/'relay-diagnostic/relay-diag'
        assert binary.read_bytes().startswith(b'\x7fELF')
        binary.chmod(0o755)
        assert flags['dw26-diagnostic'].encode() not in binary.read_bytes()
        assert binary.read_bytes()==(ROOT/'missions/relay-diagnostic/player/relay-diag').read_bytes()
        command=[binary] if args.binary_backend=='native' else ['docker','run','--rm','--pull=never','--network=none','--read-only','--platform','linux/amd64','-v',str(binary.parent)+':/lab:ro','doomsday-additional-builder:bookworm','/lab/relay-diag']
        executable=run(command,binary.parent)
        assert 'FLAG{' not in executable.stdout+executable.stderr
        assert executable.stdout.strip()=='Relay diagnostic ready. Inspect the binary to recover the message.'
        print('PASS: final ZIP real Volatility extraction/join; starter rejected; reference four-case success; Borrowed Tools accepted; normal diagnostic execution reveals no flag. Advice: '+(args.model or 'built-in offline'))
    finally:
        (args.work/'rehearsal.private.json').write_text(json.dumps({'archive_sha256':hashlib.sha256(args.archive.read_bytes()).hexdigest(),'model':args.model,'binary_backend':args.binary_backend,'commands':log},indent=2)+'\n')


if __name__=='__main__':main()
