#!/usr/bin/env bash
# Run with bash start-lab.sh from the extracted student folder.
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$PWD"
if [[ "$(uname -s)" != Linux || "$(uname -m)" != x86_64 ]]; then
  echo 'This bundle requires Linux x86-64 (Kali target); no system changes were made.' >&2; exit 1
fi
command -v python3 >/dev/null || { echo 'Missing python3; ask the organizer.' >&2; exit 1; }
python3 -c 'import venv, ensurepip' || { echo 'Python venv/ensurepip missing; ask the organizer.' >&2; exit 1; }
mkdir -p .lab
if [[ ! -x .lab/venv/bin/vol ]]; then
  python3 -m venv .lab/venv
  .lab/venv/bin/python -m pip install --no-index --find-links tools/wheels volatility3==2.28.2
fi
export PATH="$ROOT/.lab/venv/bin:$PATH"
export CTF_MODEL=training-simulator
# Pick an ephemeral loopback port; fail rather than using an unrelated service.
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')
export CTF_MODEL_URL="http://127.0.0.1:$port/v1"
python3 lab/simulator.py --port "$port" >.lab/simulator.log 2>&1 &
sim_pid=$!
trap 'kill "$sim_pid" 2>/dev/null || true; wait "$sim_pid" 2>/dev/null || true' EXIT
if ! python3 - "$port" "$sim_pid" <<'PY'
import json, os, sys, time, urllib.request
for _ in range(50):
    try:
        os.kill(int(sys.argv[2]), 0)
        with urllib.request.urlopen('http://127.0.0.1:%s/health' % sys.argv[1], timeout=1) as r:
            if json.load(r).get('mode') == 'simulator': break
    except (OSError, ValueError): pass
    time.sleep(.1)
else:
    sys.exit('Simulator failed to start; see .lab/simulator.log')
PY
then exit 1; fi

echo "Training simulator (not an LLM) running at $CTF_MODEL_URL"
echo 'Volatility is ready in this shell. Open Ghidra from Kali’s application menu. Type exit to stop the simulator.'
exec_cmd=${LAB_SHELL:-bash}
"$exec_cmd" --noprofile --norc -i
