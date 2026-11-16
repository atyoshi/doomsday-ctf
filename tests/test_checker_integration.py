import importlib.util
import json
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
    return subprocess.run([sys.executable,str(workspace/'check.py'),str(agent),'--model-url',model,'--model','training-simulator'],cwd=workspace,capture_output=True,text=True,timeout=60)


def test_four_case_reference_succeeds(workspace,model):
    p=run(workspace,model,ORG/'reference_agent.py')
    assert p.returncode==0,p.stderr
    assert p.stdout.strip()=='FLAG{iR0nM@n}'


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


def test_real_endpoint_failure_never_falls_back(workspace):
    p=run(workspace,'http://127.0.0.1:1/v1',ORG/'reference_agent.py')
    assert p.returncode==2
    assert 'LAB ERROR' in p.stderr
    assert not p.stdout
