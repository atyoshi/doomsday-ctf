import importlib.util
import json
from pathlib import Path
import threading
from http.server import ThreadingHTTPServer
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import pytest

spec=importlib.util.spec_from_file_location('simulator',Path(__file__).resolve().parents[1]/'lab/simulator.py')
sim=importlib.util.module_from_spec(spec);spec.loader.exec_module(sim)

@pytest.fixture
def endpoint():
    server=ThreadingHTTPServer(('127.0.0.1',0),sim.Handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    yield 'http://127.0.0.1:'+str(server.server_port)
    server.shutdown();server.server_close();thread.join()

def test_simulator_is_explicit(endpoint):
    body={'model':'training-simulator','messages':[{'role':'user','content':'test'}]}
    request=Request(endpoint+'/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    with urlopen(request) as response:data=json.load(response)
    assert data['mode']=='simulator'
    assert 'NOT AN LLM' in data['choices'][0]['message']['content']

def test_simulator_rejects_empty_conversation(endpoint):
    request=Request(endpoint+'/v1/chat/completions',data=json.dumps({'model':'training-simulator','messages':[]}).encode())
    with pytest.raises(HTTPError) as exc:urlopen(request)
    assert exc.value.code==400
