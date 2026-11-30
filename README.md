# Doomsday CTF — organizer repository

## Challenge sets

- **Existing five-challenge set:** the current source, guides, builders, and release workflow remain in their existing locations. See [sets/existing-five/README.md](sets/existing-five/README.md) for a map.
- **Expanded event set:** build and rehearsal instructions for fifteen scored steps and five optional challenges are in [sets/fifteen-challenges/](sets/fifteen-challenges/README.md).

The existing builders and release artifacts are for the five-challenge set; do not assume they include the proposed set.

Five beginner-to-undergraduate CTF checkpoints in CTF-RPG’s **Doom’s Winter Dominion** world: two guided memory extractions, one Python agent authorization repair, one living-off-the-land evidence investigation, and one benign Ghidra executable decode. All 350 points are scored through flag submission in CTF-RPG. No connection to Blue Cheese or CyberRIG.

## Classroom target: the organizer’s Kali desktop

For the event, use the student archive on the organizer’s x86-64 Kali desktop. It includes offline Volatility and a deterministic training simulator. Open the box’s existing Ghidra from Kali’s application menu; the archive does not bundle or install Ghidra or Java. CTF-RPG is separately hosted. **[AGENT_SETUP.md](AGENT_SETUP.md)** describes earlier Debian/VMware provisioning, not the Kali classroom setup.

The organizer/agent provisions the environment first, creates separate admin/student accounts, imports the five challenges, and verifies readiness. You then use only the student account, browser, and the exercises in the extracted student bundle. Do not read organizer solutions if you want an unspoiled solve.

## Important artifact distinction

- `release/Doomsday-CTF-Organizer-Verified-Private.zip`: private organizer handoff. Start with `READ-ME-FIRST-PRIVATE.md`; give students only `01-Student-Lab/student-lab.zip` from inside it. Earlier organizer ZIPs contain superseded challenges or instructions.
- `release/student-lab.zip`: standalone builder output with player-only material, including real RAM evidence and symbols. Do not put the large raw image into Git history.
- `release/admin/content.zip`, `theme.zip`, and private manifest: organizer-only CTF-RPG import. Never share these with students.
- Source files under `missions/*/organizer/` and plans contain spoilers. Use a **private repository** if you push the source to GitHub. Never commit generated passwords or `.env` files.
- A source clone alone does **not** include ignored release assets. Copy/download `student-lab.zip` before provisioning, or rebuild the genuine capture using the documented Linux builder.

## Model modes

The standard self-contained rehearsal uses an **explicit deterministic training simulator**, not an LLM. It deliberately recommends closing alerts so the repaired code must independently check authorization. It needs no API key, GPU, model download, or internet during play. There is no silent fallback when a real model fails.

A real OpenAI-compatible local model is supported by configuring `CTF_MODEL_URL` (ending in `/v1`) and `CTF_MODEL`; the checker already uses the same API. Install model weights separately on a host with sufficient RAM/GPU. Real-model rehearsal must be reported separately from simulator success.

## Development / verification

Python 3.11+ and a supported Node (24 LTS recommended) are needed. The pinned CTF-RPG reference is recorded in the release manifest. In an isolated reference checkout, `npm ci && npm run build:selfhost` builds the platform. It may warn about large frontend chunks; warnings are not test results.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-organizer.txt
.venv/bin/python -m pytest tests -q
node --test scripts/content.test.mjs
node organizer/platform.mjs
```

Set `CTF_RPG_ROOT` if your isolated platform checkout is not `build/references/CTF-RPG`. `organizer/platform.mjs` uses that checkout’s **actual** parsers, geometry and locked ZIP/YAML dependencies; it does not fork the schema.

`organizer/seed_platform.mjs` imports the paired theme/content into a fresh instance, creates a student and reads back the exact five flags. It refuses replacing edited content unless the organizer explicitly supplies `--replace`. It preserves existing account passwords. `scripts/rehearse-platform.mjs` solves and scores all challenges on an **isolated throwaway instance**; never run it against your student’s fresh event.

## Student learning and safety

Parts 1–3 take about 30 minutes combined; Parts 4 and 5 approximately 30 minutes each, subject to human pilots. Read the public handout from inside the prepared student workspace. The RAM image contains synthetic records captured from genuine guest RAM; logs are synthetic inert evidence; the ELF is benign. No attack, external scanning, code injection or real data exfiltration is performed.

Borrowed Tools checks the student's evidence answers locally and reveals its flag for submission to CTF-RPG. The local checkers are trusted classroom exercises, not anti-cheat mechanisms. Use the Kali desktop's preinstalled Ghidra to analyze the benign diagnostic; executing it normally does not reveal its flag.

See `VALIDATION.md` for actual tested results and outstanding device-specific checks.
