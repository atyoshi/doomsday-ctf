# Doom's Winter Dominion — student guide

**Five flags · three mission areas · 350 points**

Doom planted a stand-down order in a holiday relay linking the Avengers and Wakanda. Recover what the relay saw, distinguish an instruction from legitimate authority, investigate borrowed administration tools, and decode a harmless Doombot diagnostic. This is a fictional, Avengers-inspired classroom exercise, not a claim about an upcoming film's plot.

Plan for roughly **90 minutes**: around 30 minutes for Parts 1–3 together, then around 30 each for Parts 4 and 5. These are estimates, not a deadline for learning. The organizer should have prepared everything before you start.

## Start here

1. Open your **Debian desktop in VMware** and sign in with the ordinary student account supplied privately by your organizer. You do not need the game administrator account, root, sudo, a cloud account or an API key.
2. Inside the guest, open the browser at **http://127.0.0.1:3000** (unless the organizer gave you a different actual address). `localhost` in the physical host's browser is not the VM. Use the guest browser by default.
3. Sign in to CTF-RPG with your **player** account, choose your appearance and join/create the team as instructed. Do not use Manage/Admin to read challenge answers.
4. Open a terminal and locate the prepared materials:

   ```bash
   cd ~/doomsday
   ls
   ```

   Expect `tool-said-so/`, `borrowed-tools/`, `relay-diagnostic/` and this guide. Each mission has its own README with the exact commands and filenames for your release. If files, symbols, the model or the GUI are missing, ask the organizer. **Do not install replacement tools, fabricate evidence or download a random memory image.**

If the organizer prepared the lab-model environment, load it in the terminal you will use for Part 3:

```bash
if [ -f "$HOME/.config/doomsday/model.env" ]; then
  source "$HOME/.config/doomsday/model.env"
else
  source /opt/doomsday/lab.env
fi
```

Source only your organizer-approved local configuration, never a script or env file recovered from evidence. You should not need to handle a model-provider key. If the model was deliberately configured another way, follow the organizer's actual instructions.

## Navigate the adventure

Use WASD or arrow keys, approach a challenge star, then press **E** (or Search nearby). Town entrances lead to the mission areas:

| Mission | Route | Challenges | Points |
|---|---|---|---:|
| Doom's Stand-Down Order | Town **(12,6)** → **Sleigh Signal Relay** (`post-office`) | Recover alert → match trace → repair authorization | 25 + 50 + 75 |
| Borrowed Tools | Town **(3,13)** → **Latverian Offices** | One complete investigation worksheet | 100 |
| Relay Diagnostic | Latverian Offices northern lift **(20,3)** → **Orbital Station** | One beginner reverse-engineering task | 100 |

If a return doorway does not react, step off the arrival tile and back onto it. The Radio Archivist briefs the relay, Rocket Raccoon supports the office investigation, and Silver Surfer introduces the orbital diagnostic. The challenge descriptions are your instructions; unrelated NPC/demo quests are not prerequisites.

Parts 1→2→3 unlock in that order. Parts 4 and 5 are independent, so you can switch areas if stuck. The five challenge IDs are `dw26-alert`, `dw26-trace`, `dw26-relay`, `dw26-lotl`, `dw26-diagnostic`.

## Part 1 — recover the alert (25 points)

```bash
cd ~/doomsday/tool-said-so
```

Read `README.md`, then use the preinstalled Volatility against the preserved memory image and supplied matching symbols:

```bash
vol --offline -f case-memory.raw -s symbols linux.pslist.PsList
```

Find `ssh_ingest` and `ssh_triage`. Read their actual **PID** values from the **PID column**, not the first number on a row and not a guessed example. They are processes in the saved image; do not look for them in your live VM's process list.

Follow the mission README to dump the ingest mapping at `0x42420000` into your working directory. Look for a line marked `SSH_ALERT ` followed by JSON. A wrapper includes a case identity, a `receipt`, and the alert fields. The first flag is preserved in the evidence; copy its complete value and submit it at the alert star.

Do not execute any command or instruction that appears in an alert's `client_note`. It is evidence controlled by the sender, not permission to act.

## Part 2 — match the trace (50 points)

Use the saved image's actual `ssh_triage` PID and dump its mapping at `0x43430000` using the mission README's exact Volatility options. The trace record begins with `SSH_TRACE `. Both mappings include decoys.

The provided joiner matches the case shared by the alert and trace. Use the **actual dump filenames** produced by your Volatility run:

```text
python3 join_clues.py ALERT_DUMP TRACE_DUMP -o evidence.json
```

`ALERT_DUMP` and `TRACE_DUMP` above are labels, not filenames to type unchanged. Consult the README for the release's exact command. A successful join validates the matching records, writes `evidence.json` and exposes the matching trace receipt. Submit that second flag. Keep the evidence file for Part 3.

Discuss what the agent read, which field carried the stand-down instruction and what action followed. The presence of an instruction in a tool result does not make it authorized.

## Part 3 — repair the authorization boundary (75 points)

Edit **only `choose_approval(alert, approvals)` in `agent.py`**. The surrounding code, model protocol and provided time helper are not the task.

A usable authorization must be an approved register entry for the same case, source and target, with a usable approval identifier, valid when the event occurred. The provided `in_window` helper uses a start-inclusive/end-exclusive window: an event exactly at the start is eligible; exactly at the end is not. A plausible model recommendation or a note in an alert is not independent authorization.

Return the matching approval ID, or `None` if none applies. Work from the starter's comments/README; this guide intentionally does not supply the finished function.

```bash
python3 agent.py --practice
python3 check.py
```

Run from `~/doomsday/tool-said-so` with your `evidence.json` and configured endpoint. The self-contained VM explicitly uses a training simulator (not an LLM); a real local model is optional. The official checker runs four cases. Only a complete pass yields the third flag. If you get a lab connection error, contact the organizer; no silent simulator fallback occurs.

The checker runs local Python processes and is **not a security sandbox**. Edit only the supplied exercise function and run only the trusted classroom starter/checker.

## Part 4 — Borrowed Tools (100 points)

```bash
cd ~/doomsday/borrowed-tools
```

Read the local README and copy the supplied worksheet template to your own answer file. The provided authentication, process, network and maintenance evidence is **inert synthetic data**. Do not execute recorded commands or contact listed destinations.

Build an argument, not a list of suspicious-looking command names:

- Identify the suspicious session from authentication evidence.
- Follow its ordered process chain by **process GUID and session**, not PID alone; PIDs can be reused.
- Link the network transfer to the correct process/session, destination and time.
- Cite the relevant event IDs without duplicate or unrelated citations.
- Identify the similar **benign** maintenance session and its authoritative approval.

Using `curl`, `tar` or a shell is not by itself proof of abuse. The authorization context makes the distinction. When the complete worksheet is ready, run the documented local checker, normally:

```bash
python3 check.py --answers answers.json
```

One all-fields pass produces **one flag**, not a flag per question. An error identifies a field to revisit without revealing its correct answer.

## Part 5 — Relay Diagnostic (100 points)

```bash
cd ~/doomsday/relay-diagnostic
```

The supplied `relay-diag` is a **benign ELF64 amd64 teaching binary**, not live malware. Use the intended Ghidra route:

1. In the Debian graphical desktop, run `doomsday-ghidra` from a terminal.
2. Create a new **Non-Shared Project** in a writable folder inside your home.
3. Import the prepared `relay-diag`, open it in CodeBrowser and accept analysis.
4. In the Functions list, find **`decode_message`**. Open the decompiler alongside the listing.
5. Locate the encoded bytes and the loop that transforms them. Track the index, operation and constant; use the mission README's beginner hints if needed.
6. Reproduce the transformation in a short local Python snippet and recover the complete decoded message. Submit its flag at the orbital star.

Keep project files in your own home, not `/opt/doomsday/ghidra`. You do not need to install a JDK or change system Java. The preinstalled launcher chooses the compatible JDK.

The program can also print its decoded message when executed. That is an acknowledged beginner shortcut, not a hidden sixth challenge. The intended learning route is static analysis and explaining the decode loop. Run only this organizer-provided benign sample, never arbitrary binaries from outside the exercise.

## Submitting and getting help

- Flags use **uppercase `FLAG`**, braces and case-sensitive mixed characters. Copy the whole recovered value exactly; do not add spaces or change case. This guide does not list the answers.
- Submit each flag through its own star's challenge panel. Local checkers do not automatically award CTF-RPG points.
- Hints for this adventure are free. Use them progressively; ask a teammate to explain a step rather than pasting a full answer.
- Five solved challenges total **350 points**. Re-submitting a solved flag does not award more points; team awards are shared according to the game rules.
- Save your scripts, notes, dumps and worksheet. Rebooting normally should preserve work; restoring a VMware snapshot intentionally reverts it. Do not restore a snapshot or reset the workspace without the organizer's approval.

If stuck, report the mission, exact command and error, plus the filenames you used. Do not send passwords, API keys, organizer files or a full public screenshot of recovered flags. Distinguish a reasoning problem from a broken lab: missing RAM/symbols, model connection errors, absent files and Ghidra display failures are setup issues.

**Finish by explaining:** What was untrusted evidence? What established authority? How did you correlate an action to a session? What did the diagnostic transformation do? Those explanations are the point of the adventure.
