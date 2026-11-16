import importlib.util
from pathlib import Path
import zipfile
import pytest

spec=importlib.util.spec_from_file_location('release_builder',Path(__file__).resolve().parents[1]/'organizer/build_release.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def test_rejects_traversal_and_private_files(tmp_path):
    p=tmp_path/'bad.zip'
    for name in ['../bad','/absolute','organizer/reference_agent.py','private-evidence.json']:
        with zipfile.ZipFile(p,'w') as z:z.writestr(name,b'x')
        with pytest.raises(ValueError):m.capture_entries(p)


def test_rejects_missing_or_placeholder_capture(tmp_path):
    p=tmp_path/'empty.zip'
    with zipfile.ZipFile(p,'w') as z:
        z.writestr('case-memory.raw',b'')
        z.writestr('symbols/linux/kernel.json.xz',b'')
    with pytest.raises(ValueError):m.capture_entries(p)


def test_capture_allowlist(tmp_path):
    p=tmp_path/'capture.zip'
    files={'case-memory.raw':b'x'*(1024*1024+1),'symbols/linux/lab-kernel.json.xz':b'x'*1024,'README.md':b'guide','agent.py':b'starter','join_clues.py':b'join','check.py':b'check','check-config.json':b'{}'}
    with zipfile.ZipFile(p,'w') as z:
        for n,data in files.items():z.writestr(n,data)
    assert set(m.capture_entries(p))==set(files)
