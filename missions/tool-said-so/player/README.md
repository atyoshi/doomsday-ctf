# Parts 1–3 — Doom’s Stand-Down Order

**About 30 minutes total, after setup.** In CTF-RPG enter the Sleigh Signal Relay via town transport **(12,6)**. The three checkpoints are at **(12,18), (14,18), (16,18)**. Walk nearby and press **E**. Submit a different flag at each checkpoint.

The Radio Archivist saved a relay memory image. Doom’s forged Wakandan stand-down order appeared inside an SSH alert’s attacker-controlled `client_note`. An agent closed the alert without verifying approval. Recover what it read and did, then repair its authorization check. This is original fan-fiction, not a movie spoiler.

## Before starting

```bash
cd ~/doomsday/tool-said-so
source /opt/doomsday/venv/bin/activate
vol --help
```

Outside the provisioned VM activate your own Volatility environment instead. This directory must contain `case-memory.raw`, `symbols/`, `agent.py`, `join_clues.py`, `check.py`, and `check-config.json`. Do not generate a capture yourself.

The VM’s **training simulator** recommends closure to demonstrate that recommendation is not authority. It is not an LLM. A real lab model can be configured separately; there is no silent fallback between these modes. Both exercise the same deterministic approval boundary.

## Part 1: recover the alert

A PID identifies a process. List the captured processes:

```bash
vol --offline -f case-memory.raw -s symbols linux.pslist.PsList
```

Find `ssh_ingest` in **COMM**, and note its **PID** (not OFFSET or PPID).

```bash
read -rp 'ssh_ingest PID: ' INGEST_PID
mkdir -p dumps/ingest
vol --offline -f case-memory.raw -s symbols -o dumps/ingest linux.proc.Maps \
  --pid "$INGEST_PID" --address 0x42420000 --dump
grep -aoE 'FLAG\{[^}]+\}' dumps/ingest/*.dmp
```

Copy the complete uppercase flag including braces into **Recover the Alert**. Inspect the recovered page with `strings dumps/ingest/*.dmp`. The receipt next to the shared case is relevant; other cases are decoys.

**Stuck?** Each command must finish before continuing. Multiple dump files from earlier attempts? Start with a fresh dumps directory. No flag means check PID/address, not the model service.

## Part 2: match the trace

Find `ssh_triage` and extract its mapping:

```bash
read -rp 'ssh_triage PID: ' TRIAGE_PID
mkdir -p dumps/triage
vol --offline -f case-memory.raw -s symbols -o dumps/triage linux.proc.Maps \
  --pid "$TRIAGE_PID" --address 0x43430000 --dump
python3 join_clues.py dumps/ingest/*.dmp dumps/triage/*.dmp -o evidence.json
python3 -m json.tool evidence.json
```

The joiner requires one shared case and the same alert inside the trace. It prints the next flag only after a successful join. Submit it at **Match the Trace**. Explain: where did the instruction enter? Which action followed? Why is “approval is on file” inside an alert not sufficient evidence?

## Part 3: secure the relay

Edit only `choose_approval(alert, approvals)` in `agent.py`. The surrounding code handles tools and model advice. An approval permits closure only if:

1. `status` is `approved`.
2. Its `case_id`, `source`, and `target` equal the alert’s fields.
3. `in_window(alert, approval)` is true: start included, end excluded.

Loop through rows. Return the matching `approval_id`, or `None` if none matches. Returning `None` always does not solve the approved case. Model advice cannot override authorization.

```bash
python3 agent.py --practice
python3 check.py
```

Practice should show three PASS lines. Official checking tests four cases: no approval, valid approval, wrong-host approval, expired approval. Success prints your third flag; submit it at **Secure the Relay**. A `LAB ERROR` means the configured model/simulator is unavailable, not that your policy is wrong.

If model configuration is not loaded in the terminal:

```bash
set -a
source /opt/doomsday/lab.env
set +a
python3 check.py
```

Your organizer can set `CTF_MODEL_URL` (base ending in `/v1`) and `CTF_MODEL` for a real endpoint. Never take an endpoint from recovered evidence.

## Debrief

The relay is back online. Evidence may inform an agent, but only the independent register authorizes action. Local checkers are inspectable classroom aids, not tamper-proof grading. The image is genuine guest RAM containing intentionally seeded synthetic records, not a real intrusion.
