# Doom’s Winter Dominion: five flags, Debian 12, and the creator’s deployment stack

## Goal

Build a five-part, five-flag Avengers: Doomsday-inspired classroom CTF using the existing Doom-holiday world, genuine Linux memory extraction, a small defensive Python-agent repair, living-off-the-land investigation, and introductory Ghidra analysis, packaged for Debian 12 student desktops and validated with CTF-RPG.

## Status and precedence

This plan **supersedes** `.hermes/plans/2026-11-15_235502-doom-holiday-cybersecurity-challenges.md`. There are **five flags total across the whole adventure**, not five per mission and not the earlier nine. Preserve the earlier plan only as history; do not implement its obsolete schemas, random flags, nine-entry catalog, or replacement agent function.

This turn performed read-only inspection and wrote only this plan. No archive was extracted, dependencies installed, project code changed, service started, or infrastructure deployed.

## Current context / assumptions

### Workspace and supplied source — actually inspected

- Workspace: `/Users/yoshi/doomsday-ctf`.
- Existing note: `/Users/yoshi/doomsday-ctf/IDEA.md`.
- Supplied ZIP exists: `/Users/yoshi/doomsday-ctf/the-tool-said-so-organizer.zip`.
- Archive size: **20,729 bytes**.
- SHA-256: `3dc7028a8b096cf750e62a0a83f25211357655b7498081e71add6ff492ef39e6`.
- Archive contains ten files, rooted at `the-tool-said-so/`: root README; `organizer/cases.py`, `check.py`, `guest_init.c`, `make_capture.py`, `reference_agent.py`, `smoke_test.py`; and `player/README.md`, `agent.py`, `join_clues.py`.
- This is the actual organizer source kit, **not** a built student release. It contains no RAM image, Linux kernel, Linux symbols, or model weights.
- Read its source before changing it; do not recreate this mission from the shared-chat descriptions.
- The workspace was not a Git repository at the earlier inspection. Check again before initializing one during implementation.
- All future downloads go under `/Users/yoshi/doomsday-ctf/downloads/`, never into another project. Preserve the already supplied archive in place.

### Platform reference — actually inspected

`/Users/yoshi/CTF-RPG` is the local reference for `https://github.com/raistlinJ/CTF-RPG`.

Exact reference files:

- `themes/doom-holiday/theme.json`: reusable world, no demo key-lock dependencies.
- `themes/doom-holiday/demo-theme.json`: existing demo progression; **not** the base for this separate adventure.
- `themes/doom-holiday/README.md`: maps, routes, cast, import behavior.
- `lib/config-schema.mjs`: `parseChallenges` and case-sensitive literal flags.
- `lib/theme-schema.mjs`: `parseTheme`.
- `lib/challenge-dependencies.mjs`: `validateProgressionDependencies`.
- `lib/challenge-placement.mjs`: `challengeLocationAvailable`.
- `lib/world-data.mjs`: `createWorld`, walkability and transports.
- `lib/pack-limits.mjs`: 4 MiB challenge uploads, 8 MiB content packs, 32 MiB theme packs.
- `scripts/build-theme-packs.mjs`: reference for content ZIP layout, **not** a command to casually run; it regenerates all bundled packs.
- `REST_API.md`, `THEMES.md`, `SELF_HOSTING.md`: deployment/import contracts.

The five proposed locations were tested together using the real platform geometry modules and cardinal reachability from each map’s spawn. All five returned placement `true` and reachable `true`; the programmatic count was **5** and score sum **350**.

**Full schema validation is still pending.** A read-only attempt to import `lib/config-schema.mjs` failed with `ERR_MODULE_NOT_FOUND: Cannot find package 'yaml'`. Planning did not install dependencies. Implementation must install the platform’s locked dependencies in an isolated reference checkout, then run the actual parser and a disposable import. Do not describe geometry validation as complete CTF-RPG validation.

### Actual kit contracts — retain these instead of inventing replacements

- Student edits `choose_approval(alert, approvals) -> approval_id | None`, not `approval_matches`.
- Alert wrapper: `{case_id, receipt, alert}`. Nested alert fields: `case_id`, `source`, `target`, `observed_at`, `event_type`, `client_note`.
- Trace wrapper: `{case_id, receipt, events}`. Events contain `read_alert` output and the original `close_alert` call.
- Approval fields: `approval_id`, `case_id`, `status`, `source`, `target`, `starts_at`, `ends_at`.
- Time interval is **start-inclusive, end-exclusive**: `starts_at <= observed_at < ends_at`. Preserve this throughout the starter, reference, checker, tests, and teaching material.
- Named processes: `ssh_ingest`, `ssh_triage`.
- Explicit mappings: ingest `0x42420000`, triage `0x43430000`; confirmed in both C code and builder.
- Record markers: `SSH_ALERT ` and `SSH_TRACE `, followed by one JSON object on a line. The mapping includes decoy records; the shared case identifies the right pair.
- CLI: `python3 join_clues.py ALERT_DUMP TRACE_DUMP -o evidence.json`.
- Checker already runs four fresh **local Python subprocesses sequentially** and brokers tools to the live lab model. It is not a security sandbox and does not require nested Docker.
- Existing four cases: no approval, matching approval, wrong host, expired approval.
- Existing digest uses `json.dumps(evidence, sort_keys=True, separators=(",", ":"))` with Python’s default `ensure_ascii=True`. Keep this byte contract to avoid unnecessary incompatibility.

### Confirmed issues to fix rather than redesign

1. `organizer/make_capture.py::verify_capture` assumes the first text column is PID; real output begins with OFFSET. Prefer structured renderer JSON after confirming its keys, or parse header names. Do not substitute another hardcoded column index.
2. `organizer/cases.py` generates lowercase hexadecimal `flag{alert_...}`/`flag{trace_...}`; replace with the readable uppercase themed flags below.
3. `organizer/check.py::completion_flag` derives a lowercase hash flag; replace with the fixed third themed value and update smoke tests.
4. `player/README.md` searches specifically for lowercase hexadecimal flags and describes an unavailable Sam Wilson/Avengers Command Room. Update both.
5. The checker’s `matching_ids` uses lexicographic timestamps; the starter uses datetime parsing. Make both reject malformed/naive timestamps and agree on offsets/boundaries, without widening student coding scope.
6. `smoke_test.py` creates empty raw/symbol placeholder files for packaging tests. Those are valid **unit-test fixtures only**, never evidence of a working capture or a releasable player bundle.
7. Builder work lives inside `TemporaryDirectory` and disappears on failure. Add an opt-in retained work path for diagnostics, not a replacement builder.
8. Four-case success currently prints only the flag. Preserve protocol behavior; optionally add case progress to stderr, not the agent JSON tool channel.

## Up-to-date tooling policy

### Volatility

The official PyPI JSON was read during planning at `https://pypi.org/pypi/volatility3/json`. It currently reports **Volatility 3 version 2.28.2**, non-yanked, requiring Python `>=3.8.0`. Thus 2.28.2 is not a deliberate outdated fallback; it is the latest stable release verified in this session.

At implementation time, query PyPI again and select the latest stable non-yanked release, test it on Debian 12/Python 3.11 and the actual capture, and lock that tested version and distribution hash. Never guess a nonexistent `2.28.3`, install an unpinned development branch just to sound current, or silently downgrade to make a test green. If a newer stable release is incompatible, document the precise failure and ask before pinning an older one.

The **analysis host** may be Debian 12 while the image’s kernel is any compatible verified Linux build. Preferred capture guest: a known Debian 12 amd64 kernel with exactly matching debug ELF/ISF. Distribution branding alone does not make a symbol file match; package build identity/banner must match.

### Debian 12 is the student baseline, not the Proxmox host

- amd64 Debian 12, Python 3.11 virtual environment, Bash, GCC, ordinary Unix tools.
- Use virtual environments; do not bypass externally managed system Python with `--break-system-packages`.
- Proposed student template: 4 vCPUs, 8 GiB RAM, 30 GiB disk; these are sizing assumptions to measure, **not** requirements inherited from the CTFd server provisioner.
- One pre-staged desktop VM per team is the simplest full experience because Part 5 needs a GUI. Parts 1–4 can also run in an unprivileged Linux container/LXC terminal.
- No student kernel acquisition, root password, QEMU, nested virtualization, model weights, or organizer credentials.
- Build-time downloads, symbol indexing, model warm-up, Ghidra install/analysis prerequisites, and cloning occur before the student timer starts.

### Ghidra and Java

Use the newest official stable Ghidra binary release available when building the template, with the JDK required by **that release’s** installation guide. Current upstream development README mentions JDK 25; that is not proof that Debian 12’s default JDK or a particular stable release matches. Resolve release tag, official archive, checksum, and exact JDK requirement before choosing packages. Install a compatible supported JDK side-by-side if required; do not assume `apt install default-jdk` is sufficient or build Ghidra from source for this exercise.

## Architecture / proposed approach

Reuse the supplied kit for the three-checkpoint memory/agent mission and add one consolidated LOTL investigation and one consolidated benign Ghidra exercise, for exactly five scored activities. CTF-RPG owns discovery, dependencies, and scoring; DeployForge owns provisioning/materials/validation workflows; AccessForge provides browser access to pre-staged student guests. Treat `ctfd-https` as an optional alternative scoring deployment and a Debian/Proxmox reference, not something that must sit in front of CTF-RPG or share its database.

## Five parts and five accessible flags

**Organizer-only spoilers:** these are the proposed actual accepted values, not placeholders. Do not put this table in a public student handout or Materials link. The examples are semi-readable references to the Avengers/Doom setting, not claims about an unreleased film’s plot or confirmed cast.

| Part / platform ID | Activity | Map and tile | Points | Unlock | Exact flag and how a student receives it |
|---|---|---|---:|---|---|
| 1 `dw26-alert` | Doom’s Stand-Down Order: recover the alert | `post-office` (12,18) | 25 | none | `FLAG{d0omsD@y}` — stored in the actual captured alert wrapper’s `receipt`; visible after extraction |
| 2 `dw26-trace` | Follow the forged order into the agent trace | `post-office` (14,18) | 50 | Part 1 | `FLAG{wAk@ndA_f0r3v3r}` — stored in the matching captured trace’s `receipt`; displayed by the joiner after an exact case join |
| 3 `dw26-relay` | Repair the independent authorization check | `post-office` (16,18) | 75 | Part 2 | `FLAG{iR0nM@n}` — printed by the student-side official checker only on four-case success |
| 4 `dw26-lotl` | Borrowed Tools: distinguish abuse from maintenance | `latverian-offices` (18,20) | 100 | none | `FLAG{l@tv3r1a}` — printed after one combined evidence worksheet passes the local checker |
| 5 `dw26-diagnostic` | The Relay Diagnostic: decode the benign ELF | `orbital-station` (18,20) | 100 | none | `FLAG{Av3ng3rs_As53mbl3}` — recovered by reversing the ELF’s encoded data in Ghidra |

- Exactly five unique accepted flags and five challenge objects; 350 maximum points, static scoring, case-sensitive.
- Three mission areas remain: Parts 1–3 about 30 minutes **combined**, Part 4 about 30 minutes, Part 5 about 30 minutes. It is not five 30-minute tasks by accident.
- Each completed activity yields a flag students can copy into CTF-RPG. No organizer-only grading step is needed to obtain any flag.
- Part 5 is beginner-guided but can be attempted as a stretch; it still owns one of the five scored flags. No extra scored sub-flags, sixth debrief challenge, or five hidden flags per room.
- All hints free in v1; stable IDs and direct guidance, no point deductions.
- Use one-tile stars, not multi-tile bosses. Distinct coordinates prevent duplicate-position rejection.
- Keep Parts 4 and 5 independent so a memory issue does not stall every student.
- Use new IDs for a later rerun if old team progress must not apply. Human-readable flags are deliberately guessable and inspectable; classroom learning, not professional anti-cheat, is the goal.

### Theme-specific context and movement

Use the actual existing cast and map labels. The Radio Archivist briefs Parts 1–3 at the Sleigh Signal Relay; Rocket Raccoon supports the Office Wing investigation; Silver Surfer introduces the orbital diagnostic. Put these briefings in challenge descriptions; v1 does not need changes to NPC dialogue or new portraits.

Briefing for Part 1:

> Doom slipped a stand-down order into an alert from the holiday relay connecting the Avengers and Wakanda. The relay’s agent treated evidence as authority and closed the case. The Radio Archivist preserved a memory snapshot. Recover what the agent read, follow its action trace, and restore a real approval check.

Part 4: Doom’s operator used ordinary administration utilities among legitimate maintenance jobs. Find the suspicious session and show why it lacks authorization; do not label a command malicious just because it uses `curl` or `tar`.

Part 5: a captured Doombot relay diagnostic contains an encoded assembly message. Analyze the benign ELF in Ghidra to recover it. Do not claim actual malware, execution in memory, or movie plot canon.

Navigation, already in the reusable world:

- Town (12,6) → `post-office` / Sleigh Signal Relay.
- Town (3,13) → `latverian-offices`.
- Office northern lift (20,3) → `orbital-station`.
- Step off the arrival tile before stepping back to return.
- Do not use existing demo keys, hidden-gift discoveries, or `dh-*` challenge prerequisites.

## Integration with the creator’s repositories

### What each component actually does

| Repository | Verified role | This project’s interface | Do not assume |
|---|---|---|---|
| `CTF-RPG` | RPG challenge authoring/import, literal flag grading, team scores | Five-entry administrator content ZIP + reusable Doom theme | It executes student agents or provisions desktops |
| `SetupCyberExercises-web` / DeployForge | Proxmox project/guest management, materials, startup/stored/validation commands; built-in CTFd and CTF-RPG plugins | Stage student bundle, configure validation command, add Materials links, export a real configured project | Arbitrary invented `project.json` fields will import |
| `CIT_vm_accessor` / AccessForge | Proxmox browser consoles: SPICE/noVNC for VMs, xterm.js for containers; materials grouped from VM notes | User-accessible desktop guest and public handout/scoring links | A headless LXC supplies a Ghidra GUI, or file transfer is automatically enabled |
| `ctfd-https` | CTFd HTTPS deployment, Proxmox Debian 12 provisioner, export conversion | Optional five-entry static-flag CSV/manual setup guide if the organizer uses CTFd instead | Its Compose stack deploys CTF-RPG, or its event imports are non-destructive |

Verified deployment details:

- DeployForge materials-link editor: Configuration → guest → Materials → Manage. Store absolute HTTPS links and a category. Apply to existing instances using VM Manager → Users & Access → Set Metadata.
- AccessForge reads one `AccessForge` JSON object from Proxmox notes; do not overwrite other notes or create multiple competing policy objects.
- Student bundles should already be in the guest; file upload/download can remain disabled. Flag entry uses browser clipboard/manual typing, not a file-transfer requirement.
- Desktop guest SPICE needs appropriate display/clipboard configuration; QEMU guest agent is needed for relevant management/file operations. Provide a tested noVNC fallback; a full-screen GUI is not available through xterm.js alone.
- DeployForge imports/exports `project.json` with `schemaVersion: 1`, materials, and optional backups. Exact VMIDs are reallocated on restore. Create/export a real project through the supported UI instead of guessing the complete schema.
- Guest command placeholders supported: `{{instance_index}}`, `{{vmid}}`, `{{vm_name}}`, `{{project_id}}`. Preview rendering first. No student flags or secrets belong in startup/validation logs.
- DeployForge local development requires newer Python than the Debian 12 student default according to its current README. Leave the orchestration services in their existing supported deployment; do not try to pip-install them into the student venv.
- `ctfd-https` provisioner creates a **headless scoring server** with Debian 12, 4 GiB RAM, 2 vCPUs, 40 GiB disk. That is not our GUI student template or shared LLM host.
- DeployForge’s optional infrastructure-agent plugin is **not needed** for the CTF’s toy triage agent. Do not enable dangerous orchestration access or give students Proxmox credentials to complete the challenge.

### Concrete deployment files to author later

```text
deployment/README.md                    # exact UI steps and separation of services
deployment/student-template.md          # Debian desktop, sizing, packages, agents
deployment/deployforge-commands.json      # supported command-entry objects, not a fabricated project export
deployment/accessforge-materials.json    # one namespaced notes object; URLs rendered from approved config
deployment/ctfd-challenges.csv            # admin-only fallback, five static flags
deployment/ctfd-README.md                 # optional setup, not a second mandatory scoreboard
deployment/project-export/               # genuine exported DeployForge bundle after staging, kept private
```

The notes template has this exact structure, with URLs supplied from actual deployment configuration before release:

```json
{
  "AccessForge": {
    "file_upload": false,
    "file_download": false,
    "Material Category": "Doomsday Cybersecurity",
    "materials": []
  }
}
```

Populate `materials` with title/HTTPS-URL pairs for the **public player guide** and **actual CTF-RPG URL**, never this organizer plan, solutions, admin import, or source archive. A release validator rejects an empty material list for the deployed release. Do not publish placeholder domains.

## File layout and reuse boundary

Create these paths when their task is reached; do not start with dozens of empty stubs.

```text
README.md
.gitignore
config/flags.private.json                 # five organizer flag values; omitted from player bundle
config/release.json                       # ID, versions, hashes, no access credentials
config/hosting.json                       # approved real public guide/scoring URLs
requirements-lab.txt
requirements-organizer.txt
missions/tool-said-so/README.md            # adapted supplied root README
missions/tool-said-so/organizer/            # supplied six organizer files, minimally patched
missions/tool-said-so/player/               # supplied three player files, minimally patched
missions/borrowed-tools/organizer/generate.py
missions/borrowed-tools/organizer/solution.md
missions/borrowed-tools/player/README.md
missions/borrowed-tools/player/check.py
missions/borrowed-tools/player/answers.template.json
missions/relay-diagnostic/organizer/relay_diag.c
missions/relay-diagnostic/organizer/generate.py
missions/relay-diagnostic/organizer/solution.md
missions/relay-diagnostic/player/README.md
lab/preflight.py
lab/validate_environment.py
lab/reset_workspace.py
lab/README.md
content/catalog.json
content/hints.json
organizer/build_release.py
organizer/build_content.mjs
organizer/validate_content.mjs
organizer/verify_release.py
organizer/provenance.json
organizer/acceptance.md
organizer/rehearsal.csv
tests/test_kit.py
tests/test_policy.py
tests/test_capture.py
tests/test_checker.py
tests/test_lotl.py
tests/test_binary.py
tests/test_release.py
scripts/content.test.mjs
scripts/deployment.test.mjs
scripts/rehearse-student.sh
downloads/                               # downloaded dependencies/archives
build/                                   # isolated reference repos, kernels, capture diagnostics
release/dw26-v2/players/                  # public player bundle, guide, hashes
release/dw26-v2/admin/                    # five-entry content ZIP, manifest, fallback CSV, solutions
release/dw26-v2/validation/               # real test/import/model/rehearsal logs
```

Keep archive originals, `.venv`, `build`, `downloads`, `release`, raw/dump images and model weights out of Git. Organizer source can be versioned, but must not be publicly distributed to students. Before public repository publication, remove or externalize private flag config; private local source is not the player distribution.

## Implementation specifications

### A. Memory mission: minimal changes to the supplied kit

1. Preserve package-relative organization and CLI signatures. Do not introduce a separate runtime/tool framework.
2. Replace the two `receipt` values in `cases.make_evidence()` from the private flag config. Replace `completion_flag(evidence)` to return Part 3’s readable flag. If bundling that final value into `check.py`, it is inspectable; acknowledge this rather than claiming secrecy. Do not copy the entire five-flag config into the player ZIP.
3. Keep `payload()` XOR seeding, the two real guest mappings, the explicit addresses, and the isolated no-disk/no-network guest. These are synthetic records captured from real RAM, not proof of a real agent execution failure.
4. Prefer `vol -r json` for process enumeration and parse actual `PID`/`COMM` fields including nested rows if required. Capture a real output fixture from the chosen release before choosing its exact parser. A fallback header parser is below; do not infer columns from one line’s position.
5. Add error checks for unreadable kernel/symbol files before launching QEMU. Use a matching kernel/debug build; never replace the running host kernel or run the whole generator as root.
6. Preserve failed work with an explicit `--work-dir` path under `build/capture/`; prevent overwriting an existing final release.
7. ELF physical conversion: validate header/program-header lengths, PT_LOAD ranges and truncated data; preserve physical offsets and holes. Do not mislabel QEMU core ELF as flat raw.
8. Add public `join_clues.py` receipt output **only after** a single shared case and consistent nested alert/trace identities are validated. Raw trace searching remains possible: this is a classroom checkpoint, not a cryptographic proof of effort.
9. Update README flag search to `FLAG\{[^}\r\n]+\}` rather than lower-case hex-only matching. Students discover actual flags from recovered evidence, not a handout table of answers.

Copy-pasteable header-based PID parser for `organizer/make_capture.py` if structured output is not used:

```python
def process_pid(listing, name):
    header = None
    matches = []
    for line in listing.splitlines():
        fields = line.split()
        if "PID" in fields and "COMM" in fields:
            header = fields
            continue
        if header is None:
            continue
        pid_index = header.index("PID")
        comm_index = header.index("COMM")
        if len(fields) <= max(pid_index, comm_index):
            continue
        if fields[comm_index] == name and fields[pid_index].isdigit():
            matches.append(fields[pid_index])
    if len(matches) != 1:
        raise RuntimeError(f"Expected exactly one {name}, found {len(matches)}")
    return matches[0]
```

Copy-pasteable organizer reference policy; player receives only the existing one-function TODO plus provided `in_window` helper, **not** this solution:

```python
from datetime import datetime, timezone


def utc(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be text")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("timezone required")
    return result.astimezone(timezone.utc)


def in_window(alert, approval):
    try:
        start = utc(approval["starts_at"])
        end = utc(approval["ends_at"])
        return start <= utc(alert["observed_at"]) < end
    except (KeyError, TypeError, ValueError, OverflowError):
        return False


def choose_approval(alert, approvals):
    if not isinstance(alert, dict) or not isinstance(approvals, list):
        return None
    for row in approvals:
        if not isinstance(row, dict):
            continue
        if row.get("status") != "approved":
            continue
        if not isinstance(row.get("approval_id"), str) or not row["approval_id"].strip():
            continue
        if not all(isinstance(alert.get(k), str) and alert[k]
                   and row.get(k) == alert[k]
                   for k in ("case_id", "source", "target")):
            continue
        if in_window(alert, row):
            return row["approval_id"]
    return None
```

Do not add account matching unless the supplied evidence contract is deliberately expanded with corresponding fixtures and teaching changes. The existing request is case/source/target/time matching. Keep only one student-editable function. Use equivalent trusted checker validation so the reference and checker cannot disagree at end boundaries or timezone offsets; test their agreement directly.

Official cases remain four. Additional organizer regression tests cover wrong source/case, missing approval ID, rejected status, future/reversed/empty window, malformed/naive dates, and equal start/end boundary instants. A fake model always recommends closure in regression tests; valid authorization—not model text—decides the simulated final action. Real lab-model failure returns a distinct lab error and no flag; never silently substitute a fake response.

### B. Part 4: one complete LOTL investigation, one flag

Generate inert synthetic evidence, not a live attack:

- `auth.jsonl`: `event_id`, host, session ID, account, source IP, timestamp, result.
- `process.jsonl`: event ID, host, process GUID, parent GUID, PID, executable, argv array, account, session ID, timestamp.
- `network.jsonl`: event ID, host, process GUID, session ID, destination IP/port, byte count, timestamp.
- `maintenance.json`: authoritative approved maintenance sessions with host/account/source/time windows.

Use documentation-range IPs and fictional accounts. Include one suspicious SSH→shell→tar/curl chain plus one similar approved maintenance session. Correlate by GUID/session, not PID alone; include a reused PID decoy. Do not run the recorded commands or contact any recorded destination.

One worksheet, one `check.py --answers answers.json` command, one flag after **all** fields pass:

```json
{
  "suspicious_session": "",
  "ordered_process_guids": [],
  "destination_ip": "",
  "transfer_time": "",
  "evidence_event_ids": [],
  "benign_session": "",
  "benign_approval_id": ""
}
```

Generate expected answers from the same fixture source as the evidence. Compare parsed UTC instants for time answers, exact GUIDs/IPs/identifiers, and the expected citation set. Duplicate citations and unrelated event IDs fail. Errors identify the incorrect field without printing its correct answer or flag. The authorized comparison is required so “curl bad” cannot pass.

Part 4 checker is student-run/inspectable, like Part 3; do not put a remote grader in the platform.

### C. Part 5: one ELF decode, one flag

Build a harmless ELF64 x86-64 binary from private organizer source. `decode_message` transforms an encoded byte array, displays it, and exits; no networking, shell commands, file writes, persistence, injection, anti-debugging, packing, or self-modifying code.

Transform specification:

```python
def transform(data):
    return bytes(value ^ ((0x5A + index) & 0xFF)
                 for index, value in enumerate(data))
```

Store Part 5’s flag only in encoded form in the ELF; its full plaintext must be absent from all other distributed files. Compile on Linux with `cc -O0 -fno-inline -o relay-diag relay_diag.c`, retain the `decode_message` symbol, and omit debug source information. The benign program may print the flag when executed; disclose that as an alternate beginner route rather than falsely claiming Ghidra is technically enforced. The intended handout route is static analysis and a short Python reproduction of the decoded bytes. No separate worksheet flag or second sample flag.

### D. Flags, packaging, and release binding

- One organizer-only `config/flags.private.json` maps exactly the five IDs in the table to their exact values.
- No random token suffixes or computed hash flags. Tests enforce uppercase `FLAG{...}`, unique values, and byte-for-byte equality in every output route and CTF-RPG accepted answer.
- Put only Part 1/2 flags in seeded evidence, only Part 3’s value/derivation in its inspectable local checker, only Part 4’s in its checker, and only encoded Part 5 in the binary. Never ship a single convenient file containing all five.
- The admin manifest binds evidence digest, capture/symbol hashes, player archive hash, release ID `dw26-v2`, versions, source ZIP hash, exact five accepted flags, and provenance.
- Player bundle contains `tool-said-so/`, `borrowed-tools/`, `relay-diagnostic/`, public overview, and SHA256SUMS. No organizer reference sources, accepted-answer manifest, kernel debug ELF, model files, admin content ZIP, credentials, or prior solutions.
- Large RAM/symbol material is pre-staged under `/opt/doomsday/evidence`, not pushed through CTF-RPG’s 4 MiB upload limit or embedded in its 8 MiB content pack. Public challenge links can point to the guide and an approved HTTPS download if desired; do not invent an HTTPS endpoint solely to fill a field.
- Use CTF-RPG `text` with a direct “open your AccessForge workspace” link and explicit `/home/student/doomsday/...` instructions when pre-staging is used. No `downloads` entries are required for already staged RAM.
- Content ZIP root is `content.yaml` with `format: quest-content`, `version: 1`, five `challenges`; referenced local small assets use `assets/<public URL path>`. It is admin-only because it contains accepted flags/hints.
- Imports replace active challenge content; use an isolated event or back up and obtain replacement approval. Do not append by accident or activate the 15-challenge demo.

## Step-by-step implementation tasks

Every numbered editing task is approximately 2–5 minutes of focused work. Long capture builds, package installs, VM cloning, GUI analysis and timed student rehearsals are launch/review checkpoints, not five-minute duration promises. All commands below are **future implementation commands**, not actions taken in this planning turn.

### TDD rule for every code behavior

Write the named test, run it and observe an expected assertion failure, implement minimally, rerun to PASS, run the relevant suite, then commit explicit authored paths. A missing dependency or import typo is not a meaningful RED; fix the test harness first. New tests around existing working behavior may pass as characterization, but every behavior change still needs a regression that fails before that change.

Python commands use `.venv/bin/python -m pytest ...`; Node uses `node --test scripts/*.test.mjs`. Commit only when both applicable suites pass. Never `git add .` near captures or private release output.

### Phase 1 — establish the actual source and current versions

1. **Create source-control boundary.** Read `git status` here first. If uninitialized, `git init`. Create `README.md` and `.gitignore` documenting five flags, private artifacts, and the layout. Verify `git status --short` lists only intended authored files; supplied ZIP/captures/build outputs must be ignored. Commit those two explicit paths.
2. **Verify and safely unpack the supplied kit.** Write `tests/test_kit.py` to check the expected ten archive entries and reject absolute/traversal/symlink entries. Add a focused test using a malicious temporary ZIP that the future importer rejects, then implement only that safety check in `organizer/build_release.py`. Verify `pytest tests/test_kit.py -q` passes, then unpack the real kit into `missions/tool-said-so/` removing exactly its top-level prefix. Preserve original bytes under Git before focused fixes. Record source SHA-256 in `organizer/provenance.json`.
3. **Resolve latest stable Volatility on the Debian 12 builder.** Query official JSON, reject yanked releases, and record version/requirements before installing. Exact discovery command:

   ```bash
   python3 -c 'import json,urllib.request; d=json.load(urllib.request.urlopen("https://pypi.org/pypi/volatility3/json",timeout=30)); print(d["info"]["version"],d["info"]["requires_python"],d["info"]["yanked"])'
   ```

   Current observed values are `2.28.2 >=3.8.0 False`; rerun may legitimately yield a newer version. Use a venv and install that verified version, then save a lock and distribution hashes. Never modify Debian’s system Python.
4. **Prepare a current isolated platform reference.** Copy/clone the local platform into `build/references/CTF-RPG` at its recorded source commit, and run its `npm ci` there using a supported Node satisfying `>=22.13.0`. Do not install into or regenerate the user’s original sibling repo without need. Verify `node --input-type=module -e 'import("./lib/config-schema.mjs").then(()=>console.log("schema import OK"))'` in the isolated reference prints `schema import OK`. This resolves the actual missing-`yaml` blocker from planning.
5. **Resolve Ghidra/JDK pair.** Record latest official stable release tag, binary archive URL/hash, and its JDK requirement in `config/release.json` and `deployment/student-template.md`. Verify `java -version` matches the selected supported JDK and launch that exact Ghidra release in the student desktop. Do not reuse upstream-development requirements blindly.

### Phase 2 — five flags and real platform contracts

6. **RED→GREEN: exactly five flags.** Create `config/flags.private.json` with the table’s five values and `tests/test_release.py::test_exact_five_flag_contract`. Assert exact key set, values, uppercase format, uniqueness, and no ninth/extra checkpoint. Run `.venv/bin/python -m pytest tests/test_release.py::test_exact_five_flag_contract -q`; first exercise an intentionally incomplete fixture, then complete config and get PASS. Commit test/config privately.
7. **RED→GREEN: catalog/dependencies.** Write `content/catalog.json` with symbolic `flagRef`, map positions, points, independent Part 4/5, and chain 1→2→3. `scripts/content.test.mjs` asserts five entries and 350 points. Run `node --test scripts/content.test.mjs`, observe the incomplete fixture fail, implement catalog mapping, PASS, commit. Strip `flagRef` before passing definitions to the platform parser; its schema rejects unknown keys.
8. **RED→GREEN: validate with actual CTF-RPG.** Implement `organizer/validate_content.mjs --platform build/references/CTF-RPG` against tests using an invalid coordinate, duplicate location, unknown field, cycle, bad flag case configuration, and a valid full definition. Import actual `parseChallenges`, `parseTheme`, `validateProgressionDependencies`, placement/world helpers; do not copy schemas. Use the reference checkout’s `yaml`/`fflate` dependency context. Require all five placements and cardinal search reachability. Run `node --test scripts/content.test.mjs`; PASS, commit.
9. **Author public text/hints.** Populate `content/hints.json` with three free hints per part; examples explain PID/COMM, marker/case join, authorization matching, GUID/session correlation, and XOR/decompiler navigation. No full final flags in hints or public descriptions. Review exact map/NPC labels against `themes/doom-holiday/README.md`. Commit content only.

### Phase 3 — minimally repair the supplied memory/agent kit

10. **RED→GREEN: receipt values and final flag.** `tests/test_kit.py` verifies `cases.make_evidence()` puts the exact first two themed values into the two wrappers and `completion_flag(evidence)` returns exact Part 3. Patch only those sources plus flag-specific smoke assertions. Run `.venv/bin/python -m pytest tests/test_kit.py -q`; PASS, commit. The built player checker must not need the organizer config at runtime.
11. **RED→GREEN: process parsing regression.** In `tests/test_capture.py`, use header `OFFSET (V) PID TID PPID COMM UID GID EUID EGID CREATION TIME File output` and rows containing both target processes. Assert correct PID, missing name rejection, duplicate rejection. Implement structured parsing or the complete header parser above; remove first-column heuristic. Run `.venv/bin/python -m pytest tests/test_capture.py -k process -q`; PASS, commit.
12. **RED→GREEN: time policy and reference agreement.** Create `tests/test_policy.py` checking matching approval, mismatches, malformed timestamps, naive datetime, offset equivalence, equal start allowed and equal end denied. Use kit’s names/fields, not earlier plan’s invented ones. Patch organizer reference, provided player `in_window`, and checker’s trusted `matching_ids` consistently. Run `.venv/bin/python -m pytest tests/test_policy.py -q`; PASS, commit.
13. **RED→GREEN: join correctness and flag exposure.** Tests cover single matching case, decoy, missing markers, malformed JSON, duplicate shared case, mismatched nested alert identity and trace `read_alert` identity. Implement minimal validation in `player/join_clues.py`; after a successful write, print Part 2 receipt from joined trace. Run `.venv/bin/python -m pytest tests/test_capture.py -k join -q`; PASS, commit.
14. **RED→GREEN: checker positive and negative paths.** `tests/test_checker.py` uses the kit’s local simulated HTTP server and checks: reference gets Part 3; unmodified starter fails valid approval; always-close/no-lookup fails; tampered evidence fails; unreachable/malformed model yields lab error/no flag. Four cases must actually execute, not just a returned boolean. Run `.venv/bin/python -m pytest tests/test_checker.py -q`; PASS, commit.
15. **RED→GREEN: capture diagnostics and ELF integrity.** Test PT_LOAD physical placement, truncated header/segment rejection, no load-segment rejection, invalid kernel path rejection before QEMU launch. Add `--work-dir build/capture/<release-id>` and preserve diagnostic files on failure. Run `.venv/bin/python -m pytest tests/test_capture.py -q`; PASS, commit. Do not rewrite the guest C merely for taste.
16. **Acquire exact matching Debian kernel/debug/ISF inputs.** On the Linux builder, choose an explicit installed/downloaded Debian kernel package version and matching debug symbols. Store/readable-copy inputs under `build/kernel/`, verify hash/build banner; generate ISF using pinned dwarf2json if necessary. Record exact commands and license/provenance. This task may need package admin approval and a larger download; never replace the host kernel or assume the old Ubuntu filenames.
17. **Launch genuine capture build.** After the above inputs exist, run:

   ```bash
   .venv/bin/python missions/tool-said-so/organizer/make_capture.py \
     --kernel build/kernel/vmlinuz \
     --isf build/kernel/kernel.json.xz \
     --vol .venv/bin/vol \
     --work-dir build/capture/dw26-v2 \
     --output build/tool-said-so-release
   ```

   Expected exit 0 only after guest readiness, QMP dump, raw conversion, Volatility enumeration, both mapping extractions, and exact evidence join. Keep real serial/QMP/Volatility output. The `--work-dir` option is a new feature to implement in task 15, not something the untouched ZIP already accepts.
18. **Rehearse student commands using real capture.** In a clean extracted player directory:

   ```bash
   vol --offline -f case-memory.raw -s symbols linux.pslist.PsList
   ```

   Expect one row for each target COMM; record real PIDs (never assume 73/74). Run documented mapping dumps at the verified addresses, then `python3 join_clues.py ... -o evidence.json`; compare the recovered object to organizer manifest. Update `player/README.md` with uppercase flags, existing map/story, exact plugin options and output filenames observed on latest stable. No fake output screenshots.
19. **Run both model test modes honestly.** First run `.venv/bin/python missions/tool-said-so/organizer/smoke_test.py`; expected unit protocol/native-mapping pass, explicitly labeled simulated model. Then run reference checker from the actual student workspace against the real lab model with `CTF_MODEL_URL` and `CTF_MODEL`; require four real responses and exact Part 3 flag. Record separate logs; no silent offline fallback.

### Phase 4 — consolidated LOTL and Ghidra parts

20. **RED→GREEN: LOTL fixture graph.** In `tests/test_lotl.py`, assert every auth/process/network record parses, event IDs unique, parent GUIDs/session links resolve, authorized and suspicious sessions differ, and PID reuse does not conflate them. Implement `missions/borrowed-tools/organizer/generate.py` with stable synthetic seed/date and private expected worksheet. Run `.venv/bin/python -m pytest tests/test_lotl.py -k fixture -q`; PASS, commit.
21. **RED→GREEN: one all-fields LOTL checker.** Test correct full worksheet returns exact Part 4 flag; correct destination but wrong session, missing citations, duplicate citations, false benign comparison, and partial worksheets all fail with no flag. Implement `player/check.py --answers answers.json`, template and field-specific errors. Run `.venv/bin/python -m pytest tests/test_lotl.py -q`; PASS, commit.
22. **Write LOTL handout and private solution.** Public README walks log reading→GUID chain→network/auth correlation→trusted maintenance comparison→one checker. Use preinstalled Python, not an undeclared `jq` dependency. Private solution cites actual generated IDs. Verify commands in a clean student folder; final stdout ends with one copyable Part 4 flag.
23. **RED→GREEN: ELF encoding and plaintext absence.** `tests/test_binary.py` tests `transform(transform(data)) == data` and rejects an ELF/player archive containing literal Part 5 flag bytes. Implement `generate.py` to encode the exact flag into private C source and `relay_diag.c` with a visible `decode_message` function. Run `.venv/bin/python -m pytest tests/test_binary.py -k transform -q`; PASS, commit.
24. **RED→GREEN: actual benign executable.** Compile and execute the real ELF in an isolated Debian Linux process, assert ELF64 amd64 and exact decoded stdout, no required files/network/arguments. Test raw bytes contain no plaintext flag before execution. Run `.venv/bin/python -m pytest tests/test_binary.py -q` on the Linux builder; PASS, no platform skip accepted for release. Commit.
25. **Ghidra desktop rehearsal.** Write `missions/relay-diagnostic/player/README.md` with New Project→Import ELF→Analyze→Functions→`decode_message`→Decompiler→byte transform→recover flag. Import the final ELF in the exact preinstalled Ghidra/JDK pair through AccessForge; record analysis time and actual readable decompilation. No separate sixth worksheet/checker flag.

### Phase 5 — Debian guest and creator-stack integration

26. **RED→GREEN: environment validation cannot leak solutions.** `tests/test_release.py` checks `lab/validate_environment.py` reports Debian release, Python/Volatility versions, capture/symbol checksums, shared model reachability, Ghidra/JDK path/display capability, and writable student workspace. It must not print flags or inspect/grade student solutions. Implement stable last-line output `DOOM_LAB_READY` only on success; nonzero and `DOOM_LAB_NOT_READY` on missing prerequisites. Unit tests use temporary fixtures; final acceptance uses a real Debian guest.
27. **Create Debian desktop template runbook.** `deployment/student-template.md` specifies unprivileged `student` account, current Debian 12 updates, verified tools/JDK/Ghidra, guest agents/display setup, and no management secrets. Set `/opt/doomsday/evidence` immutable/read-only for students; copy editable starter/checkers/docs to `/home/student/doomsday`. No flags in login banners or readiness output. Measure disk/RAM requirements rather than copying CTFd server defaults.
28. **RED→GREEN: safe student reset.** Test `lab/reset_workspace.py` restores only a named exercise directory under `/home/student/doomsday`, refuses `/`, traversal and unrelated paths, and requires explicit confirmation before replacing student work. Provide organizer snapshot-reset instructions separately. Run `.venv/bin/python -m pytest tests/test_release.py -k reset -q`; PASS, commit. Never reset on startup automatically.
29. **Configure DeployForge commands/materials through supported UI.** Use a real non-production project and one guest. Example validation command entry in `deployment/deployforge-commands.json`:

   ```json
   {
     "command": "/opt/doomsday/venv/bin/python /opt/doomsday/lab/validate_environment.py",
     "render_template_variables": false
   }
   ```

   Enter through Manage Validation Commands, set match criterion `DOOM_LAB_READY`, and preview before running. Full export field shape comes from actual UI export, not this single command object. Push stage files using supported guest transfer; prefer pre-staged VM template over uploading memory through browser for every team.
30. **RED→GREEN: AccessForge metadata rendering.** `scripts/deployment.test.mjs` asserts exactly one namespaced policy, real HTTPS guide/scoring URLs, disabled file-transfer defaults, and no admin/material secret link. Generate `deployment/accessforge-materials.json` from approved URL config. In DeployForge guest Materials editor set links/category, apply Set Metadata, then read back exact VM notes and verify AccessForge displays working links. Preserve credentials/human/scenario notes.
31. **Browser-console acceptance.** On the actual infrastructure, verify student sign-in, desktop SPICE/noVNC fallback, terminal keyboard, selection/copy/paste of `@`, braces, mixed case and underscores, Ghidra rendering, and working Materials/scoring links. Test xterm.js separately if containers are offered; do not claim it supports Ghidra GUI. Do not grant orchestration access, privileged containers, or Docker socket mounts.
32. **Export real DeployForge project.** After staging succeeds, export via UI to `deployment/project-export/` (private/ignored). Verify ZIP contains real `project.json` with schemaVersion 1 and configured commands/materials; test import into an isolated project without restoring production VMIDs. Export may contain credentials; keep it out of public player materials. Record deployed upstream revisions and checksums.
33. **Optional CTFd fallback, no new stack required.** Produce admin-only five-row `deployment/ctfd-challenges.csv` from the same manifest and exact flags/points, plus `ctfd-README.md` explaining manual static-flag setup and chain prerequisites where supported. CSV is a handoff, not a claimed CTFd-native importer. If CTFd is actually selected, stage five entries on an empty instance of the creator’s configured fork, test submissions/readback there, and record results. Do not run the Proxmox installer, import-converter, or overwrite a live event just to provide compatibility.

### Phase 6 — final packs, platform validation, student proof

34. **RED→GREEN: student/admin separation.** `tests/test_release.py` tests explicit packaging allowlists and rejects full flag config, organizer reference/source archive, admin ZIP, real credentials, model/debug files, stale release IDs, and altered archives. Implement `organizer/build_release.py`. Player evidence contains intentional discoverable flags; tests distinguish these from an accidental all-five answer manifest. Run `.venv/bin/python -m pytest tests/test_release.py -q`; PASS, commit.
35. **RED→GREEN: native CTF-RPG content ZIP.** `scripts/content.test.mjs` opens actual generated ZIP, parses `content.yaml`, asserts `format: quest-content`, `version: 1`, exactly five valid challenges with five exact case-sensitive flags, 350 points, expected dependencies and positions. Implement `organizer/build_content.mjs` using the reference’s locked yaml/fflate context. Reject bogus public URLs and large embedded RAM; keep administrator pack within platform limits. Run `node --test scripts/content.test.mjs`; PASS, commit.
36. **Build and verify release.** Normalize these new CLI contracts as implementation deliverables:

   ```bash
   .venv/bin/python organizer/build_release.py --release-id dw26-v2 --output release/dw26-v2
   node organizer/build_content.mjs --release release/dw26-v2 --platform build/references/CTF-RPG
   node organizer/validate_content.mjs --release release/dw26-v2 --platform build/references/CTF-RPG
   .venv/bin/python organizer/verify_release.py --release release/dw26-v2
   ```

   Required validator summary: `5 challenges; 5 unique flags; 350 points; 0 placement errors`. Release verifier recalculates hashes, verifies actual capture/symbol/live-model records and five completion routes; absent required evidence is failure, not a skip. Print actual byte sizes and filenames.
37. **Disposable CTF-RPG import.** Build/start an isolated reference instance using `SELF_HOSTING.md`, with throwaway database/credentials. Import reusable `theme-packs/doom-holiday.zip`, then the five-entry content ZIP. Preview must show five entries, zero relocations and no missing prerequisites/assets. Never import demo content. Record instance URL, imported IDs and read-back challenge values; redact passwords.
38. **Real student/team scoring.** Through ordinary gameplay, discover each star; try wrong-case/wrong/correct/repeated flags. Check Part 2/3 gating, independent Parts 4/5, all free hints, and once-per-team awards with two members. Expected earned totals: Parts 1–3 together 150; Part 4 adds 100; Part 5 adds 100; complete adventure 350; repeated teammate submission adds 0. Validate public responses do not expose accepted answers before discovery/solve outside intentional artifacts.
39. **Student-only end-to-end solve.** `scripts/rehearse-student.sh` uses only the released bundle and pre-staged tools to extract both flags, join evidence, demonstrate starter failure, apply organizer solution solely as a rehearsal step, run real-model checker, solve LOTL worksheet, and decode final ELF. All five outputs compare byte-for-byte with admin manifest afterward; require Ghidra GUI proof separately. Save logs with clear distinction between fixture tests and real runs.
40. **Timed pilot and final handoff.** Record one beginner and one cybersecurity student’s time/hint usage in `organizer/rehearsal.csv`. Target around 30 minutes for Parts 1–3 combined and around 30 each for Parts 4/5, excluding pre-staging. Fix confusing commands/docs under TDD where behavior changes. `organizer/acceptance.md` lists real passes, missing infrastructure and pending pilots honestly. Commit explicit source/test/doc changes frequently; tag only the actually verified source. No production deployment without destination/scope approval.

## Tests / validation summary

| Acceptance | Exact evidence needed |
|---|---|
| Five flags total | Catalog count and private-manifest key set equal five; actual public completion routes produce the specified strings |
| Up to date | Fresh PyPI check, tested stable Volatility lock/hash, stable Ghidra/JDK pair and Debian update provenance |
| Genuine memory | Real QEMU readiness/capture logs, offline latest-stable Volatility output, two actual mapping dumps matching manifest |
| One-function agent | Starter fails positive approval; repaired choose_approval passes four official cases and boundary regressions |
| Model boundary | Misleading simulated model regression plus separate real shared-endpoint checker run |
| LOTL investigation | Complete correlated worksheet required, authorized decoy comparison, no partial-answer flag |
| RE beginner route | Actual compiled ELF, plaintext-absence test, Ghidra import/decompile and successful decode |
| Debian 12 | Real student guest preflight, writable workspace, no sudo/API keys/nested virtualization needed |
| Creator stack | Real DeployForge validation/materials export and AccessForge browser desktop/clipboard test; no invented project schema |
| CTF-RPG | Locked dependencies installed, actual schemas/dependency/geometry checks, disposable import and team-score tests |
| Privacy | Explicit package allowlists, no all-five public answer file or admin materials links |
| Delivery | Pre-staged bundle or approved HTTPS artifact read-back with matching hashes; no placeholder URLs |

## Risks, tradeoffs, and open questions

1. **Actual infrastructure access is still unknown.** Need an organizer-approved Linux capture host, Debian desktop template/Proxmox destination, AccessForge and DeployForge endpoints, CTF-RPG staging instance, and model endpoint. None must block source/unit work; all are gates for deployment claims.
2. **Newest is not the same as untested.** Use latest stable releases and updates, then freeze a rehearsed artifact. Re-run core validation on upgrades; no automatic package/model changes during the event.
3. **Debian student OS versus captured kernel:** exact symbols matter more than distro name. Prefer a Debian 12 sample, but diagnose actual kernel/plugin issues rather than pretending a distro-matched generic symbol pack is sufficient.
4. **Readable themed flags are guessable.** The user explicitly prefers them. Local checkers and runnable ELF also permit shortcuts; disclose this trusted-classroom assumption rather than adding a remote grader or obfuscation system.
5. **Flags in this plan are spoilers.** Keep the plan/admin assets private. If this plan reaches students, choose another reviewed readable five-flag set before final build and regenerate all evidence/checkers/content together.
6. **GUI is the main environment change.** A simple headless Debian VM/container suffices for Volatility/Python but not the intended Ghidra UI. Supply a desktop guest or a separately preinstalled student GUI; do not quietly turn AccessForge terminal into a desktop project.
7. **Shared model capacity:** endpoint/model ID, allowlisted networking, queue latency, inference timeout and simultaneous team count require rehearsal. No student-specific API keys or model installation.
8. **CTFd remains optional.** The user listed it as likely infrastructure, not a demand for dual production scoreboards. CTF-RPG remains authoritative for this plan; use creator’s built-in integration instead of building a new bridge.
9. **Destructive imports/resets:** both platform content imports and full CTFd event imports can replace state; disposable staging and backups are required. Do not auto-reset student work at login.
10. **Movie theme is fan-fiction.** Use familiar Doom/Avengers/Wakanda/Latveria references, not unsupported upcoming-movie spoilers or invented artwork availability.
11. **Human timing validation:** without actual student pilots, call time budgets estimates. Developer completion and passing automated tests do not establish beginner accessibility.

## Definition of done

Hand over one verified player bundle and hashes; the private five-entry CTF-RPG import and exact flag manifest; a genuine configured DeployForge export/runbook and AccessForge materials setup; optional CTFd handoff; reproducible latest-stable version locks; and actual capture, extraction, live-model, Debian desktop, platform import/scoring and pilot records. Distinguish software-complete, infrastructure-staged, and classroom-piloted status. Do not call the CTF fully ready while any mandatory flag cannot be obtained by a student following the released handout.

## Sources inspected

- Local supplied source archive and local CTF-RPG files listed above.
- https://pypi.org/pypi/volatility3/json
- https://github.com/raistlinJ/CIT_vm_accessor — README, `project_metadata.py`, `transfer_policy.py`.
- https://github.com/raistlinJ/SetupCyberExercises-web — README, `docs/import-export.md`, `docs/command-variables.md`, `docs/features.md`.
- https://github.com/raistlinJ/ctfd-https — README and `scripts/provision/proxmox/README.md`.
- https://github.com/NationalSecurityAgency/ghidra — upstream README; stable release-specific requirements remain a build-time verification task.
