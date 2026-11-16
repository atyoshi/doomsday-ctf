# Part 4 — Borrowed Tools (about 30 minutes)

Rocket Raccoon found two report-export sessions in the Latverian Office Wing.
Doom's operator borrowed ordinary administration utilities; the same utilities
also appear in a legitimate maintenance job. Establish which session lacks
approval, and demonstrate the authorized comparison. This is fictional,
inert evidence, not a live attack. **Do not run any recorded commands or visit
any destination.** No network, root access, extra packages, or services needed.

## Your evidence

Work in this directory on your Debian 12 desktop. Files are JSON Lines (one
object per line), except `maintenance.json`, which is a JSON array:

- `auth.jsonl`: successful SSH sessions, source IPs, account and host.
- `process.jsonl`: commands recorded as argv arrays; GUIDs are stable process
  identities. Parent GUIDs identify ancestry. Shell children include tar and
  curl: their chronological workflow is not a claim that tar launches curl.
- `network.jsonl`: transfers linked to a process GUID, host and session.
- `maintenance.json`: trusted approvals with host, session, account, source,
  destination, and start-inclusive/end-exclusive time windows in UTC.

All IPs are documentation-only ranges. PIDs are deliberately reused between
sessions. A PID match alone is **not** evidence of a shared process. Ordinary
`tar`/`curl` use alone is not proof of abuse either. Lack of matching approval
in this exercise is grounds to investigate, not proof of a real-world attacker.

## Investigate → one structured worksheet

1. Read all four files. A preinstalled-Python viewing command (never executes argv):

   ```bash
   python3 - <<'PY'
   import json
   from pathlib import Path
   for name in ('auth', 'process', 'network'):
       print('===', name, '===')
       for line in Path(name + '.jsonl').read_text().splitlines():
           print(json.dumps(json.loads(line), indent=2))
   print('=== maintenance ===')
   print(Path('maintenance.json').read_text())
   PY
   ```

2. Join each accepted login to its processes by **host + session ID**. Follow
   parent GUIDs; sort events by timestamps to distinguish ancestry from workflow.
3. Link curl to its network event by **process GUID + session ID + host**.
   Record destination and transfer timestamp from the network record, not the
   earlier curl process-start time.
4. Compare each session against trusted maintenance: host, account, source,
   session, time window and allowed destination. Identify the approved session
   as well as the suspicious one. Explain to your teammate why similar commands
   have different authorization contexts.
5. Copy the template without overwriting the original:

   ```bash
   cp answers.template.json answers.json
   ```

   Fill **all seven** fields:

   | Field | Required evidence |
   |---|---|
   | `suspicious_session` | Session lacking a matching approved maintenance record |
   | `ordered_process_guids` | All four GUIDs in its SSH → shell → tar → curl chronological workflow |
   | `destination_ip` | Its transfer's exact destination IP |
   | `transfer_time` | That network event's timezone-aware ISO 8601 time; equivalent UTC offsets accepted |
   | `evidence_event_ids` | Cite **all 12** auth/process/network event IDs across both sessions, each exactly once; order does not matter |
   | `benign_session` | The approved comparison session |
   | `benign_approval_id` | Its exact maintenance approval ID (not an event ID) |

   The complete citation set ties both workflows to logins and transfers.
   Missing, duplicate or unrelated citations fail. The approval is cited
   separately by its ID. Do not add fields or paste explanatory prose into JSON.
6. Submit locally:

   ```bash
   python3 check.py --answers answers.json
   ```

   Incorrect fields are named without their correct values. Revise and rerun.
   Only a complete correct worksheet prints the single Part 4 flag; submit it
   to **Borrowed Tools** in CTF-RPG. There are no intermediate scored flags.

## Free hints

- Begin with a session's auth event; a later identical PID belongs to a different
  session. Prefer GUIDs when joining process and network evidence.
- An approved source and account must still agree with the host and time window.
- The checker is intentionally inspectable and offline. This is a trusted
  classroom investigation, not an anti-cheat or remote-grading system.
