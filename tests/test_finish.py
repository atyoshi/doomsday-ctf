import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def test_finish_is_read_only_by_default():
    p=subprocess.run([sys.executable,str(ROOT/'provisioning/finish-lab.py'),'--dry-run'],text=True,capture_output=True)
    assert p.returncode==0,p.stderr
    assert 'NO WRITES' in p.stdout
    assert '--apply' in p.stdout


def test_finish_has_no_implicit_apply():
    p=subprocess.run([sys.executable,str(ROOT/'provisioning/finish-lab.py')],text=True,capture_output=True)
    assert p.returncode==0
    assert 'NO WRITES' in p.stdout
