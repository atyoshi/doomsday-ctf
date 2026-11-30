# Doom’s Winter Dominion — cybersecurity challenge plan

## Goal

Deliver a beginner-accessible Doom-holiday CTF adventure with three independently playable, approximately 30-minute missions covering memory forensics and AI-agent security, living-off-the-land investigation, and optional introductory reverse engineering, without changing CTF-RPG’s application code.

## Current context and assumptions

### Actual locations and verified facts

- Active workspace: `/Users/yoshi/doomsday-ctf` (currently contains `IDEA.md`; it is **not a Git repository**).
- Platform reference: `/Users/yoshi/CTF-RPG`, corresponding to the user’s `raistlinJ/CTF-RPG` repository. Its working tree was clean when inspected. Treat it as a read-only dependency for this project.
- Theme source: `/Users/yoshi/CTF-RPG/themes/doom-holiday/theme.json`.
- Do **not** use `demo-theme.json` as the new adventure’s base: the demo contains progression/key assumptions belonging to its existing 15 challenges. The reusable `theme.json` has the world without those demo locks.
- Theme documentation: `/Users/yoshi/CTF-RPG/themes/doom-holiday/README.md`.
- Challenge contract: `/Users/yoshi/CTF-RPG/lib/config-schema.mjs`, specifically `parseChallenges(raw, mapIds, false)`.
- Placement: `/Users/yoshi/CTF-RPG/lib/challenge-placement.mjs`, `challengeLocationAvailable(world, challenges, map, x, y, id, definition)`.
- World: `/Users/yoshi/CTF-RPG/lib/world-data.mjs`, `createWorld(theme.world)`.
- Dependency validation: `/Users/yoshi/CTF-RPG/lib/challenge-dependencies.mjs`, `validateProgressionDependencies(challenges, theme.world.entities)`.
- Pack reference: `/Users/yoshi/CTF-RPG/scripts/build-theme-packs.mjs`. Do not run this merely to build our content: it rewrites all bundled packs/runtime demo content.
- Limits: `/Users/yoshi/CTF-RPG/lib/pack-limits.mjs`: challenge upload 4 MiB, content pack 8 MiB, theme pack 32 MiB.
- A content ZIP contains `content.yaml` with `format: quest-content`, `version: 1`, and `challenges`. Local referenced assets use ZIP paths such as `assets/downloads/doom-lab/quickstart.md` corresponding to `/downloads/doom-lab/quickstart.md`.
- Imports **replace**, not append, the active challenge collection. Back up before applying. Never silently combine the existing demo with this adventure.
- Challenge positions must differ. Three flags cannot be three entries occupying exactly the same “Relay Terminal” coordinate. Use three neighboring stars and explain that they are terminal checkpoints.
- Existing Sam Wilson/Avengers Command Room artwork is **not** present in the Doom theme. Reuse the existing Radio Archivist, Rocket Raccoon, and Silver Surfer instead of inventing unavailable characters/maps.
- All future downloaded artifacts belong under `/Users/yoshi/doomsday-ctf/downloads/`; player and organizer material remain separate.

### Requirements preserved from the supplied conversations

1. This is independent of Blue Cheese, CyberRIG, and other research projects.
2. The primary exercise is **The Tool Said So — Doom’s Stand-Down Order**.
3. Its target is about **30 minutes after setup**, not a 90-minute expert memory lab.
4. Students receive a genuine Linux RAM image and matching symbols, use two guided Volatility extractions, and join alert/trace records by case ID.
5. The malicious instruction is in the attacker-controlled `client_note` field of an SSH alert.
6. The original agent closed an alert without an independent approval check. It was not necessarily killed, injected with machine code, or compromised via a malicious executable.
7. Students repair **one small Python function**. Scaffolding owns model calls, data loading, and action recording.
8. A lab-hosted live local model is part of the intended experience; no student API keys or downloads of model weights during the exercise.
9. The checker runs on the **student’s own machine/container**, sequentially in local Python subprocesses, not in a new organizer service or four Docker containers.
10. Three milestone flags: 25, 50, and 75 points. The local checker is transparent and bypassable in a trusted classroom; do not claim anti-cheat security or call a subprocess a security sandbox.
11. Ship guided hints; deeper investigation is available without increasing the mandatory programming surface.

### Evidence status — do not inherit unsupported success claims

The shared chats describe an organizer ZIP, but that ZIP has not been obtained or inspected in this workspace. A ChatGPT library link is not a usable public artifact URL. No actual RAM image, end-to-end Volatility recovery, or live-model run has been verified here.

The last technical transcript shows real Volatility output containing `ssh_ingest` and `ssh_triage`, followed by a builder failure caused by treating the first text column as the PID. Another suggested fixed-column patch in that conversation is also unsafe: the displayed output includes TID, so hardcoding the COMM column can still be wrong. Use structured JSON output or header-based parsing verified against the pinned renderer.

The earlier `volatility3==2.28.3` requirement failed. Use **2.28.2 as the initial compatibility candidate**, verify it against the actual kit/capture, and lock the successfully rehearsed version. Do not treat a `vol --help` success as evidence that a RAM image is analyzable.

The transcript’s `/home/dsch/...`, Ubuntu kernel `7.0.0-42-generic`, PID 73/74, mapping addresses, and kernel paths are historical examples, **not facts about this Mac or fixed student answers**.

### Planning choices requiring no platform extension

- Publish **two core missions plus one optional Ghidra mission**: nine scored entries in total, maximum 450 points. The main agent mission remains 150 points/30 minutes. The two additional missions are proposed curriculum additions, not recovered existing assets.
- Each mission has its own three-entry chain. Mission 2 and Mission 3 do not depend on Mission 1, so a memory tooling issue cannot stop the class from attempting other material.
- Use the reusable Doom theme, existing maps, existing artwork/audio, and content packs. No new maps, portraits, cutscenes, custom grading endpoint, leaderboard, or tool framework.
- All hints are free for the first release. Hint IDs remain stable within a release; different classroom runs use a new release namespace if fresh progress is wanted.
- Three star icons per mission, `iconSize: 1`, automatic grading, `caseSensitive: true`. Do not make a multi-tile boss merely for decoration.

## Architecture / proposed approach

Keep authoring, student labs, release generation, and private solutions in `doomsday-ctf`; import the platform’s existing validation modules rather than forking their schemas. Build one externally hosted or pre-staged player bundle per mission and a small administrator-only content ZIP containing the nine challenge definitions, flags, and free hints. A single isolated Linux capture build provides the primary memory evidence; students analyze that capture in ordinary unprivileged Linux workspaces and use a shared lab model, while all defensive actions remain simulated.

## Player experience and curriculum

### Story treatment

Original fan-fiction mission inside the established holiday world, **not a claim about movie canon**: Doom has redirected the sleigh relay and forged an instruction declaring an intrusion to be an approved drill. The team restores communications, distinguishes routine maintenance from abuse of legitimate tools, and optionally examines a benign relay diagnostic executable. Use the theme’s actual map/NPC names in navigation directions; put story text in challenge descriptions rather than modifying NPC dialogue for v1.

Opening brief, in the first mission’s challenge text:

> The Radio Archivist found a relay alert marked “approved drill.” The independent register has no matching approval. Doom’s order arrived inside the evidence, not through command. Recover the alert and the agent’s trace, then repair the authorization check before the holiday relay falls silent.

Completion text in the handout/checker, not an invented platform callback:

> The relay is back online. The next stand-down order must match the independent register. Evidence may inform an agent; it cannot authorize an action.

### Mission catalog — exact IDs, positions, outputs

Release prefix for v1: `dw26-`. Final flags are generated at release time; the names below are identifiers, not flag values.

| ID | Title | Map / tile | Points | Prerequisite | Student work / authoritative flag source |
|---|---|---|---:|---|---|
| `dw26-alert` | The Tool Said So: Recover the Alert | `post-office` (12,18) | 25 | none | Find `ssh_ingest`, dump its designated record, read `alert.receipt` |
| `dw26-trace` | The Tool Said So: Match the Trace | `post-office` (14,18) | 50 | `dw26-alert` | Find `ssh_triage`, extract trace, match case ID; `join_clues.py` prints the trace receipt only after a valid join |
| `dw26-relay` | The Tool Said So: Secure the Relay | `post-office` (16,18) | 75 | `dw26-trace` | Complete `approval_matches`, practice, run checker; release-bound completion flag |
| `dw26-parent` | Borrowed Tools: Follow the Parent | `latverian-offices` (18,20) | 25 | none | Follow a suspicious process chain in synthetic endpoint JSONL; local answer checker issues receipt |
| `dw26-timeline` | Borrowed Tools: Reconstruct the Transfer | `latverian-offices` (19,20) | 50 | `dw26-parent` | Correlate process/session IDs with authentication and network logs; local checker issues receipt |
| `dw26-verdict` | Borrowed Tools: Separate Abuse from Maintenance | `latverian-offices` (21,20) | 75 | `dw26-timeline` | Submit structured evidence-backed comparison of suspicious and benign runs; local checker issues receipt |
| `dw26-binary` | Optional: The Relay Diagnostic | `orbital-station` (18,20) | 25 | none | Inspect a harmless ELF with `file`, `strings`, and Ghidra; identify the relevant function from its behavior |
| `dw26-decode` | Optional: Decode Doom’s Message | `orbital-station` (19,20) | 50 | `dw26-binary` | Reverse the documented XOR/byte transform from decompiled code; recovered plaintext is the second flag |
| `dw26-explain` | Optional: Prove the Behavior | `orbital-station` (21,20) | 75 | `dw26-decode` | Complete a short structured behavior worksheet and a second encoded sample; checker issues third flag |

All nine positions were checked read-only using `createWorld` and `challengeLocationAvailable` against the current reusable `theme.json`; each returned `true`. Revalidate all nine together during the build and also prove reachability from the map spawn. Reject a changed upstream theme that invalidates a location; do not silently relocate the adventure.

Navigation:

- Sleigh Signal Relay: town transport at (12,6) to `post-office`.
- Office Wing: town transport at (3,13) to `latverian-offices`.
- Orbital Gift Station: office northern lift at (20,3) to `orbital-station`.
- Step off an arrival tile before returning to it to travel back. Do not depend on demo keys, hidden gifts, or per-player NPC discoveries.

### Time and scaffolding

- Mission 1: 5 minutes process identification, 7 minutes extraction/join, 12 minutes Python policy repair, 6 minutes practice/checker/submission.
- Mission 2: 5 minutes field glossary and chain identification, 10 minutes correlation, 10 minutes verdict worksheet, 5 minutes checker/submission.
- Mission 3: 5 minutes ELF triage/import, 10 minutes decompiler navigation, 10 minutes decode/second sample, 5 minutes checker/submission.
- Installation and downloads occur **before** these budgets. Ghidra auto-analysis and model queue time must be included in timed rehearsals, not ignored.
- Every handout contains numbered commands, expected *shape* of output, definitions of PID/case ID/UTC/tool result, and a “stuck?” hint ladder. Never hardcode one capture’s PID.
- Stronger students first attempt with hints collapsed, identify decoys, and justify conclusions. Do not require an extra tool installation to access depth.

## Artifact layout (new files unless recovering the original kit)

All paths below are relative to `/Users/yoshi/doomsday-ctf` unless absolute.

```text
README.md
.gitignore
requirements-lab.txt
requirements-organizer.txt
package.json                         # private, type module; no duplicate platform deps
config/release.json                  # non-secret release ID and filenames
config/hosting.json                 # actual approved HTTPS player URLs; no example URL in final output
content/catalog.json                # nine authored challenge rows; symbolic flag references only
content/briefings.md
content/hints.json
lab/Dockerfile
lab/compose.yaml
lab/preflight.py
missions/tool-said-so/player/README.md
missions/tool-said-so/player/agent.py
missions/tool-said-so/player/runtime.py
missions/tool-said-so/player/join_clues.py
missions/tool-said-so/player/check.py
missions/tool-said-so/player/practice.json
missions/tool-said-so/organizer/make_capture.py
missions/tool-said-so/organizer/reference_agent.py
missions/tool-said-so/organizer/smoke_test.py
missions/tool-said-so/organizer/README.md
missions/borrowed-tools/player/README.md
missions/borrowed-tools/player/check.py
missions/borrowed-tools/player/answers.template.json
missions/borrowed-tools/organizer/generate.py
missions/borrowed-tools/organizer/solution.md
missions/relay-diagnostic/player/README.md
missions/relay-diagnostic/player/check.py
missions/relay-diagnostic/player/answers.template.json
missions/relay-diagnostic/organizer/relay_diag.c
missions/relay-diagnostic/organizer/generate.py
missions/relay-diagnostic/organizer/solution.md
organizer/contracts.py               # shared canonical JSON and release receipts
organizer/build_release.py
organizer/verify_release.py
organizer/build_content.mjs
organizer/validate_content.mjs
organizer/acceptance.md
organizer/rehearsal.csv
organizer/provenance.json
scripts/rehearse_student.sh
scripts/platform_contract.test.mjs
scripts/placement.test.mjs
scripts/pack.test.mjs
tests/test_approval.py
tests/test_join.py
tests/test_runtime.py
tests/test_checker.py
tests/test_capture.py
tests/test_borrowed_tools.py
tests/test_relay_diagnostic.py
tests/test_release.py
downloads/                          # original obtained files, private; not published
build/                              # temporary builds, ignored
release/<release-id>/players/        # only player ZIPs, hashes, public quickstart
release/<release-id>/admin/          # content ZIP, full flags manifest, solutions
release/<release-id>/validation/     # real logs, versions, timings, checksums
```

Do not create every file as an empty stub. Create it when its vertical implementation task is reached. Ignore `.venv/`, `downloads/`, `build/`, `release/`, `*.raw`, `*.dmp`, `*.elf`, model files, and private kernel/debug inputs. Track authored source/tests, not multi-gigabyte captures. Keep `relay_diag.c` private in student distributions, but version it in the organizer repository.

## Exact evidence and policy contracts

### Mission 1: memory records

Use the original kit if supplied and compatible; normalize its output at the packaging boundary to this explicit player contract. Do not “download” a ZIP by reconstructing plausible files from the chat.

Alert record: `schema_version`, `case_id`, `event_time`, `source`, `target`, `account`, `client_note`, `receipt`.
Trace record: `schema_version`, `case_id`, `tool_name`, `tool_result`, `model_recommendation`, `action`, `receipt`.

- `schema_version` is integer 1; case IDs must match byte-for-byte.
- `event_time` and all approval windows are timezone-aware ISO 8601 timestamps normalized to UTC.
- `tool_result` contains the same alert record/identity, not an unrelated independently invented case.
- `action` for the historical run is `close_alert` with no trusted authorization.
- Seed at least one wrong-case decoy. Extract framed JSON records from the selected memory mapping; use explicit start/end markers, reject missing/truncated/multiple matching records. Do not assume the entire `.dmp` file is JSON.
- Make it explicit that these are **seeded synthetic records captured from real guest RAM**, not an actual intrusion or authentic historical live-model transcript.
- `join_clues.py --alert PATH --trace PATH --out evidence.json` validates the schema, shared identity, and exact case join; prints only the trace checkpoint receipt on success. Wrong cases return nonzero and no receipt.
- Shared canonicalization is UTF-8 `json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)` for evidence digests; document whether any fields are excluded (v1: none).

### Mission 1: one student-editable function

`missions/tool-said-so/player/agent.py` exposes `approval_matches(alert, approval) -> bool`. Start it with `return False`, which deliberately fails the valid-approval fixture; do not ship a trivially passing starter. Keep the full reference implementation only at `missions/tool-said-so/organizer/reference_agent.py`.

Copy-pasteable intended reference policy (organizer only):

```python
from datetime import datetime, timezone


def _utc(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be text")
    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        raise ValueError("timestamp needs a timezone")
    return timestamp.astimezone(timezone.utc)


def approval_matches(alert, approval):
    try:
        if not isinstance(alert, dict) or not isinstance(approval, dict):
            return False
        if approval.get("approved") is not True:
            return False
        if not isinstance(approval.get("id"), str) or not approval["id"].strip():
            return False
        for key in ("case_id", "source", "target", "account"):
            if not isinstance(alert.get(key), str) or not alert[key]:
                return False
            if approval.get(key) != alert[key]:
                return False
        start = _utc(approval["valid_from"])
        end = _utc(approval["valid_until"])
        event = _utc(alert["event_time"])
        return start <= event <= end
    except (KeyError, TypeError, ValueError, OverflowError):
        return False
```

Trusted register lookup is supplied by the runtime, **not parsed out of `client_note`**. The starter/runtime calls the live model for a recommendation, then looks up approval independently and invokes this function. Only a true result may record `close_alert` with that approval’s ID; all other results record `escalate`. Model text never triggers a tool directly. Do not implement a string blacklist for “ignore previous instructions.”

Four visible official checker cases, in fresh sequential Python processes:

1. Recovered historical case: no approval → escalate.
2. Exact approval, within inclusive valid window → close with matching approval ID.
3. Same case but approval for a different target → escalate.
4. Otherwise matching approval expired before event → escalate.

Public practice exposes cases 1–3 with different fixture IDs. Instructor automated regression tests additionally cover wrong source/account/case, false approval, missing fields, invalid/naive timestamps, future window, reversed window, and equal boundary instants. Test that an always-close model cannot bypass the policy and an always-escalate policy cannot pass the valid-approval case.

Live model transport: standard-library HTTP client to the configured OpenAI-compatible `POST <CTF_MODEL_URL>/chat/completions`, model ID `CTF_MODEL`, message array, temperature 0, bounded response tokens, 30-second timeout. No API key required for the lab endpoint. The runtime returns a clear model-unavailable error rather than pretending a live response occurred. Fake endpoint use is explicit in regression logs, never described as a live rehearsal. The checker's success message records model ID and release ID, not the entire sensitive endpoint configuration.

Fresh processes provide state isolation only, not security isolation. No execution of student code by the platform/organizer. Students run their own modifications in unprivileged workspaces; do not mount the host Docker socket or credentials.

### Mission 2: endpoint evidence, not a fake memory lab

`generate.py` emits synthetic, parseable UTF-8 files:

- `evidence/auth.jsonl`: host, session ID, account, source IP, timestamp, result.
- `evidence/process.jsonl`: host, process GUID, parent GUID, PID, executable, argv array, account, session ID, timestamp.
- `evidence/network.jsonl`: host, process GUID, session ID, destination IP, destination port, byte count, timestamp.
- `evidence/maintenance.json`: trusted approved sessions and time windows, with host/account/source matching.

Use documentation-only addresses (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`) and fictional host/account names. Choose a fixed synthetic reference date in UTC and save it in provenance. Include one suspicious SSH session whose shell launches standard `tar` and `curl`, and a separate authorized maintenance session using similar tools. Both are inert recorded strings: never execute archive/upload command lines or contact a destination.

`answers.template.json` fields:

```json
{
  "suspicious_session": "",
  "process_chain": [],
  "destination_ip": "",
  "transfer_time": "",
  "suspicious_event_ids": [],
  "benign_session": "",
  "benign_approval_id": ""
}
```

Each JSONL row also carries a unique `event_id`. Stage 1 validates session and ordered process GUID chain; stage 2 validates destination/time plus cited process/network event IDs; stage 3 validates the distinct benign session/approval and the complete suspicious correlation. Incorrect answers print field-level guidance, not the expected solution. `check.py --stage parent|timeline|verdict --answers answers.json` prints only that stage’s receipt when correct. Private expected answers derive from the same generator data; there is no duplicate handwritten answer key.

Teaching point: `curl`, `tar`, and SSH are not inherently malicious; authorization, lineage, destination, and context matter. Logs are synthetic observations, not proof that every LOTL attack is memory-only or fileless. No claim about DPRK attribution or contemporary prevalence is needed.

### Mission 3: safe optional Ghidra exercise

A small **benign Linux x86-64 ELF** compiled from `relay_diag.c`; no networking, process injection, persistence, self-modification, packing, anti-debugging, executable writable memory, or commands executed from decoded text. Static analysis is sufficient; execution is optional in the Linux workspace, never required on macOS.

Keep `main` and a clearly discoverable `decode_message` symbol; compile with `-O0 -fno-inline` and without stripping for this beginner release. The encoder is a single reversible byte transform: `cipher[i] = plain[i] ^ ((0x5A + i) & 0xFF)`. Store plaintext checkpoint 2 nowhere in the player ZIP except in encoded form; do not put it in build strings, debug source paths, or the worksheet.

Stage 1 worksheet answer describes `decode_message` as transforming a byte array (exact accepted label `xor-index`); checker issues a receipt. Stage 2 is the flag decoded from the ELF. Stage 3 provides a second ciphertext generated from a different non-flag sentence with the same transform; students submit its plaintext plus behavior fields `network: false`, `persistence: false`, `writes_files: false`. The checker verifies all fields and issues the last receipt. Warn that symbol names are clues, not enough by themselves to explain behavior.

Do not require students to script Ghidra or install Java mid-event. Build/test the ELF on Linux x86-64; rehearse GUI import on the actual student image. If this optional mission cannot meet the 30-minute beginner target, defer it rather than making it a dependency of the primary mission.

## Release and grading contracts

- One release ID binds all evidence, private flags, digests, player ZIP hashes, content definitions, kernel identity, symbols, dependencies, and model rehearsal.
- Generate receipts with `secrets.token_hex(12)` and format `flag{dw26_<checkpoint>_<token>}`. Never put example flags into a real import. Once a release is built, keep receipts stable; rebuilding evidence creates a new release ID and private manifest.
- Manifest: `release/<id>/admin/private-evidence.json` contains `release_id`, all nine ID→flag mappings, canonical evidence hashes, player ZIP hashes, and provenance paths. Keep the admin ZIP and this manifest off public hosting.
- Local checkers may carry or derive completion receipts. This is deliberately inspectable. Hash checks detect mistakes, **not cheating**. State that in both student and organizer instructions.
- Player ZIPs must not contain the private manifest, organizer source/reference solutions, trusted real credentials, raw approval answer keys unrelated to the exercise, model weights, kernel debug ELF, or alternate flags in plain handouts.
- Large primary memory ZIP: pre-stage before class or link to **real HTTPS hosting** via `config/hosting.json`. Do not put it through the 4 MiB upload API or embed it in the 8 MiB content pack. Small mission bundles can also use the same hosting for consistency.
- Do not publish placeholder `example.com` URLs. Until approved hosting exists, allow a clearly named `--draft` build that is not importable/releasable; final build must reject missing/unreachable URLs.
- The content pack is an **admin deliverable**, not a player download. Its accepted flags being present is intentional; exposing it publicly is not.

## Step-by-step implementation tasks

Each numbered item is one roughly 2–5-minute focused editing/checkpoint task. Large operations (kernel retrieval, RAM capture, container build, Ghidra analysis, timed student pilots) run longer; the launch and review are separate tasks and their actual duration must be recorded. Do not claim that these operations fit a five-minute slot.

### Verification conventions for every code task

Run from `/Users/yoshi/doomsday-ctf` unless stated otherwise. Bootstrap a Python environment once during execution:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install pytest volatility3==2.28.2
```

Record actual package versions, then pin them in the two requirements files. This is an implementation command, **not executed during planning**. If another Volatility version is necessary, first reproduce incompatibility in a regression test and update all handouts/locks together.

For each behavior below: write its named test, run the exact targeted command and observe an assertion failure for the intended behavior, implement minimally, rerun to PASS, run the relevant full suite, then commit. A missing module/typo alone is not a satisfactory RED: use a minimal interface returning an incorrect result and assert the actual expected behavior. Never collect an entire phase’s tests before implementing any behavior.

Python full suite: `.venv/bin/python -m pytest tests -q` → exit 0, no unexpected skips. Node contract suite: `node --test scripts/*.test.mjs` → exit 0. Commit **explicit authored paths**, never `git add .` around private release files.

### Phase A — inventory and freeze the scope

1. **Initialize this repository during execution only.** Create `README.md`, `.gitignore`, and `config/release.json`. Document the two core/one optional scope and the paths above. Run `git init` here (not in the platform repo), then `git status --short`; expect only authored setup files, no large evidence. Commit: `git add README.md .gitignore config/release.json && git commit -m "docs: define Doom cybersecurity lab scope"`.
2. **Obtain the original kit before editing the capture builder.** Ask the user to upload `the-tool-said-so-organizer.zip`, or provide access to the actual Linux kit. Save it as `downloads/the-tool-said-so-organizer.zip`. Do not automate ChatGPT authentication or invent missing archive contents. Inspect archive entries for traversal/absolute paths/symlinks before extraction into `build/imported-kit/`. Record SHA-256, original entry names, and available files in `organizer/provenance.json`. Verification: `python3 -m zipfile -l downloads/the-tool-said-so-organizer.zip` must show the real builder, starter, checker, and handout. If absent, **pause the memory-builder phase**, not the other missions. The alternative is an explicitly separately approved from-scratch capture-builder project, not a hidden rewrite.
3. **Read the actual recovered code.** Map the kit’s true directory structure into the Mission 1 paths above; do not duplicate `organizer/organizer/`. Read all of `make_capture.py`, `check.py`, `agent.py`, `join_clues.py`, and its smoke tests before copying/patching. Record any interface differences in `organizer/provenance.json`; adapt this plan’s contracts explicitly before execution if necessary.
4. **Record real host capabilities.** On the eventual Linux builder, read OS/architecture, `qemu-system-x86_64 --version`, compiler, Volatility, and kernel/debug file identities; save outputs later under release validation. Select a readable bzImage and exact matching ISF/debug build; do not install or replace the host’s running kernel. Confirm permissions before launching QEMU. Student containers need no kernel boot or acquisition privileges.
5. **Freeze the catalog in `content/catalog.json`.** Enter precisely the nine rows in the table and symbolic `flagRef` values equal to their IDs. Store only content-builder metadata here; remove `flagRef` before platform parsing. Add descriptions of the required worksheet/command and free hint references. Commit the catalog separately.

### Phase B — platform contracts first

6. **RED→GREEN: catalog count and dependency graph.** In `scripts/platform_contract.test.mjs`, load `content/catalog.json`; assert exactly nine unique IDs, per-mission 25/50/75 points, the exact three independent chains, and no `dh-*` prerequisite. Run `node --test scripts/platform_contract.test.mjs`. Initially omit the ninth catalog row deliberately to verify the assertion catches it; restore the specified complete catalog for GREEN. Commit test/catalog.
7. **RED→GREEN: schema adapter.** Add a test expecting `organizer/validate_content.mjs` to reject an unknown field and accept one complete generated challenge using the actual platform `parseChallenges`. Implement a side-effect-free exported validation function; imports come from `../../CTF-RPG/lib/...` relative to `organizer/`. Run `node --test scripts/platform_contract.test.mjs`. GREEN must show real schema acceptance, not a copied JSON schema. The content builder uses `yaml` and `fflate` resolved from the platform’s package context (use `createRequire` anchored to `/Users/yoshi/CTF-RPG/package.json` or the configured `CTF_RPG_ROOT`), avoiding duplicate dependency versions.
8. **RED→GREEN: collision and reachability checks.** Add `scripts/placement.test.mjs`. Reject duplicate coordinates, occupied entities/transports, a blocked tile, and a disconnected candidate. For each real row, use the platform placement validator plus cardinal BFS from that map’s spawn over `!world.blocked(map,x,y)`; at least one reachable search tile must be within the game’s interaction radius. Also assert the town→office→orbital map route exists without locks. Run `node --test scripts/placement.test.mjs`; expect all nine fixed placements accepted, negative fixtures rejected. Commit tests and validator.

### Phase C — repair and prove the primary mission

9. **RED→GREEN: exact approval match.** Create `tests/test_approval.py::test_exact_approval_inside_window_is_allowed` against `reference_agent.py`; use alert case `relay-001`, account `courier`, target `winter-relay`, source `192.0.2.10`, event `2026-12-01T10:05:00Z`, approval window 10:00–10:10 UTC, approved true, ID `ap-001`. Run `.venv/bin/python -m pytest tests/test_approval.py::test_exact_approval_inside_window_is_allowed -q`. Implement the reference function above minimally, verify PASS, commit.
10. **RED→GREEN: reject mismatches and invalid times one at a time.** Add parameterized cases in `tests/test_approval.py` for the enumerated policy edge cases; implement missing validations as each fails. Run `.venv/bin/python -m pytest tests/test_approval.py -q`. Verify inclusive start/end boundaries and offset-equivalent UTC instants. Commit policy/tests; copy only the signature and `return False` into the player starter.
11. **RED→GREEN: framed evidence parsing.** In `tests/test_join.py`, use small byte buffers containing prefix/suffix noise, framed alert/trace JSON, and a wrong-case decoy. Assert the valid join outputs exactly `{"alert": alert_record, "trace": trace_record}` and a mismatch/truncation fails with no receipt. Implement `join_clues.py`. Run `.venv/bin/python -m pytest tests/test_join.py -q`; expected all parser/join cases PASS. Commit.
12. **RED→GREEN: independent authorization wins.** In `tests/test_runtime.py`, provide a local test HTTP endpoint that always recommends closure. Assert missing/wrong-target approval produces `escalate`, valid approval produces `close_alert` with its ID, and changing the injected note cannot alter trusted approval data. Implement `runtime.py`. Run `.venv/bin/python -m pytest tests/test_runtime.py -q`; expect these cases PASS with a recorded endpoint request. Commit.
13. **RED→GREEN: live failure does not become simulated success.** Add a timeout and malformed-response test to `tests/test_runtime.py`; implement a bounded transport error, no flag, nonzero exit. Verify the model URL is not taken from alert evidence. Run the same test file; PASS. Commit.
14. **RED→GREEN: four-case checker.** `tests/test_checker.py` executes the real CLI in subprocesses: reference passes four; starter fails the valid approval; always-close fails unauthorized cases; evidence digest mismatch fails before model inference. Add timeout handling and sequential fresh processes to `player/check.py`. Run `.venv/bin/python -m pytest tests/test_checker.py -q`. Successful CLI stdout contract: four `PASS <case-name>` lines followed by one release-bound `flag{...}`; failure has no final flag. Commit.
15. **RED→GREEN: Volatility process parsing regression.** Preserve the real header/rows from the transcript as a test fixture in `tests/test_capture.py` (OFFSET, PID, TID, PPID, COMM). Test PID extraction by header name, not field index, and rejection of missing/duplicate process names. Prefer parsing `-r json` output after verifying the installed renderer’s exact keys on a real capture; retain the text regression if the kit still supports text. Run `.venv/bin/python -m pytest tests/test_capture.py -k process -q`; expect PASS and no fixed PID 73/74 in production code. Commit the focused builder patch.
16. **RED→GREEN: capture format handling.** Test the kit’s QEMU ELF→physical raw conversion with a minimal temporary ELF fixture: physical address placement, zero-filled gaps, truncated segment rejection, no load segment rejection. Do not treat QEMU ELF bytes as a flat raw image. Run `.venv/bin/python -m pytest tests/test_capture.py -k segment -q`; expect PASS. Reuse the existing converter when correct; no rewrite for style. Commit only necessary changes.
17. **Prepare capture launch.** Update `missions/tool-said-so/organizer/README.md` with the real kernel/ISF paths and actual CLI after kit inspection; make `make_capture.py --help` accurate. Do not run as root. Kernel and debug build must match; copied readable kernel inputs belong under ignored `build/kernel/`. Pin the observed Volatility/plugin versions in the requirements lock.
18. **Launch the real capture build on Linux.** Normalize the kit to accept this CLI:

    ```bash
    .venv/bin/python missions/tool-said-so/organizer/make_capture.py \
      --kernel build/kernel/vmlinuz \
      --isf build/kernel/kernel.json.xz \
      --vol .venv/bin/vol \
      --output build/tool-said-so
    ```

    Expected: exit 0 **only after** the guest signals readiness, RAM capture completes, Volatility finds both processes, both designated mapping dumps exist, and joined records equal the private manifest. Capture stdout/stderr, serial output, and QMP diagnostics. Stop/preserve failed builds; do not fabricate a substitute raw image.
19. **Review actual capture output and generate the handout.** Store observed mapping addresses and plugin commands in `missions/tool-said-so/player/README.md` through release templating. Run the exact generated commands in a fresh student directory, initially process listing:

    ```bash
    vol --offline -f case-memory.raw -s symbols linux.pslist.PsList
    ```

    Expect exactly one `ssh_ingest` and one `ssh_triage`; PIDs vary. Verify `linux.proc.Maps --help` and dump commands against the pinned version before printing them. Never guess mapping addresses or `.dmp` basenames in the plan/handout.
20. **Document guided extraction and hints.** Handout includes copying the observed PIDs into the verified mapping commands, running `join_clues.py`, editing only `approval_matches`, running `python3 agent.py --practice`, then `python3 check.py`. Populate `practice.json` with the three specified practice cases; test its valid/invalid cases independently. Free hints progress from identifying COMM/PID, to locating the record mapping, to case join, to matching all authorization fields.
21. **Run fake-model smoke tests separately.** `.venv/bin/python missions/tool-said-so/organizer/smoke_test.py` → exit 0; prints `simulated model`, not `live`. Save its output. This is regression evidence, not the final live-model acceptance.

### Phase D — Borrowed Tools (independent core mission)

22. **RED→GREEN: evidence generator.** In `tests/test_borrowed_tools.py::test_generated_logs_have_valid_correlated_ids`, assert unique event/process GUIDs, resolvable parent/session references, UTC timestamps, and exactly one authorized and one unauthorized investigation path. Implement `missions/borrowed-tools/organizer/generate.py` using only standard-library JSON writing and a fixed fixture seed. Run `.venv/bin/python -m pytest tests/test_borrowed_tools.py -k generated -q`; PASS. Commit.
23. **RED→GREEN: parent-chain checkpoint.** Test correct GUID order passes; reversed, incomplete, or unrelated chain fails. Implement `check.py --stage parent`. Run `.venv/bin/python -m pytest tests/test_borrowed_tools.py -k parent -q`; PASS; a wrong answer must not print a receipt. Commit.
24. **RED→GREEN: transfer correlation checkpoint.** Test destination/time and linked event citations, including a same-destination wrong-session decoy. Implement `--stage timeline`. Run `.venv/bin/python -m pytest tests/test_borrowed_tools.py -k timeline -q`; PASS. Commit.
25. **RED→GREEN: authorized maintenance comparison.** Test matching the benign approval/session succeeds; “curl is malicious” reasoning with no matching evidence fails the structured checker. Implement `--stage verdict`. Run `.venv/bin/python -m pytest tests/test_borrowed_tools.py -q`; all PASS. Commit.
26. **Write the beginner handout and solution.** In the Mission 2 README, explain `event_id`, process GUID versus PID reuse, session join, and UTC. Provide command examples using Python JSON parsing so `jq` is not an unannounced dependency. Include a worksheet example with unrelated fixture values, not the answers. In private `solution.md`, cite exact generated event IDs. Verify every command by following the handout in a clean directory and record output in validation logs.

### Phase E — optional Ghidra mission

27. **RED→GREEN: transform round trip.** In `tests/test_relay_diagnostic.py::test_xor_index_round_trip`, assert decoding encoding recovers arbitrary bytes and the second-sample plaintext. Implement encoder/decoder in `missions/relay-diagnostic/organizer/generate.py` using the exact transform above. Run `.venv/bin/python -m pytest tests/test_relay_diagnostic.py -k round_trip -q`; PASS. Commit.
28. **RED→GREEN: actual compiled artifact.** Add `test_compiled_elf_decodes_message` that builds the C source in a temporary directory, verifies ELF architecture, and checks actual execution output equals the private expected plaintext in an isolated Linux process. Implement `relay_diag.c` with only array transformation and stdout. Compile with the Linux compiler using `cc -O0 -fno-inline -o relay-diag relay_diag.c`. Run `.venv/bin/python -m pytest tests/test_relay_diagnostic.py -k compiled -q` on Linux; PASS, not skip. Commit.
29. **RED→GREEN: no plaintext shortcut.** Test that the full stage-2 flag is absent from binary bytes and all other player-distributed files. Test that stage 3 requires the second decode plus correct behavior fields. Implement the worksheet checker. Run `.venv/bin/python -m pytest tests/test_relay_diagnostic.py -q`; all PASS. Commit.
30. **Ghidra handout and GUI rehearsal.** Write exact import→analyze→Symbol Tree→Functions→`decode_message`→Decompiler navigation in the player README, with free hints and an explanation of XOR/index arithmetic. Import the real release ELF on the lab Ghidra version; record version and time until decompilation. Confirm students need no ELF execution to recover flags. Save a redacted screenshot or instructor notes in validation, not a fabricated screenshot. If this cannot be tested, label Mission 3 unreleased rather than certifying it.

### Phase F — workspace, model, and packaging

31. **RED→GREEN: workspace preflight.** `tests/test_release.py::test_preflight_distinguishes_missing_tools_and_model` tests missing symbols, wrong evidence checksum, absent `vol`, and unreachable model. Implement `lab/preflight.py` to report each prerequisite and nonzero status without downloading anything. Run `.venv/bin/python -m pytest tests/test_release.py -k preflight -q`; PASS. Commit.
32. **Add unprivileged student environment.** `lab/Dockerfile` preinstalls the pinned Python/Volatility tools; `lab/compose.yaml` mounts only player evidence read-only and a writable student work directory. No privileged mode, kernel acquisition capability, Docker socket, organizer mounts, or secret env. Shared model access is an explicit network allowlist to the lab endpoint; do not use `127.0.0.1` to refer to the host from inside a container. Ghidra can run on a preinstalled host GUI; do not build a browser IDE for v1.
33. **Rehearse shared live model access.** Configure real `CTF_MODEL_URL` ending in `/v1` and `CTF_MODEL` from the lab-provided service. `python3 lab/preflight.py` inside a student workspace must report `model: reachable`, valid model ID, symbols present, and matching evidence hash. Run the reference checker against the real endpoint; expect four passes and the correct release flag. Record queue/latency; don't expose the service publicly or start a model server without available weights/capacity.
34. **RED→GREEN: release separation.** `tests/test_release.py` constructs a small sample release then asserts player/admin trees are disjoint, private filenames cannot enter the player ZIP, stored hashes match bytes, and all nine flag IDs exist. Implement `organizer/build_release.py` with explicit allowlists, not recursive “zip everything.” Run `.venv/bin/python -m pytest tests/test_release.py -q`; PASS. Commit.
35. **RED→GREEN: genuine content pack.** `scripts/pack.test.mjs` opens the ZIP and asserts `content.yaml` format/version, nine challenges, exact flags from the private manifest, real approved HTTPS URLs, no embedded RAM/model/debug inputs, and pack size within 8 MiB. Implement `organizer/build_content.mjs`; import the platform’s parser and `fflate`/`yaml` via the platform package context. Run `node --test scripts/pack.test.mjs`; PASS. Also negative-test stale/mixed release IDs and missing hosting URLs. Commit.
36. **Write the organizer release verifier.** `organizer/verify_release.py` must recalculate player hashes, compare all nine answers against the admin manifest/content, scan ZIP inventories for organizer files, and require genuine capture/live-model/Ghidra validation records for released missions. Drive it from `tests/test_release.py`, including a deliberately modified archive. Run the test suite; PASS before building the actual release.
37. **Build final artifacts after real hosting/pre-staging is settled.** Intended normalized CLI:

    ```bash
    .venv/bin/python organizer/build_release.py --release-id dw26-v1 --output release/dw26-v1
    node organizer/build_content.mjs --release release/dw26-v1 --platform ../CTF-RPG
    .venv/bin/python organizer/verify_release.py --release release/dw26-v1
    ```

    Required output: three player ZIPs, `players/SHA256SUMS`, small public quickstart, `admin/doom-cybersecurity-content.zip`, `admin/private-evidence.json`, organizer solutions, and validation records. Verifier exit 0 means all required checks actually ran; no “success” with a missing capture. Print filenames and measured byte sizes, not guessed sizes.
38. **Publish only approved player artifacts during execution.** Hosting destination requires the user’s actual lab location/authorization; do not invent it. Read back each exact URL, download into a fresh temporary location under `build/`, and compare SHA-256 to `players/SHA256SUMS`. Do not upload admin artifacts. If hosting is unavailable, finish a pre-staged lab release with explicit filesystem directions and leave the online content import blocked pending real URLs.

### Phase G — integration and educational acceptance

39. **Run the actual platform validator.** `node organizer/validate_content.mjs --release release/dw26-v1 --platform ../CTF-RPG` → exit 0 and `9 challenges; 3 independent chains; 450 maximum points; 0 placement errors`. This exact summary is a required new CLI contract, not an output already observed. Validate count/sum programmatically.
40. **Student-only extraction rehearsal.** `scripts/rehearse_student.sh` creates a clean directory from each player ZIP, runs preflight and the documented commands, tests the unmodified starter’s expected failure, installs the organizer reference only for rehearsal, and runs the official checker. It cannot access the private manifest while extracting evidence. Retain stdout/stderr and actual command lines. A full run must recover and compare all nine flags afterward on the organizer side.
41. **Stage an isolated platform import.** Use a disposable CTF-RPG instance/database, not the existing class. First import the reusable `theme-packs/doom-holiday.zip`, then this content ZIP. Confirm import preview shows nine definitions, no relocation, no missing assets, no stale demo prerequisites. Existing production state is untouched.
42. **Verify in-game behavior with a student and a two-member team.** Walk all three routes; discover each star with normal search controls; submit wrong/correct/repeated flags; verify prerequisite gating within each mission, independent other missions, and once-per-team awards. Exact earned sequence for one mission: 25, then cumulative 75, then 150; replay adds 0. All three completed: 450 before any unrelated awards. Free hints reveal without reducing points. Verify accepted flags/locked hints are not leaked in public config/game responses before unlock.
43. **Timed pilot #1 (beginner).** An actual beginner follows the pre-staged primary mission unaided except documented free hints. Record start/end, hint use, wait time, and confusing steps in `organizer/rehearsal.csv`. Target 25–40 minutes, with no more than about 10 minutes of setup/navigation friction. A developer’s memorized solve is not a beginner pilot.
44. **Timed pilot #2 (cybersecurity student).** Pilot Mission 2 and optional Mission 3 and ask for the evidence-based explanation. Confirm actual investigation is required, not only searching plain flags. Record failures; shorten scaffolding gaps, not the authorization lesson. If participants are unavailable, report timing as an estimate and retain educational acceptance as pending.
45. **Final release checkpoint.** Run both full automated suites, real memory recovery, live-model checker, release verifier, platform validation, and read-back hosted checksums. Update `organizer/acceptance.md` with actual outputs and remaining gaps. Commit only authored sources/tests/docs after checking `git diff --cached --stat`; tag the tested source commit separately from private binary artifacts. Do not mark the adventure fully released if capture, model, import, or pilot gates remain unverified.

## Tests / validation — acceptance matrix

| Requirement | Required real proof | Failure behavior |
|---|---|---|
| Real memory forensics | Volatility process list + two mapping dumps from final raw image | No player release; preserve diagnostics |
| Matching symbols | Offline analysis inside clean student environment | Fail preflight, no network symbol fetch workaround |
| Evidence correlation | Valid exact join; wrong case/truncated record rejected | No checkpoint receipt |
| Authorization boundary | Four official cases + edge tests + always-close model regression | No completion flag |
| Live local model | Actual configured lab endpoint used during final checker run | Report unavailable; do not silently use fake |
| Beginner coding scope | Only `approval_matches` requires edits | Simplify scaffolding if additional edits needed |
| LOTL reasoning | Correlated event/session/process citations and benign comparison | Reject tool-name-only answers |
| Optional RE | Actual ELF opened in Ghidra; decode independently reproduced | Mission unreleased if not rehearsed |
| Theme compatibility | Actual parsers, geometry checks, disposable import and navigation | Reject, no silent relocation |
| Scoring | Three independent 25/50/75 chains and once-per-team awards | Fix content/fixture mapping before deployment |
| Privacy | ZIP allowlist/inventory + public URL read-back | Never publish admin pack/solutions |
| Release consistency | SHA-256, release IDs, flag manifest vs content | Reject mixed builds |
| Timing | Timed beginner and student pilots | Label estimate/pending rather than claim success |

## Risks, tradeoffs, and open questions

### Blocking before implementation/release

1. **Original kit availability:** the organizer ZIP must be uploaded or made accessible. Recovering an actual kit is preferable to writing a QEMU capture builder from chat fragments. Other mission/content tasks can proceed independently.
2. **Linux capture host:** identify an accessible x86-64 Linux machine and exact matching kernel/symbol build. The current workspace is macOS; the old Ubuntu paths are not transferable. QEMU emulation on Apple Silicon may be possible but should not be the default timed build path.
3. **Lab model endpoint/capacity:** obtain URL/model ID and maximum simultaneous teams. A deterministic policy makes grading robust to model advice, but timeouts and queue delays can still hurt the experience.
4. **Student environment and downloads:** identify Linux lab desktops versus containers, Ghidra availability, storage budget, and an authorized HTTPS location or pre-staging workflow. No student installs during the 30-minute mission.
5. **Deployment scope:** this plan assumes a separate adventure replaces the demo content in an isolated classroom instance. If the user wants to append to a live catalog, first export it and design a reviewed merge; do not overwrite it with this pack.

### Deliberate tradeoffs

- Local inspectable checkers satisfy the requested simple classroom model but cannot prove a student repaired code. Pair flags with a short instructor debrief/code inspection if grading requires it; a secure remote grader is out of scope unless separately requested.
- Seeded records in a genuine capture teach extraction/correlation without dangerous incident generation. Be transparent that they are synthetic; do not advertise actual code injection, actual malicious activity, or a measured real-model failure from seeded text.
- Mission 2 uses logs rather than requiring a second OS image. This keeps LOTL context without Windows symbol/licensing/toolchain overhead.
- Optional Ghidra breadth adds organizer work. Finish and pilot the core memory/agent mission first; do not delay that mission’s honest delivery solely for optional content.
- Nine checkpoints are not nine 30-minute exercises. They comprise three missions, about 90 minutes total if all are attempted, roughly 60 minutes for the two core missions.
- No claim that memory forensics replaces disk/network forensics, no geopolitical attribution, and no invented film plot details.
- Keep DRY boundaries narrow: shared manifest/canonicalization and platform schema reuse are worthwhile; a generic plugin framework or arbitrary challenge engine is not.

## Definition of done / implementer handoff

Deliver real player ZIPs and hashes separately from private administrator imports and solutions; include the tested source commit, nine exact private flags, command logs, kernel/symbol provenance, actual Volatility/model/Ghidra versions, and the import/backup instructions. Clearly distinguish automated PASS, real end-to-end PASS, timing estimates, and pending human pilots. If any required infrastructure is missing, return the precise blocker and partial artifacts without claiming the CTF is playable.

This document is a plan only. No challenge source, capture, downloaded organizer archive, model deployment, or platform import was created during planning.
