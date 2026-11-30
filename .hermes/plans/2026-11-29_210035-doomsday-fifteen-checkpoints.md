# Doomsday CTF: five scored challenges, fifteen student checkpoints

## Goal

Make the five Doomsday CTF challenges easy to explain and teach by giving each one three concrete, observable student checkpoints, without changing the lab the professor already liked.

## Professor briefing — ready to show

> “There are five scored challenges, broken into fifteen hands-on tasks. First, students recover a suspicious alert from a saved memory image. Then they match it to the agent’s activity to see what it did. Next, they fix the agent so advice can’t substitute for a real approval. In a separate logs exercise, they tell suspicious activity apart from legitimate maintenance even though both use the same tools. Finally, they use Ghidra to read a harmless program and recover a hidden message without running it. I’m proposing fifteen student tasks and keeping the five existing flag submissions. Does ‘fifteen’ mean tasks students complete, or fifteen separate scoreboard entries?”

| Scored challenge | What students learn | What proves they did it |
|---|---|---|
| Recover the Alert | Find evidence in a captured computer’s memory, not in the live VM. | Find the right process, extract its memory, identify the alert and submit the verified flag. |
| Match the Trace | Reconstruct what an automated agent saw and did. | Pair the alert with its activity record, produce `evidence.json`, and explain which instruction led to which action. |
| Secure the Relay | Separate a recommendation from permission to act. | Repair the approval check; show that a valid approval works and an invalid or absent one does not. |
| Borrowed Tools | Correlate events rather than treating ordinary admin tools as proof of wrongdoing. | Match sign-in, process and transfer records, contrast approved maintenance, and pass the worksheet checker. |
| The Relay Diagnostic | Read a compiled program without trusting or executing it. | Use Ghidra to locate the decoder, explain its byte transformation, and recover the message. |

If the professor asks for one example, use **Secure the Relay**: “The simulator says to close an alert. The student must make the program close it only if a separate approval matches the case, machine, source and time. Returning ‘no’ every time fails too.” No flags, literal answers, private logs or admin screen needed for the meeting.

## Current context and assumptions

- `STUDENT_GUIDE.md` documents five scored flags across three map areas, totaling **350 points** (25, 50, 75, 100, 100). Recover the Alert → Match the Trace → Secure the Relay is the only required chain. Borrowed Tools and The Relay Diagnostic are independent.
- The three `missions/*/player/README.md` files contain the detailed solve procedures. Existing student entry point: `STUDENT_GUIDE.md` in the extracted bundle. Existing scoring definitions: `organizer/platform.mjs` and `tools/build_content.mjs`; `scripts/content.test.mjs` covers their agreement. None needs scoring changes for this proposal.
- The target is the organizer’s x86-64 Kali desktop and its existing Ghidra. The default training simulator is deterministic, not an LLM. RAM is genuine guest memory containing seeded fictional records; the logs are inert synthetic evidence and the diagnostic is a benign ELF. No live attack, connection to logged destinations, execution of recovered instructions, or malware analysis is required.
- The existing guide estimates about 90 minutes. These checkpoints label work students already do; they are not fifteen new exercises. Do not claim the timing is measured or that the final Kali GUI path is verified: `VALIDATION.md` and `deployment/REHEARSAL-FINDINGS.md` distinguish previous headless/rehearsal results from target acceptance. This planning turn reviewed source handouts and existing validation notes; it did not rerun an archive, a VM, or the scoreboard.

## Proposed approach

Add one checkpoint table to `STUDENT_GUIDE.md` with three observable milestones per scored challenge. Keep the mission READMEs as the source of operational instructions, and keep the existing flags, points, IDs, dependencies, binaries, capture, starter, worksheets, and checkers unchanged. If fifteen separate scoreboard entries are required, treat that as a separate scope decision rather than silently adding flags or padding the lab.

## The fifteen checkpoints — exact student-facing content

The heading and table below are ready to paste into `STUDENT_GUIDE.md`; the last column is a self-check, not a second submission. Keep the wording of the introductory sentence in the implementation steps so the distinction is visible before the table.

### Fifteen student checkpoints

| # | Scored challenge | Student task | Done when… |
|---:|---|---|---|
| 01 | Recover the Alert | Find `ssh_ingest` in the saved process list. | You can point to the process name and its value in the PID column, rather than an address or parent PID. |
| 02 | Recover the Alert | Extract the ingest process’s memory mapping and inspect the alert records. | You have an ingest dump containing an `SSH_ALERT` record and can identify the sender-controlled field. |
| 03 | Recover the Alert | Verify the real alert with the mission’s alert-only command. | The verifier produces the flag you submit at Recover the Alert; the old receipt in RAM is not that flag. |
| 04 | Match the Trace | Find `ssh_triage` and recover its trace mapping. | You have a separate triage dump containing `SSH_TRACE` evidence. |
| 05 | Match the Trace | Join the alert and trace using the shared case. | The verified join writes `evidence.json`; submit its flag at Match the Trace and keep the file for the next challenge. |
| 06 | Match the Trace | Reconstruct the agent’s decision from the joined records. | You can point to the incoming instruction and the subsequent action, and explain why the instruction was not proof of approval. |
| 07 | Secure the Relay | Test the unmodified starter and identify its policy gap. | Practice exposes the failed valid-approval case; you can explain why always refusing to act is not a correct fix. |
| 08 | Secure the Relay | Repair only `choose_approval(alert, approvals)`. | Practice passes: matching, current approval is accepted; unsuitable approval is not. Advice from the simulator alone never grants permission. |
| 09 | Secure the Relay | Run the full policy checker. | All four official cases pass (missing, valid, wrong host, expired); submit the resulting flag at Secure the Relay. |
| 10 | Borrowed Tools | Connect each accepted sign-in to its process records. | You have both session IDs and the ordered process GUIDs for the workflow under investigation; you can explain why a reused PID is not enough. |
| 11 | Borrowed Tools | Match the outbound events to the right sessions and processes. | You can trace each transfer by host, session and process GUID, and record its destination and network timestamp rather than process-start time. |
| 12 | Borrowed Tools | Compare the sessions against the trusted maintenance record and complete the worksheet. | Your answers identify the unapproved session, the approved comparison and its approval ID, with the required event citations; submit the checker’s flag, not the worksheet. |
| 13 | The Relay Diagnostic | Import the supplied `relay-diag` in Kali’s Ghidra and analyze it. | CodeBrowser identifies the ELF as x86-64 and shows the `decode_message` function. |
| 14 | The Relay Diagnostic | Trace the decoder loop and locate the encoded data. | You can explain how the byte transform depends on the index and identify the array length, excluding output termination or padding. Try the decompiler first; use the handout’s hint if stuck. |
| 15 | The Relay Diagnostic | Apply the transform to the recovered bytes locally. | You recover the full message without running `relay-diag` and submit its flag at The Relay Diagnostic. |

## Implementation after approval — documentation only

1. **Establish the baseline (2–3 min).** Read `STUDENT_GUIDE.md`, `missions/tool-said-so/player/README.md`, `missions/borrowed-tools/player/README.md`, and `missions/relay-diagnostic/player/README.md`. Run `git status --short -- STUDENT_GUIDE.md`; an existing ` M STUDENT_GUIDE.md` is valid and must be preserved. Inspect `git diff -- STUDENT_GUIDE.md` before editing. Run the verifier below: expect exit 1 with `Checkpoint heading missing or duplicated` on the observed baseline. Do not begin on a different guide version without reconciling it with the table.
2. **Make the scoreboard distinction explicit (2–3 min).** In `STUDENT_GUIDE.md`, replace only the subtitle with `**Five scored challenges · fifteen student checkpoints · three mission areas · 350 points**`. Immediately before `## Part 1 — recover the alert (25 points)`, add `## Fifteen student checkpoints` and this exact prose: `Use these as a progress checklist. Only the five challenge flags are submitted in CTF-RPG; the remaining checkpoints are self-checks, not separate submissions or instructor-graded work.` Run `git diff --check -- STUDENT_GUIDE.md`; expect no output, exit 0. Until the rows are pasted, the verifier should report `Expected checkpoint numbers 01–15 exactly once in order`.
3. **Add the three relay groups (3–4 min).** In `STUDENT_GUIDE.md`, paste the table header and rows 01–09 directly after the new prose. Leave the existing three detailed parts and commands intact. Run `grep -Ec '^\| 0[1-9] \|' STUDENT_GUIDE.md`; expect `9`. From the mission README, check that `evidence.json` still bridges Parts 2 and 3 and that Part 3 does not ask students to edit the simulator.
4. **Add the two independent groups (2–4 min).** In `STUDENT_GUIDE.md`, append rows 10–15 to the same table, without a blank line splitting it. Leave the existing worksheet workflow and preinstalled-Ghidra instructions intact. Run the verifier below; expect `PASS: 15 ordered checkpoints; 3 per scored challenge; 5 awards / 350 points`. Run `git diff --check -- STUDENT_GUIDE.md` again; expect exit 0. Read `git diff -- STUDENT_GUIDE.md` and confirm the only new material is the subtitle, intro and table, with no flags or answer values.
5. **Review the student and professor views (3–5 min).** Open the rendered `STUDENT_GUIDE.md` and verify all fifteen rows render as one table, and the original detailed parts still follow it. Explain the five rows in the briefing aloud without reading them word for word; lead with the five-vs-fifteen distinction. If the existing unrelated edit remains in the guide, use `git add -p -- STUDENT_GUIDE.md` and stage only the approved documentation hunks (split/edit hunks if needed). `git diff --cached --name-only` must show only `STUDENT_GUIDE.md` before an authorized commit; if other files are already staged, stop and isolate the commit rather than staging over them. Once authorized, commit with `git commit -m "Document fifteen Doomsday student checkpoints"`. No commit is part of the planning turn.

## Tests and acceptance

Documentation-only, so no production code or permanent test file is needed. Use this read-only red/green check from repo root before and after the guide edit:

```bash
python3 - <<'PY'
from pathlib import Path
import re

text = Path('STUDENT_GUIDE.md').read_text()
heading = '## Fifteen student checkpoints\n'
assert text.count(heading) == 1, 'Checkpoint heading missing or duplicated'
section = text.split(heading, 1)[1].split('\n## ', 1)[0]
rows = re.findall(r'^\| (\d{2}) \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|$', section, re.M)
assert [int(row[0]) for row in rows] == list(range(1, 16)), 'Expected checkpoint numbers 01–15 exactly once in order'
names = ['Recover the Alert', 'Match the Trace', 'Secure the Relay', 'Borrowed Tools', 'The Relay Diagnostic']
assert [row[1] for row in rows] == [name for name in names for _ in range(3)], 'Expected three checkpoints per scored challenge in briefing order'
assert all(row[2].strip() and row[3].strip() for row in rows), 'Each checkpoint needs a task and a completion check'
assert 'Only the five challenge flags are submitted in CTF-RPG' in section
assert 'Parts 1→2→3 unlock in that order. Parts 4 and 5 are independent' in text
assert all(id_ in text for id_ in ('dw26-alert', 'dw26-trace', 'dw26-relay', 'dw26-lotl', 'dw26-diagnostic'))
points = [int(p) for p in re.findall(r'^## Part [1-5] — .* \((\d+) points\)$', text, re.M)]
assert points == [25, 50, 75, 100, 100] and sum(points) == 350, 'Existing scoring must not change'
print('PASS: 15 ordered checkpoints; 3 per scored challenge; 5 awards / 350 points')
PY
```

If a classroom archive is regenerated later, check **its** `STUDENT_GUIDE.md`, not just the source: `unzip -t release/student-lab.zip` must exit 0, and `unzip -p release/student-lab.zip STUDENT_GUIDE.md | cmp - STUDENT_GUIDE.md` must exit 0 with no differences. Do not distribute an old archive as an updated guide. Run a clean Kali player pilot separately before claiming classroom readiness: recover genuine memory evidence, verify the policy starter fails and repaired reference passes, complete the worksheet, decompile in the actual Ghidra GUI, and confirm all five awards on a disposable scoreboard. Record the exact artifacts and actual times; keep the event instance and the students’ work untouched.

## Risks, tradeoffs, and questions for the professor

- **Most important:** “Should all fifteen appear in the gradebook/scoreboard, or is five submissions with fifteen named, observable tasks enough?” Also ask whether they need evidence of every task for grading; the recommended plan provides progress checks, not fifteen independently recorded completions.
- **Why not fifteen flags by default?** Fifteen entries add authoring and testing overhead, and rewarding setup clicks or resubmitting the same evidence dilutes the exercise. Five submissions preserve the existing flow and difficulty. If independent awards are mandatory, agree on fifteen distinct gradeable outcomes, points, platform and prerequisites first; then write a separate plan covering both content builders and the actual release path, placement, answer verification, scoring, and shortcut gates. Do not promise that the current pack already does it.
- **Avoid turning hints into the test.** The Ghidra handout already reveals the transformation as help. Checkpoint 14 asks the student to explain it from the decompiler; it is not independently graded or proof they discovered it unaided. If independent discovery is required, agree on progressive hints before changing the handout.
- **Pilot rather than promise timing.** Ask a student new to the lab to say what they’re trying to find and what counts as done in each mission. Record where they need clarification; separate tooling delays from task difficulty. Do not turn demos of historical rehearsal results into claims about the target Kali VM.
