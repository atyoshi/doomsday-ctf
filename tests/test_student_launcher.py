import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def test_launcher_rejects_non_linux_cleanly():
    if os.uname().sysname == 'Linux':
        return
    result = subprocess.run(['bash', str(ROOT / 'scripts/start-lab.sh')], capture_output=True, text=True)
    assert result.returncode != 0
    assert 'Linux x86-64' in result.stderr
