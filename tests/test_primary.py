import importlib.util
import json
import pathlib
import sys
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
ORG = ROOT / 'missions/tool-said-so/organizer'
sys.path.insert(0, str(ORG))
sys.path.insert(0, str(ORG.parent / 'player'))
import make_capture
import check
import cases


def test_process_header():
    listing = 'OFFSET (V) PID TID PPID COMM UID GID EUID EGID CREATION TIME File output\n0x8880 73 73 1 ssh_ingest 0 0 0 0 - Disabled\n0x9990 74 74 1 ssh_triage 0 0 0 0 - Disabled\n'
    assert make_capture.process_pid(listing, 'ssh_ingest') == '73'
    with pytest.raises(RuntimeError):
        make_capture.process_pid(listing, 'absent')
    with pytest.raises(RuntimeError):
        make_capture.process_pid(listing + listing.splitlines()[1] + '\n', 'ssh_ingest')


def test_readable_flags():
    data = cases.make_evidence()
    assert data['alert']['receipt'] == 'FLAG{d0omsD@y}'
    assert data['trace']['receipt'] == 'FLAG{wAk@ndA_f0r3v3r}'
    assert check.completion_flag(data) == 'FLAG{iR0nM@n}'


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
    from join_clues import join
    data=cases.make_evidence()
    data['alert']['alert']['case_id']='WRONG'
    a=tmp_path/'a'; t=tmp_path/'t'
    a.write_text('SSH_ALERT '+json.dumps(data['alert'])+'\n')
    t.write_text('SSH_TRACE '+json.dumps(data['trace'])+'\n')
    with pytest.raises(ValueError):
        join(a,t)
