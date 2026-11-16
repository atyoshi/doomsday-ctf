#!/usr/bin/env python3
"""Organizer finalizer: import real adventure, create game player, stage clean workspace.

Default is read-only. Run only inside an already provisioned Debian desktop.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import secrets
import subprocess
import sys
from guest_setup import prerequisites

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--dry-run',action='store_true')
    mode.add_argument('--apply',action='store_true')
    p.add_argument('--release',type=Path,default=ROOT/'release')
    p.add_argument('--port',type=int,default=3000)
    args=p.parse_args()
    if not 1024<=args.port<=65535:p.error('port must be 1024..65535')
    if not args.apply:
        print('NO WRITES. --apply imports five real challenges into the fresh game, creates the game student account, and stages only the verified student ZIP. Run bootstrap-guest.sh --apply first.')
        return
    if os.geteuid()!=0 or not all(prerequisites().values()):
        p.error('--apply requires root inside the provisioned Debian 12 amd64 desktop')
    student=pwd.getpwnam('student')
    if student.pw_uid==0 or student.pw_dir!='/home/student':raise ValueError('Create ordinary OS account student with home /home/student first')
    node=Path('/opt/doomsday/node/bin/node')
    env_path=Path('/root/doomsday-private/admin.env')
    if not node.is_file() or not env_path.is_file():raise ValueError('Bootstrap toolchain/private admin environment missing')
    release=args.release.resolve()
    manifest=json.loads((release/'admin/release-manifest.json').read_text())
    archive=release/'student-lab.zip'
    actual=hashlib.sha256(archive.read_bytes()).hexdigest()
    if actual!=manifest['student_archive_sha256']:raise ValueError('Player archive does not match approved organizer manifest')
    # Validate staging before changing server or creating a login.
    subprocess.run([sys.executable,str(ROOT/'provisioning/stage-student.py'),'--archive',str(archive),'--sha256',actual],check=True)
    private=env_path.read_text()
    if 'STUDENT_USERNAME=' not in private:
        private+='\nSTUDENT_USERNAME=student\nSTUDENT_PASSWORD='+secrets.token_urlsafe(18)+'\n'
        fd=os.open(env_path,os.O_WRONLY|os.O_TRUNC)
        with os.fdopen(fd,'w') as stream:stream.write(private)
    if not re.search(r'^STUDENT_USERNAME=student$',private,re.M):raise ValueError('Private existing player is not student; review manually')
    env={**os.environ,'CTF_BASE_URL':f'http://127.0.0.1:{args.port}'}
    subprocess.run([str(node),str(ROOT/'organizer/seed_platform.mjs'),'--env',str(env_path),'--admin-dir',str(release/'admin')],env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'provisioning/stage-student.py'),'--archive',str(archive),'--sha256',actual,'--apply'],check=True)
    print('ADVENTURE_STAGED: five challenges read back and student workspace staged. Game credentials are private in /root/doomsday-private/admin.env; provide only STUDENT_USERNAME/STUDENT_PASSWORD privately to the player. OS login password is separate. Desktop/student rehearsal still required.')


if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,subprocess.CalledProcessError) as exc:
        print('FINALIZE_FAILED: '+str(exc),file=sys.stderr);raise SystemExit(1)
