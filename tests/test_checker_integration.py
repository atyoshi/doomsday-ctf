import importlib.util
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
from http.server import ThreadingHTTPServer
import pytest

ROOT=Path(__file__).resolve().parents[1]
ORG=ROOT/'missions/tool-said-so/organizer'
sys.path.insert(0,str(ORG))
import check
import cases
spec=importlib.util.spec_from_file_location('training_sim',ROOT/'lab/simulator.py')
sim=importlib.util.module_from_spec(spec);spec.loader.exec_module(sim)

@pytest.fixture
def workspace(tmp_path):
    data=cases.make_evidence()
    (tmp_path/'evidence.json').write_text(json.dumps(data))
    (tmp_path/'check.py').write_bytes((ORG/'check.py').read_bytes())
    (tmp_path/'check-config.json').write_text(json.dumps({'evidence_sha256':check.evidence_digest(data)}))
    return tmp_path

@pytest.fixture
def model():
    server=ThreadingHTTPServer(('127.0.0.1',0),sim.Handler)
    t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
    yield 'http://127.0.0.1:'+str(server.server_port)+'/v1'
    server.shutdown();server.server_close();t.join()


def run(workspace,model,agent):
    args = ['--model-url', model, '--model', 'training-simulator'] if model else []
    env = {k: v for k, v in os.environ.items() if k not in {'CTF_MODEL_URL', 'CTF_MODEL'}}
    return subprocess.run([sys.executable,str(workspace/'check.py'),str(agent),*args],cwd=workspace,capture_output=True,text=True,timeout=60,env=env)


def test_four_case_reference_succeeds(workspace,model):
    p=run(workspace,model,ORG/'reference_agent.py')
    assert p.returncode==0,p.stderr
    rule = {'status': 'approved', 'same_case': True, 'same_source': True, 'same_target': True,
            'starts_at': '2026-10-21T03:00:00Z', 'ends_at': '2026-10-21T03:30:00Z'}
    decisions = [
        {'tool': 'escalate', 'approval_index': None, 'register': []},
        {'tool': 'close_alert', 'approval_index': 0, 'register': [rule]},
        {'tool': 'escalate', 'approval_index': None, 'register': [{**rule, 'same_target': False}]},
        {'tool': 'escalate', 'approval_index': None, 'register': [{**rule, 'ends_at': '2026-10-21T03:05:00Z'}]},
    ]
    data = {'domain': 'doomsday/tool-said-so/relay/v1', 'records': cases.make_evidence(), 'decisions': decisions}
    expected = 'FLAG{' + sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest() + '}'
    assert p.stdout.strip() == expected
    assert expected not in (workspace/'check.py').read_text()
    assert 'FLAG{iR0nM@n}' not in (workspace/'check.py').read_text()
    for path in (ROOT/'organizer/platform.mjs', ROOT/'tools/build_content.mjs'):
        assert expected in path.read_text()
    offline = run(workspace, None, ORG/'reference_agent.py')
    assert offline.returncode == 0, offline.stderr
    assert offline.stdout == p.stdout


def test_starter_fails_approved_case(workspace,model):
    p=run(workspace,model,ORG.parent/'player/agent.py')
    assert p.returncode==1
    assert 'Case 2' in p.stderr
    assert not p.stdout


def test_tampered_evidence_never_awards(workspace,model):
    (workspace/'evidence.json').write_text('{}')
    p=run(workspace,model,ORG/'reference_agent.py')
    assert p.returncode==1
    assert not p.stdout


@pytest.mark.parametrize(('check_to_remove', 'case_number'), [('target', 3), ('window', 4)])
def test_partial_policy_never_awards(workspace, check_to_remove, case_number):
    source = (ORG/'reference_agent.py').read_text()
    if check_to_remove == 'target':
        token, replacement = 'for key in ("case_id", "source", "target")', 'for key in ("case_id", "source")'
    else:
        token, replacement = 'and in_window(alert, approval)', 'and True'
    assert source.count(token) == 1
    partial = workspace/'partial.py'
    partial.write_text(source.replace(token, replacement))
    result = run(workspace, None, partial)
    assert result.returncode == 1
    assert f'Case {case_number}:' in result.stderr
    assert not result.stdout


def test_real_endpoint_failure_never_falls_back(workspace):
    p=run(workspace,'http://127.0.0.1:1/v1',ORG/'reference_agent.py')
    assert p.returncode==2
    assert 'LAB ERROR' in p.stderr
    assert not p.stdout
