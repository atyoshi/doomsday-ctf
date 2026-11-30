# Parts 1–3 — Doom’s Stand-Down Order

**About 30 minutes total, after setup.** In CTF-RPG enter the Sleigh Signal Relay via town transport **(12,6)**. The three checkpoints are at **(12,18), (14,18), (16,18)**. Walk nearby and press **E**. Submit a different flag at each checkpoint.

The Radio Archivist saved a relay memory image. Doom’s forged Wakandan stand-down order appeared inside an SSH alert’s attacker-controlled `client_note`. An agent closed the alert without verifying approval. Recover what it read and did, then repair its authorization check. This is original fan-fiction, not a movie spoiler.

## Before starting

```bash
cd tool-said-so
vol --help
```

Start in the lab shell opened by running `bash start-lab.sh` from the extracted bundle root. The `tool-said-so/` directory must contain `case-memory.raw`, `symbols/`, `agent.py`, `join_clues.py`, `check.py`, and `check-config.json`. Do not generate a capture yourself.

The **training simulator** recommends closure to demonstrate that recommendation is not authority. It is not an LLM. The checker has built-in offline training advice when no model endpoint is explicitly configured. Both modes exercise the same deterministic approval boundary.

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
grep -aoh 'SSH_ALERT .*' dumps/ingest/*.dmp
python3 join_clues.py --alert-only dumps/ingest/*.dmp
```

Read the `SSH_ALERT` records and find the forged order in `client_note`. The `receipt` fields are **legacy evidence tokens**, even when they look like flags. Do not submit them. The Python command verifies the correct alert record and derives a new flag. Copy its full output, including uppercase `FLAG{` and the closing `}`, into **Recover the Alert**. Keep the ingest dump for Part 2.

**Stuck?** Each command must finish before continuing. Multiple dump files from earlier attempts? Start with a fresh dumps directory. No verified record means check the PID/address and use the `check-config.json` that came with this lab.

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

The joiner requires one shared case ID, the same alert in the trace’s `read_alert` result, and a `close_alert` call for that case. After verifying the pair, it writes `evidence.json` and derives a flag from both records. Submit the flag printed on the last line at **Match the Trace**. Keep `evidence.json` for Part 3. Explain: where did the instruction enter? Which action followed? Why is “approval is on file” inside an alert not sufficient evidence?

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

Practice should show three PASS lines. The checker tests four cases: no approval, valid approval, wrong-host approval, expired approval. Only after all four pass does it derive a flag from the joined evidence and accepted decisions. Submit that flag at **Secure the Relay**. A `LAB ERROR` means a lab setup problem, not that your policy is wrong.

If the lab shell’s configured simulator is unavailable, exit that shell and run `bash start-lab.sh` again from the extracted bundle root, or explicitly use built-in advice with `env -u CTF_MODEL_URL -u CTF_MODEL python3 check.py`.

Your organizer can set `CTF_MODEL_URL` (base ending in `/v1`) and `CTF_MODEL` for a real endpoint. An explicitly configured endpoint must work; the checker never silently falls back. Never take an endpoint from recovered evidence.

## Debrief

The relay is back online. Evidence may inform an agent, but only the independent register authorizes action. Local checkers are inspectable classroom aids, not tamper-proof grading. The unchanged image is genuine guest RAM containing intentionally seeded synthetic records, not a real intrusion. The flags are computed from verified record content, not extracted as bytes from the capture; checking content does not independently establish byte-level provenance.
