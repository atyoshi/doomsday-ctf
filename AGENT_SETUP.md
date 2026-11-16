# Standalone handoff: VMware → Debian 12 desktop → Doomsday CTF

**Audience: the setup agent and organizer, not the player.** This runbook supersedes the older plan's Proxmox/DeployForge/AccessForge deployment sections. None of those products, Docker, a hosted scoreboard, or a cloud account is required. The organizer prepares the VM; the user then plays through an ordinary, non-administrator account. Keep this source tree and organizer materials private.

## Scope and honest status

The executable bootstrap targets an **existing Debian 12 amd64 desktop VM**, not the VMware host. Running it with no arguments or `--check` is read-only. `--dry-run` is portable, performs no network calls, and does not create files. **Only `--apply` provisions the guest.** It will reject macOS, Windows, arm64, a different Debian version, a headless installation, or a guest without running systemd.

Portable tests and live upstream metadata discovery can be run on the source machine. They do **not** establish that VMware, the Debian desktop, Ghidra, the live model, or a complete student solve works. Record the actual destination-VM results before saying “ready to play.” The memory builder and release/content tools are separate components; missing real RAM/symbols or a failed model is a blocker, never permission to manufacture a fixture release.

## 1. Create or import the VM manually on the OTHER device

VMware products have different interfaces and licensing. There is deliberately no purported universal `vmrun`/API provisioner.

1. Use an **x86-64 VMware host** with Workstation or Intel-compatible Fusion. Apple Silicon Fusion does not normally run an amd64 guest via hardware virtualization; an ARM Debian guest is not this supported baseline. Use the intended x86-64 other device instead of silently changing the target architecture.
2. Obtain a Debian **12 amd64** installer from Debian's official archive/CD image service. Verify its signed checksum manifest using Debian's published signing keys before attaching the ISO. Do not choose the current default Debian download if it is a newer major release. Install available Debian 12 security/LTS updates; this script does not perform a full distribution upgrade or reboot.
3. New VM: Linux → Debian 12 64-bit (or closest supported Linux 64-bit profile), UEFI or BIOS supported by the installer, approximately **4 vCPUs, 8 GiB RAM, 60 GiB expandable disk**. These are starting allocations, not measured guarantees. Real kernel debug packages, capture build work and symbols can need substantially more space. For local CPU inference, start with **16 GiB guest RAM** if the physical host can spare it; do not overcommit the host.
4. Select **NAT**, no router port forwarding, no bridged/public network. Keep a host-only adapter optional. Disable shared folders and drag/drop unless deliberately needed to transfer this trusted project. Clipboard integration is a convenience, not a requirement. Nested virtualization is not required: the capture builder can use software QEMU, potentially slowly.
5. In Debian's installer select **Debian desktop environment + Xfce** (GNOME is also acceptable) and standard system utilities. Create a real organizer account with a password chosen privately by the human, and a separate ordinary `student` account. Do not invent a default password, put passwords in commands, enable passwordless root, or grant the player sudo. Use the organizer account/root console for preparation.
6. If importing an existing `.ova`/`.ovf`, use VMware's Open/Import flow, verify the supplied appliance checksum, then boot and inspect `/etc/os-release`, `uname -m`, desktop login, disk and free RAM. An imported VM is not automatically trusted or configured correctly. Choose “copied”/new network identity when cloning where VMware asks.
7. Boot the desktop and test keyboard, terminal, display resizing and the browser. Take a **clean Debian** snapshot. Patch/finish setup before taking the later **ready-to-play** snapshot. Do not restore a snapshot automatically at login; it destroys player work/progress.

Transfer the project privately into the guest using an organizer-controlled transfer method. An attached ISO or temporary VMware shared folder is sufficient; disable the share after copying. The guest project directory can be any private organizer workspace, for example `~/doomsday-ctf`. Do not assume the source Mac's `/Users/...` path exists on this device. The player should receive only the public release, not this entire tree or the original organizer ZIP.

## Fast path for the setup agent

After creating the Debian 12 amd64 desktop and ordinary OS account `student`, transfer the **organizer transfer bundle** privately and extract it into the organizer's home. It includes the real `release/student-lab.zip` and administrator packs—do not give that entire bundle to the player.

From the extracted repository root, run inside the guest:

```bash
bash provisioning/bootstrap-guest.sh --dry-run
bash provisioning/bootstrap-guest.sh --check
sudo bash provisioning/bootstrap-guest.sh --apply
python3 provisioning/finish-lab.py --dry-run
sudo python3 provisioning/finish-lab.py --apply
```

The finalizer verifies the student archive's manifest hash, imports the exact theme/five challenges through the real API, reads them back, creates the **game** student login, and stages only public files under `/home/student/doomsday`. It refuses edited event replacement and preserves an existing same-release workspace. Its game credentials remain in `/root/doomsday-private/admin.env`; the setup agent should provide only the student login privately. The Debian OS login is separate. Before handing over, log out of admin browser sessions and follow the desktop acceptance checklist below. No VMware appliance was generated or tested automatically on another device.

## 2. Inspect first, then explicitly install inside the guest

From the transferred project root:

```bash
bash provisioning/bootstrap-guest.sh --dry-run
bash provisioning/bootstrap-guest.sh --check
# Optional: network-only metadata lookup, no downloads/install/file writes:
bash provisioning/bootstrap-guest.sh --resolve
```

`--check` verifies the guest baseline, not a completed event. If `python3` itself is absent, install it through the Debian installer/package manager first. In the graphical Debian guest, with organizer authorization:

```bash
sudo bash provisioning/bootstrap-guest.sh --apply
```

Default reviewed CTF-RPG revision: `9dd8e4d8b869d0811071bdbeaab6a11184438614`. To substitute a reviewed revision, pass `--ctf-ref` with a full lowercase 40-character commit ID, not `main`, a guessed tag, or a placeholder. The upstream URL is fixed to `https://github.com/raistlinJ/CTF-RPG.git`.

### What apply actually changes

- APT metadata and guest packages: Python/venv, compiler/build tools, CMake, QEMU/cpio, inspection utilities, required GUI libraries and `open-vm-tools`/`open-vm-tools-desktop`. No host changes, no distro upgrade, no system-Python pip installs, no firewall flush, no VMware manipulation.
- `/opt/doomsday/downloads/`: HTTPS vendor archives checked against official SHA-256 values **before extraction**. Hash mismatch is fatal. Hashes supplied over the vendor's HTTPS API are integrity checks, not independent GPG verification or a guarantee of upstream trust.
- `/opt/doomsday/toolchain-lock.json`: freshly resolved stable Volatility wheel, official stable Ghidra binary, that release's documented JDK major, compatible Adoptium Temurin JDK, and latest Node **24 LTS** patch. Node meets CTF-RPG's `>=22.13.0` minimum. Stable Ghidra's `GettingStarted.md` is read at the release tag; development-branch Java requirements are not used. If the guide/checksum format changes, setup fails closed for review.
- `/opt/doomsday/venv/`: isolated Volatility and test tools. The selected stable non-yanked wheel is SHA-256 verified, installed, version-compared and invoked. `pip-install.json` records dependency artifact URLs/hashes; `requirements-resolved.txt` records installed versions. Transitive dependencies resolve on first install, not a pretested fully hashed lock. Preserve reports/artifacts and freeze a rehearsed snapshot. This does not prove RAM/symbol analysis.
- Side-by-side `/opt/doomsday/node`, `jdk`, `ghidra`; no replacement of Debian's `node` or Java alternatives. `/usr/local/bin/vol` points to the venv. `doomsday-ghidra` supplies the selected `JAVA_HOME` and launches Ghidra. Existing unrelated `vol` is not overwritten.
- `/opt/doomsday/runtime/CTF-RPG`: dedicated pinned checkout, locked `npm ci`, supported `npm run build:selfhost`. Builds run as a dedicated non-login `doom-rpg` account, not root and not the student. This is the runtime checkout, distinct from the source-side `build/references/CTF-RPG` used by content tests.
- `/root/doomsday-private/`: mode 0700, generated random initial administrator credential files mode 0600 and private instructions. **No password is printed, supplied on the command line, placed in a public README, or copied into player materials.** `admin.env` is the private importer input. The platform `.env` is initially created mode 0600, then root-owned/group-readable only to `doom-rpg` (0640). The student must not belong to that group.
- `doomsday-rpg.service`: non-root systemd service, loopback by default, private SQLite/assets directory, `NoNewPrivileges`, read-only system filesystem except app data/service home. Setup enables/starts it, reads back HTTP 200 from the exact listener, and checks service state before writing `provisioned.json`.

Observed metadata during implementation was Volatility **2.28.2**, Ghidra **12.2** requiring **JDK 25**, Temurin **25.0.5+8.0.LTS**, Node **v24.22.3**. These are discovery results, not a claim of a completed Debian install. First apply resolves again; partial retries reuse the saved lock so they cannot silently change tool versions.

Official Ghidra asset: `ghidra_12.2_PUBLIC_20261016.zip`, SHA-256 `2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67`. JDK requirement is from the [12.2 tagged guide](https://github.com/NationalSecurityAgency/ghidra/blob/Ghidra_12.2_build/GhidraDocs/GettingStarted.md), not development HEAD. Other metadata sources: [PyPI](https://pypi.org/pypi/volatility3/json), [Ghidra releases](https://github.com/NationalSecurityAgency/ghidra/releases/latest), [Node index](https://nodejs.org/dist/index.json), [Adoptium](https://api.adoptium.net/).

A completed setup is idempotent for the same revision/bind/port: repeated `--apply` verifies the existing service and exact HTTP listener without rebuilding, rotating passwords or touching scores/student files. Changed configuration is rejected for explicit upgrade review. Partial failures preserve downloads/lock/unpack work. Inspect retained files; `.unpack` or an existing platform `.env` deliberately blocks blind retry. Restore the clean snapshot or repair only the reviewed failed step. For upgrades, snapshot/stop/back up SQLite plus `data/pack-assets`, test in a new guest and repeat acceptance. Never delete SQLite to fix authentication; changing initial `ADMIN_PASSWORD` does not reset an existing account.

## 3. Decide how the student reaches the game

**Preferred:** use the browser inside the VMware desktop: `http://127.0.0.1:3000`. Loopback remains private even while the guest has NAT internet for downloads. Do not assume the physical host's `localhost` points to the VM.

Alternative: an explicit SSH local tunnel, if the organizer has separately enabled and secured guest SSH:

```bash
ssh -N -L 3000:127.0.0.1:3000 ORGANIZER@GUEST_ADDRESS
```

Open `http://127.0.0.1:3000` on the physical host. This example is not a real destination; replace the account/address and never put a password in the command. The bootstrap installs an SSH client, not an exposed SSH server.

For deliberate direct host access, choose **before first apply**:

```bash
sudo bash provisioning/bootstrap-guest.sh --apply --bind 0.0.0.0 --allow-host-access
```

This exposes HTTP on every guest interface, not just VMware's host-only network. Restrict it with VMware NAT/host-only topology and a deliberately configured guest firewall to the physical host's actual address. Do not enable bridged networking, public port forwarding, or send real admin credentials over untrusted HTTP. For shared/untrusted networks put an approved HTTPS reverse proxy in front, restore loopback backend binding, set the app's exact `PUBLIC_ORIGIN` and `SECURE_COOKIES=true`, then restart/read back. A different unprivileged port is available via `--port 1024..65535`. The bootstrap does not silently open firewall rules or issue certificates.

## 4. Default rehearsal simulator; optional real model

The bootstrap copies the parent's trusted `lab/simulator.py` to **`/opt/doomsday/src/lab/simulator.py`** and starts `doomsday-simulator.service` as the separate unprivileged `doom-model` account:

```text
/opt/doomsday/venv/bin/python /opt/doomsday/src/lab/simulator.py --host 127.0.0.1 --port 8080
```

This is explicitly a **deterministic rehearsal simulator, not an LLM**. Provisioning reads back a real HTTP completion from the simulator without claiming live-model inference. Student shells select it explicitly with:

```bash
source /opt/doomsday/lab.env
```

The root-owned, public nonsecret file contains `CTF_MODEL_URL=http://127.0.0.1:8080/v1` and `CTF_MODEL=training-simulator`. Missing/unavailable services must fail with a lab error/no flag. There is **no silent fallback** from a failed real model to the simulator. The default simulator is sufficient for classroom authorization-policy rehearsal; record the mode in logs. A genuine model is optional.

### Optional approved endpoint or local model

The kit consumes **`CTF_MODEL_URL`** (OpenAI-compatible base ending `/v1`) and **`CTF_MODEL`**. It sends ordinary `/chat/completions` JSON and receives text; the local Python subprocess protocol brokers agent tools. Provider-native tool-calling support is not required. Its current protocol does not send an Authorization header. An arbitrary ChatGPT login or a vendor API key alone is not a working lab model setup.

### A. Existing approved endpoint

Use an organizer-approved HTTPS endpoint that is accessible to this VM without distributing a key, or a loopback gateway managed privately by the organizer. If the provider requires a key, configure that key **outside the player environment**, in an authenticated private broker/proxy. Never embed it in the URL or modify public student files to contain it. The configuration helper intentionally has no API-key argument and rejects embedded credentials, query strings, non-loopback HTTP and malformed model IDs.

Run as the **student account**, filling approved actual values:

```bash
python3 provisioning/configure-model.py --url "$APPROVED_MODEL_BASE" --model "$APPROVED_MODEL_ID"
# Explicitly create a new 0600 file and perform a minimal REAL chat request:
python3 provisioning/configure-model.py --url "$APPROVED_MODEL_BASE" --model "$APPROVED_MODEL_ID" --probe --apply
source ~/.config/doomsday/model.env
```

The default command only validates and writes nothing. `--probe` makes a real HTTP request (may incur inference cost), never substitutes a mock. Basic chat is not proof all four agent cases pass. Existing configuration is not overwritten; errors redact service responses/URLs. Source only generated/reviewed env files. Do not source `/opt/doomsday/lab.env` after selecting the real model: that explicitly selects the simulator again. Run public helpers from a trusted organizer-provided copy rather than granting student access to the full private project.

### B. Optional local CPU model, only if resources and model behavior pass rehearsal

An external endpoint is not mandatory. An amd64 CPU can run a suitably licensed instruct GGUF through llama.cpp. It may be too slow for the class; measure actual recommendation/protocol behavior. No weights or guessed checksum are bundled. The default rehearsal simulator is separate and explicitly labeled.

1. In the guest organizer workspace, obtain llama.cpp from `https://github.com/ggml-org/llama.cpp`. Review an exact release/commit and record its ID; build that pinned source with `cmake -B build -DGGML_CUDA=OFF -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release` then `cmake --build build --config Release -j2 --target llama-server`. The bootstrap supplies the compiler/CMake. Do not blindly pipe a vendor shell installer into root. Consult that exact revision's server documentation if its options differ.
2. Obtain a tool-calling-capable instruct GGUF from its official publisher, with its license, model card, expected chat template, immutable revision, quantization, and **trusted publisher SHA-256**. Budget several GiB RAM plus context cache; a small Q4 model is a starting point, not guaranteed correctness. Do not compute a new checksum after an untrusted download and call that verification. Record provenance privately.
3. The following helper verifies the file checksum and GGUF header. With no `--run`, it prints a proposed command but starts nothing. Fill the three paths/values from your approved build/model; placeholders intentionally do not work:

```bash
python3 provisioning/serve-local-model.py --server "$LLAMA_SERVER" --gguf "$GGUF_PATH" --sha256 "$PUBLISHER_SHA256"
python3 provisioning/serve-local-model.py --server "$LLAMA_SERVER" --gguf "$GGUF_PATH" --sha256 "$PUBLISHER_SHA256" --port 8082 --run
```

It runs foreground CPU-only (`-ngl 0`), Jinja enabled, 8192 context, alias `ssh-triage-lab`. The example explicitly uses **8082** to avoid the default simulator on 8080. Configure `http://127.0.0.1:8082/v1` / `ssh-triage-lab` with `configure-model.py --probe --apply`, then source that env in a second shell. Stop with Ctrl-C; keep it open during checking. Real weights/inference are not installed or started by bootstrap. Checksum integrity is not behavior proof: require all four checker/reference cases and record mode. Failures never silently select the simulator.

## 5. Build and stage genuine content; keep organizer and player separate

Parent release supplies **`release/student-lab.zip`**, private **`release/admin/content.zip`**, and the reusable Doom holiday theme ZIP. No remote project origin/published release URL is known: **do not invent a GitHub Releases download URL**. Transfer verified artifacts from the builder or use the parent's actual Linux source capture/release workflow. For a later published release, choose a real immutable release and verify organizer-published hashes.

Genuine memory requires exact matching kernel/debug/ISF inputs. An empty `.raw`, synthetic renderer fixture, source ZIP or unrelated image is not a release. The real builder must verify both target processes, mapped-region dumps, matching alert/trace and symbols. Student activities need no root/nested virtualization. Do not replace the guest's running kernel for capture convenience. Missing RAM/symbols means **tools/platform staged**, not **playable CTF**.

The parent owns **`organizer/seed_platform.mjs`**. Run its actual `--help` and documented invocation rather than guessing flags. Provisioning exposes **`/root/doomsday-private/admin.env`** as private credential input, **`/opt/doomsday/runtime/CTF-RPG`** as runtime checkout, and **`http://127.0.0.1:3000`** as loopback base. Seed only a fresh disposable game, theme first/content second, then read back all five IDs/flags/locations. Never import demo content or overwrite a used event without backup and explicit permission. Upstream defaults are not this adventure.

Stage the **flat public ZIP** using its approved organizer-manifest hash:

```bash
python3 provisioning/stage-student.py --archive release/student-lab.zip --sha256 "$APPROVED_STUDENT_SHA256"
sudo python3 provisioning/stage-student.py --archive release/student-lab.zip --sha256 "$APPROVED_STUDENT_SHA256" --apply
```

The default validates without writing. Explicit apply requires root inside the Debian desktop guest and the ordinary `/home/student` account. Expected roots are `STUDENT_GUIDE.md`, `tool-said-so/`, `borrowed-tools/`, `relay-diagnostic/`, optional public `lab/`, `README.md`, `SHA256SUMS`. Traversal, symlinks, duplicate/private/unexpected roots are rejected. Builder allowlist/secrecy tests are still mandatory: arbitrary text cannot be proved secret-free by filenames alone.

Root-owned public originals are staged under **`/opt/doomsday/sources/<archive-sha256>/`**, files read-only to student. An independent writable copy is owned by student at **`/home/student/doomsday`**, so handout paths are `~/doomsday/tool-said-so`, `~/doomsday/borrowed-tools` and `~/doomsday/relay-diagnostic`. Same-release reruns preserve edits; unrelated or different-release workspaces are refused. There is no automatic overwrite/reset. Back up student work before an explicit manual reset; never copy the whole `release/` or project tree.

If a final release separates large memory/symbol artifacts, its builder must stage them read-only at `/opt/doomsday/evidence` and document exact public links. Provisioning never invents missing images/symbols.

Do not publish `.hermes/plans`, source ZIP, private flags/catalog, reference agent, expected LOTL answers, binary source, admin packs/manifests, databases, environment secrets, debug ELF, models or credentials. Organizer files elsewhere in the VM must be inside an organizer home/private directory that the student cannot read. This is a trusted classroom lab, not a secure proctoring environment: local checkers and executable diagnostic intentionally allow inspection/shortcuts. Never claim that all answers are cryptographically hidden from a determined player.

## 6. Rehearse, then hand over the ready snapshot

Do not start the student's timer while downloading/indexing/building. In the **ordinary student graphical session**:

- Verify `id` shows no sudo/doom-rpg membership; student cannot read `/root/doomsday-private`, platform `.env`, SQLite, admin packs or the private organizer project. Do not print credential files into shared terminal logs.
- Open `http://127.0.0.1:3000`, sign in as a **normal player**, choose appearance/team and verify all five adventure stars. Do not leave an admin browser session/cookie active when switching to student mode; use a separate browser profile or log out completely. Create the player's password privately through supported registration/admin UI.
- Check actual OS/Python/Volatility versions: `cat /etc/os-release`, `python3 --version`, `/opt/doomsday/venv/bin/python -c 'import importlib.metadata; print(importlib.metadata.version("volatility3"))'`. Preserve tool lock and real extraction output. Warm the symbols cache before play. The printed Volatility version alone is not capture validation.
- Run the published memory README commands on the **final** image/symbols offline. Identify PIDs by the header names, recover both mappings, join the real matching case. Do not copy PIDs or dump filenames from a different run.
- Against the explicitly selected simulator or optional real model, establish starter failure on authorized behavior, then reference success on all four cases in a private rehearsal copy. Record simulator versus real-model mode honestly; no fabricated logs. Restore unsolved starter; leave no reference or solved `evidence.json` in the student workspace.
- Complete the full LOTL worksheet locally; wrong/partial answers must not print a flag. Restore a clean worksheet after rehearsal.
- Run `doomsday-ghidra` **in the graphical student session**. Import the final `relay-diag` ELF, analyze, find `decode_message` in Functions, inspect readable decompilation/bytes. Confirm clipboard can copy braces, `@`, mixed case and underscores. Merely running headless analysis or `java -version` does not validate the GUI.
- Through normal gameplay test wrong and wrong-case flags, exact accepted flags, 1→2→3 gating, independent Parts 4/5, free hints, five unique completions, total **350** points and no duplicate scoring on repeat/team submission. Keep that rehearsal account separate from the actual student account; reset only the disposable rehearsal state deliberately.
- Check a restart preserves SQLite and imported assets. Take the **ready-to-play** snapshot with clean unsolved player files, pristine student score/account as intended, no admin session, warmed tools/model, and clear restore instructions. Do not clone an already solved player's state accidentally.

A setup report should state **tools installed / real memory verified / simulator rehearsed / optional real model rehearsed / Ghidra desktop verified / five-entry import verified / student scoring verified** separately, with paths to private logs. A missing required item remains a blocker. Estimated play time is about 90 minutes total, not an accessibility claim until a real student pilot exists.

## Troubleshooting and operational checks

```bash
sudo systemctl status doomsday-rpg --no-pager
sudo journalctl -u doomsday-rpg -n 80 --no-pager
curl --fail http://127.0.0.1:3000/ -o /dev/null
sudo systemctl restart doomsday-rpg
```

- Network/TLS/rate limit/download failure: retain diagnostics, check guest clock/DNS/CA package and approved internet connectivity. Do not bypass TLS validation, silently pin old tooling or switch to unofficial binaries.
- Port conflict: inspect `ss -ltnp` in the guest; stop only your own conflicting service or choose an explicit port on a fresh setup. The script does not kill unrelated processes.
- Service fails: inspect logs privately. Check exact Node version, app/data ownership, root `.env` group permissions and pinned build. Never `chmod -R 777` or run the app as root as a workaround.
- Ghidra won't open: use the VMware graphical console, the supplied launcher/JDK, check `DISPLAY`/Wayland session and free memory. A terminal-only SSH session is not a desktop. Re-login after installing open-vm-tools-desktop to test integration.
- Volatility has no symbols: compare the capture kernel banner/build identity to the provided ISF. Debian branding or a similar kernel version is not enough. Do not download an unrelated generic symbol pack as a fix.
- Model unreachable/tool-call errors: re-source the correct student's env, test a real request and inspect private server logs. Never mark the third flag accepted using a fake recommendation or bypass the checker.
- Backup/restore: stop the game before copying its SQLite files (including WAL/SHM as applicable) and `data/pack-assets`, or use the app's supported backup. Protect archives as organizer secrets. Restoring the whole VM intentionally discards subsequent work and scores.

## Agent instruction to paste on the other device

> Use the trusted transferred project and AGENT_SETUP.md. Inspect the VMware Debian 12 amd64 desktop guest. No host installs, AccessForge/Proxmox, guessed credentials, broad firewall changes, public exposure or Git commits. Run check/dry-run first; obtain authorization for guest apply. Prepare pinned isolated CTF-RPG, latest verified stable Volatility and release-specific Ghidra/JDK. Default Part 3 is explicitly the rehearsal simulator at /opt/doomsday/src/lab/simulator.py with /opt/doomsday/lab.env; real local inference is optional and never silently falls back. Use the parent's actual release/seed interfaces, root-private credentials, genuine RAM/symbols and exactly five challenges. Stage only student-lab.zip with its approved hash under /home/student/doomsday, preserving work. Rehearse extraction, mode-labeled four-case checking, LOTL, Ghidra GUI and normal-player scoring. Leave unsolved files, intended clean scores, no admin session. Report each acceptance gate truthfully; never fabricate evidence or call an untested VM ready.

## Source-side tests (no provisioning)

```bash
python3 -m unittest discover -s tests -p test_provisioning.py -v
bash -n provisioning/bootstrap-guest.sh
bash provisioning/bootstrap-guest.sh --dry-run
```

Tests cover CLI safety, host-binding consent, official release selectors, checksums, extraction rejection, private stable credentials, non-root service configuration, model URL redaction/configuration and CPU-launch opt-in. They use temporary fixtures for these contracts. They neither run APT/systemd nor prove VMware guest provisioning.
