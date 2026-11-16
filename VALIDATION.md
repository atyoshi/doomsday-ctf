# Validation report — Doomsday CTF dw26-v2

## Delivered and exercised

- Exactly **five** case-sensitive challenge flags and **350** maximum points in CTF-RPG’s reusable Doom-holiday theme.
- A genuine **256 MiB** QEMU Linux RAM capture with exact matching Linux symbols, not a JSON/log substitute. Guest: Debian `6.1.0-50-cloud-amd64`, package `6.1.176-1`. Real Volatility **2.28.2** offline process enumeration and both 4096-byte mapping extractions succeeded.
- The **final** `release/student-lab.zip` was extracted to a fresh workspace. Its current joiner recovered both receipts; the untouched student starter was rejected on the approved case; the private repaired reference passed all four official cases against **real llama-server 9464 / Qwen3-0.6B-Q8_0**. No simulator was substituted for that run.
- Separate simulated-model protocol/negative tests passed; real endpoint failure returns a lab error and no flag. The VMware default is an **explicit training simulator**, so students can rehearse without GPU/model downloads. Real mode is optional and separately configured.
- Part 4’s final player worksheet checker accepted the complete correlated solution; partial/wrong-session/wrong-citation cases are regression-tested.
- Part 5’s final ELF ran under Linux amd64 and decoded the intended flag. The literal plaintext flag was absent from the ELF bytes. Official **Ghidra 12.2** plus **Temurin JDK 25.0.5+8** imported/analyzed it and the organizer validation script decompiled `decode_message`, confirming a readable indexed-XOR loop (`DECODE_VALIDATED`). This was headless analysis, **not** a VMware GUI test.
- CTF-RPG source revision `9dd8e4d8b869d0811071bdbeaab6a11184438614` was built in an isolated checkout with `npm ci` and `npm run build:selfhost`. Its actual schema/dependency/geometry modules accepted the five definitions, and negative fixtures were rejected.
- A real isolated CTF-RPG HTTP instance imported the paired theme/content. Exact read-back matched five accepted values. Two student accounts joined a team; prerequisite gating, wrong-case rejection, five correct awards and teammate repeated submissions awarding zero were checked; total **350**. The browser login/character page rendered the imported Doom theme with no captured JS errors. The production sibling repository was not edited.
- Student staging was exercised with the actual archive in a temporary staging directory: checksum/path inspection, executable bit on the Linux ELF, writable student copy, and idempotent rerun preserving an intentional student edit all passed.

## Automated results

Final local adventure suite: **57 tests passed, 21 subtests passed**. Node contract/import-guard suite: **5 tests passed**. Shell syntax check and provisioning read-only dry-run passed. Native Linux smoke test passed real child-process seeded mappings, join, physical ELF conversion, four-case protocol grading and rejection paths (its model endpoint is explicitly simulated).

Live official release discovery succeeded for Volatility **2.28.2**, Ghidra **12.2**, that release’s **JDK 25** requirement, Temurin **25.0.5+8.0.LTS**, and Node **v24.22.3**. Ghidra/JDK binary archives were actually downloaded, matched official HTTPS metadata SHA-256 values, safely extracted and executed for headless analysis. This is not an independent signature audit. VMware provisioning resolves stable metadata again and preserves its selected tool lock.

The **upstream platform’s entire own suite was also attempted**: **327 of 329 passed; 2 failed** at the pinned upstream revision on this Mac. The failures were an older-theme celebration-sound upgrade assertion (`doom-holiday: npcEmojiUnlocked`) and an HTTPS certificate bootstrap test. These were not fixed or hidden. Our fresh paired-theme import, game API/scoring tests and ordinary HTTP development instance passed. The standalone VM defaults to local HTTP; no claim is made that every upstream feature is regression-free.

## Not yet verified / destination-agent acceptance

- A full fresh Debian 12 desktop installation under VMware on the **other device**. No `.ova` was generated; VMware guest creation/OS install remain explicit setup steps. Baseline is x86-64 VMware host + Debian amd64, not Apple-Silicon ARM Fusion.
- APT/systemd provisioning end-to-end on that destination desktop. Provisioning’s selectors, checksums/extraction, permissions, CLI opt-in guards and staging contracts are locally tested; this does not equal a complete guest installation.
- Ghidra **GUI**, VMware clipboard/display integration and keyboard entry of braces/@/mixed-case flags on that destination. Headless decompilation passed here.
- Human beginner/cybersecurity student timing pilots. Approximately 90 minutes total is an estimate, not a measured accessibility result.

The setup agent must run `AGENT_SETUP.md`, use `provisioning/finish-lab.py --apply` after the bootstrap, verify player permissions and the five imported challenges, and leave a clean unsolved student account/workspace before handoff. Do not treat a source clone or successful `vol --help` as a playable-lab verification.

## Where the proof lives

The private transfer bundle includes `release/validation/` containing real capture provenance/output, final student rehearsal command logs (with spoilers), native smoke output, Ghidra import/decompile logs, toolchain metadata, and platform unit-test log. Keep those logs and admin manifests private. `release/SHA256SUMS` and the administrator release manifest identify exact artifacts. The student bundle contains only public exercise files and its own file hashes.
