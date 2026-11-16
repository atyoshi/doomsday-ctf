# VMware deployment handoff

Use [AGENT_SETUP.md](../AGENT_SETUP.md) for exact guest commands, privacy boundaries and acceptance gates. This deployment is **standalone VMware + Debian 12 amd64 desktop**; older Proxmox/AccessForge/DeployForge sections in the historical plan do not apply.

## Preparation order

1. Human creates/imports the x86-64 VMware guest and ordinary `student` account. Existing Debian 12 amd64 desktop guests can be reused; do not reinstall unnecessarily.
2. In a private organizer workspace inside that guest, run `bash provisioning/bootstrap-guest.sh --dry-run`, then `--check`. Review `--resolve` output if connected to approved internet.
3. Authorize and run `sudo bash provisioning/bootstrap-guest.sh --apply`. This installs pinned isolated CTF-RPG and verified stable tool binaries, not on the VMware host. The default model is explicitly a rehearsal simulator.
4. Parent release/seed tools supply genuine memory/symbol artifacts, the private five-entry content/theme import, and a public `release/student-lab.zip`. Read the actual seeder's help and use `/root/doomsday-private/admin.env` privately; do not guess CLI flags or replace a used event.
5. Verify and stage only `student-lab.zip` using `provisioning/stage-student.py --archive release/student-lab.zip --sha256 "$APPROVED_STUDENT_SHA256"`, then repeat with authorized `sudo ... --apply`. Root-owned originals: `/opt/doomsday/sources/<sha256>`; writable copy: `/home/student/doomsday`.
6. Rehearse as student, log out admin, restore unsolved files, and deliberately take a ready snapshot. Do not automatically reset work on login or rerun.

## Deliberate networking

- Default browser location: guest desktop, `http://127.0.0.1:3000`.
- Scoreboard: `doomsday-rpg.service`; default rehearsal backend: `doomsday-simulator.service` at `127.0.0.1:8080`.
- Student shell: `source /opt/doomsday/lab.env`; model ID `training-simulator` is **not a real LLM**.
- Optional real CPU inference should use a distinct loopback port, e.g. 8082, with explicit env configuration; never silently recover failures via simulator.
- NAT without port forwarding is sufficient. Direct all-interface HTTP access requires explicit `--allow-host-access` and a deliberately restricted topology/firewall. No production/public deployment is implied.

## Acceptance still required on the other device

Record Debian/tool versions, genuine offline memory extraction, simulator four-case checks, optional real-model results separately, Ghidra GUI import/decompilation, exact five-content readback, ordinary-player dependency/scoring tests, data persistence and beginner pilot timings. Portable source tests and an HTTP homepage alone do not establish a playable VM.

No credentials, answer manifests, database backups, model weights or private admin packs belong in student material links. No published project download URL is known yet; transfer approved artifacts or use the parent's documented Linux source build rather than inventing a GitHub Releases URL.
