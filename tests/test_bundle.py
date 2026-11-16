import importlib.util
import json
from pathlib import Path
import zipfile
import pytest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('release_builder',ROOT/'tools/build_release.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

def memory_zip(path, malicious=False):
    with zipfile.ZipFile(path,'w') as z:
        z.writestr('case-memory.raw',b'\x00'*(1024*1024+1))
        z.writestr('symbols/linux/kernel.json.xz',b'test-fixture-symbols')
        z.writestr('README.md','Read the recovered evidence')
        z.writestr('agent.py','return_value = None')
        z.writestr('check.py','print("exercise checker")')
        z.writestr('join_clues.py','pass')
        z.writestr('check-config.json',json.dumps({'evidence_sha256':'a'*64}))
        if malicious:z.writestr('../organizer/reference_agent.py','spoiler')


def test_rejects_missing_memory_not_fake_release(tmp_path):
    with pytest.raises((ValueError,FileNotFoundError)):
        module.build_release(tmp_path/'missing.zip',tmp_path/'lotl',tmp_path/'binary',tmp_path/'out')


def test_rejects_unsafe_or_organizer_zip_entries(tmp_path):
    p=tmp_path/'memory.zip';memory_zip(p,True)
    with pytest.raises(ValueError,match='entry|path|organizer'):
        module.validate_memory(p)


def test_allowlist_and_hashed_student_archive(tmp_path):
    p=tmp_path/'memory.zip';memory_zip(p)
    lotl=tmp_path/'lotl';lotl.mkdir();(lotl/'README.md').write_text('Read evidence')
    (lotl/'check.py').write_text('print("test")');(lotl/'answers.template.json').write_text('{}')
    (lotl/'evidence').mkdir();(lotl/'evidence/auth.jsonl').write_text('{}\n')
    (lotl/'solution.md').write_text('must not leak');(lotl/'__pycache__').mkdir();(lotl/'__pycache__/bad.pyc').write_bytes(b'bad')
    binary=tmp_path/'binary';binary.mkdir();(binary/'README.md').write_text('Ghidra guide')
    (binary/'relay-diag').write_bytes(b'\x7fELF\x02\x01'+b'\x00'*100)
    (binary/'relay_diag.c').write_text('private source')
    result=module.build_release(p,lotl,binary,tmp_path/'out')
    with zipfile.ZipFile(result) as z:
        names=set(z.namelist())
        assert 'tool-said-so/case-memory.raw' in names
        assert 'borrowed-tools/evidence/auth.jsonl' in names
        assert 'relay-diagnostic/relay-diag' in names
        assert not any('solution' in n or 'pycache' in n or n.endswith('.c') for n in names)
    assert (tmp_path/'out/SHA256SUMS').is_file()
