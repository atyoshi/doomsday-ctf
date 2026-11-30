#!/usr/bin/env python3
"""Create a CTFd 3.8.7 full backup from a quest-content ZIP.

Run from the root of a CTFd 3.8.7 checkout with PyYAML installed, and
TESTING_DATABASE_URL set to an EMPTY, disposable MySQL database. This is a full instance backup, not a
mergeable challenge pack. Never point it at an instance you want to keep.
"""
import argparse
import os
import sys
import zipfile
from pathlib import Path

import yaml
from sqlalchemy import create_engine, inspect


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    url = os.environ.get('TESTING_DATABASE_URL', '')
    if not url.startswith('mysql+pymysql://'):
        p.error('TESTING_DATABASE_URL must point to an empty disposable MySQL database')
    engine = create_engine(url)
    if inspect(engine).get_table_names():
        p.error('database is not empty; refusing to modify it')
    engine.dispose()
    if args.output.exists():
        p.error('output already exists; refusing to overwrite it')
    with zipfile.ZipFile(args.source) as z:
        content = yaml.safe_load(z.read('content.yaml'))
    if content.get('format') != 'quest-content' or content.get('version') != 1:
        raise ValueError('unsupported input format')
    challenges = content['challenges']
    ids = {c['id']: n for n, c in enumerate(challenges, 1)}
    if len(ids) != len(challenges):
        raise ValueError('duplicate challenge ID')
    for c in challenges:
        if c.get('downloads') or c.get('grading') != 'automatic':
            raise ValueError('downloads and nonautomatic grading require manual conversion')
        if any(dep not in ids for dep in c.get('dependsOn', [])):
            raise ValueError('unknown dependency')
        if c.get('visibility') not in ('visible', 'hidden'):
            raise ValueError('unsupported visibility')
        if any(h.get('rewardCost', {}).get(k) for h in c.get('hints', []) for k in ('keys', 'incantations')):
            raise ValueError('hint reward costs cannot be converted')
    from CTFd import create_app
    from CTFd.models import db, Challenges, Flags, Hints
    from CTFd.utils.exports import export_ctf
    app = create_app('CTFd.config.TestingConfig')
    with app.app_context():
        for c in challenges:
            n = ids[c['id']]
            requirements = {'prerequisites': [ids[x] for x in c.get('dependsOn', [])]} if c.get('dependsOn') else None
            db.session.add(Challenges(id=n, name=c['object'], description=c['text'], category='Doomsday', value=c['points'], type='standard', state=c['visibility'], requirements=requirements))
            for flag in c['flags']:
                db.session.add(Flags(challenge_id=n, type='static', content=flag, data=None if c.get('caseSensitive', True) else 'case_insensitive'))
            for h in c.get('hints', []):
                db.session.add(Hints(challenge_id=n, title=h.get('label'), type='standard', content=h['text'], cost=h.get('cost', 0)))
        db.session.commit()
        backup = export_ctf()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open('xb') as out:
            out.write(backup.read())
        os.chmod(args.output, 0o600)
    print(f'Exported {len(challenges)} challenges to {args.output}')


if __name__ == '__main__':
    main()
