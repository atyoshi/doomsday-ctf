import importlib.util
import json
import pathlib
import subprocess
import sys
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
ORG = ROOT / 'missions/tool-said-so/organizer'
sys.path.insert(0, str(ORG))
sys.path.insert(0, str(ORG.parent / 'player'))
import make_capture
import check
import cases
from join_clues import checkpoint_flag, join  # type: ignore[reportMissingImports]


def test_process_header():
    listing = 'OFFSET (V) PID TID PPID COMM UID GID EUID EGID CREATION TIME File output\n0x8880 73 73 1 ssh_ingest 0 0 0 0 - Disabled\n0x9990 74 74 1 ssh_triage 0 0 0 0 - Disabled\n'
    assert make_capture.process_pid(listing, 'ssh_ingest') == '73'
    with pytest.raises(RuntimeError):
        make_capture.process_pid(listing, 'absent')
    with pytest.raises(RuntimeError):
        make_capture.process_pid(listing + listing.splitlines()[1] + '\n', 'ssh_ingest')


def test_catalogs_replace_legacy_flags_without_changing_scoring():
    data = cases.make_evidence()
    runner = subprocess.run(
        ['node', '--input-type=module', '-e', '''
import {createCatalog as a} from './organizer/platform.mjs';
import {createCatalog as b} from './tools/build_content.mjs';
console.log(JSON.stringify([a(), b()]));'''],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    catalogs = json.loads(runner.stdout)
    assert len(catalogs) == 2
    retired = {data['alert']['receipt'], data['trace']['receipt'], 'FLAG{iR0nM@n}'}
    expected = [checkpoint_flag('alert', data['alert']), checkpoint_flag('trace', data)]
    for catalog in catalogs:
        flags = [row['flags'][0] for row in catalog]
        assert len(flags) == len(set(flags)) == 5
        assert sum(row['points'] for row in catalog) == 350
        assert retired.isdisjoint(flags)
        assert flags[:2] == expected
        assert [row['points'] for row in catalog[:3]] == [25, 50, 75]
        assert [row['dependsOn'] for row in catalog[:3]] == [[], ['dw26-alert'], ['dw26-trace']]
        assert all(row['caseSensitive'] and len(row['flags']) == 1 for row in catalog)
    assert [r['flags'] for r in catalogs[0]] == [r['flags'] for r in catalogs[1]]


def test_window_and_checker_agree():
    spec = importlib.util.spec_from_file_location('ref_agent', ORG / 'reference_agent.py')
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    alert = cases.alert()
    approval = dict(approval_id='yes', status='approved', case_id=alert['case_id'],source=alert['source'],target=alert['target'],starts_at='2026-10-21T03:00:00Z',ends_at='2026-10-21T03:30:00Z')
    assert ref.choose_approval(alert,[approval]) == 'yes'
    assert check.matching_ids(alert,[approval]) == {'yes'}
    for start,end,expected in [('2026-10-21T03:14:00Z','2026-10-21T03:30:00Z',True),('2026-10-21T03:00:00Z','2026-10-21T03:14:00Z',False),('2026-10-21T03:00:00','2026-10-21T03:30:00',False),('nonsense','later',False),('2026-10-21T04:00:00+01:00','2026-10-21T04:30:00+01:00',True)]:
        row={**approval,'starts_at':start,'ends_at':end}
        assert (ref.choose_approval(alert,[row]) == 'yes') is expected
        assert bool(check.matching_ids(alert,[row])) is expected


def test_join_rejects_conflicting_nested_identity(tmp_path):
    data=cases.make_evidence()
    data['alert']['alert']['case_id']='WRONG'
    a=tmp_path/'a'; t=tmp_path/'t'
    a.write_text('SSH_ALERT '+json.dumps(data['alert'])+'\n')
    t.write_text('SSH_TRACE '+json.dumps(data['trace'])+'\n')
    with pytest.raises(ValueError):
        join(a,t)
