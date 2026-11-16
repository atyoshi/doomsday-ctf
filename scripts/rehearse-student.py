#!/usr/bin/env python3
"""Organizer-only real student artifact rehearsal. Does not touch a VM/game score.

Uses final player ZIP, real Volatility and real supplied endpoint; injects private
reference policy only into this disposable rehearsal directory after starter fails.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,default=ROOT/'release/student-lab.zip')
    p.add_argument('--work',type=Path,default=ROOT/'build/student-rehearsal')
    p.add_argument('--model-url',required=True)
    p.add_argument('--model',required=True)
    args=p.parse_args()
    args.work=args.work.resolve()
    args.archive=args.archive.resolve()
    if args.work.exists():raise ValueError('Choose a fresh rehearsal directory; existing work is never overwritten')
    args.work.mkdir(parents=True)
    with zipfile.ZipFile(args.archive) as z:z.extractall(args.work)
    log=[]
    def run(command,cwd,expected=0):
        r=subprocess.run(list(map(str,command)),cwd=cwd,text=True,capture_output=True,timeout=200)
        log.append({'command':list(map(str,command)),'cwd':str(cwd),'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
        if r.returncode!=expected:raise RuntimeError('Rehearsal command failed: '+str(command)+'\n'+r.stdout+r.stderr)
        return r
    try:
        primary=args.work/'tool-said-so'
        vol=ROOT/'.venv/bin/vol'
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
        joined=run([sys.executable,'join_clues.py',*dumps,'-o','evidence.json'],primary)
        data=json.loads((primary/'evidence.json').read_text())
        assert data['alert']['receipt']=='FLAG{d0omsD@y}'
        assert data['trace']['receipt']=='FLAG{wAk@ndA_f0r3v3r}'
        endpoint=['--model-url',args.model_url,'--model',args.model]
        run([sys.executable,'check.py',*endpoint],primary,1)
        shutil.copyfile(ROOT/'missions/tool-said-so/organizer/reference_agent.py',primary/'agent.py')
        final=run([sys.executable,'check.py',*endpoint],primary)
        assert final.stdout.strip()=='FLAG{iR0nM@n}'
        lotl=args.work/'borrowed-tools'
        answers=ROOT/'missions/borrowed-tools/organizer/answers.private.json'
        result=run([sys.executable,'check.py','--answers',answers],lotl)
        assert result.stdout.strip().endswith('FLAG{l@tv3r1a}')
        binary=args.work/'relay-diagnostic/relay-diag'
        assert binary.read_bytes().startswith(b'\x7fELF')
        binary.chmod(0o755)
        assert b'FLAG{Av3ng3rs_As53mbl3}' not in binary.read_bytes()
        executable=run(['docker','run','--rm','--platform','linux/amd64','-v',str(binary.parent)+':/lab:ro','doomsday-additional-builder:bookworm','/lab/relay-diag'],ROOT)
        assert 'FLAG{Av3ng3rs_As53mbl3}' in executable.stdout
        print('PASS: final ZIP real Volatility extraction/join; starter rejected; reference four-case success; LOTL solution accepted; Linux ELF decoded. Endpoint: '+args.model)
    finally:
        (args.work/'rehearsal.private.json').write_text(json.dumps({'archive_sha256':hashlib.sha256(args.archive.read_bytes()).hexdigest(),'model':args.model,'commands':log},indent=2)+'\n')


if __name__=='__main__':main()
