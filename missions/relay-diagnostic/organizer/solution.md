# PRIVATE — Part 5 solution, build and verification

Do not publish this directory, generated C, or build verification reports.
The exact decoded message is `FLAG{Av3ng3rs_As53mbl3}`.

`generate.py` uses the exact approved message to emit only encoded bytes in
`relay_diag.c`. Transform byte i with `byte ^ ((0x5A + i) & 0xFF)`.
Applying the same operation again recovers the original bytes. `decode_message`
is deliberately named and retained, `main` calls it once, and `puts` writes the
NUL-terminated result. No subprocesses, network, file writes or hidden behavior.

## Reproduce (from repository root)

```bash
python3 tools/build_additional.py --output build/additional/relay-diagnostic
```

Auto-selects native Linux amd64 with existing cc/binutils, otherwise an existing
Docker daemon. Docker builds a Debian 12 image with GCC, libc headers and
binutils in the container only, never installs host packages. Linux amd64:

```bash
python3 tools/build_additional.py --backend native \
  --output build/additional/relay-diagnostic
```

Compiler invocation is `cc -O0 -fno-inline -o relay-diag relay_diag.c`.
No `-g`, stripping, packing, or anti-debugging. Native uses absolute equivalent
paths. The builder checks ELF64 little-endian EM_X86_64, symbol presence, debug
section absence, full-plaintext absence, and **actually executes** the binary to
compare stdout to the exact approved message. Docker execution disables network,
uses read-only root and bind mount, drops capabilities and denies new privileges.

Only distribute `relay-diag` and `player/README.md`. Builder output C and
`verification.private.json`, logs, symbol/section listings stay private.
The report binds the actual binary SHA-256, size, compiler, OS, container image
ID, invocation and decoded stdout. Failure is nonzero, never a placeholder ELF.
Docker image tags/packages are not immutable dependency locks; retain the recorded
image ID and binary hash for the classroom freeze. Parent owns release provenance.

## Guided solution / acceptance boundary

In Ghidra import ELF → Analyze → Symbol Tree Functions → `decode_message` →
Decompiler. Follow `encoded_message`, read its exact length and indexed XOR.
The player handout's Python reproduction recovers the message. Running the
binary is an intentionally disclosed alternate solve, not a bypass vulnerability.

Source and Docker execution are verified by automated tests. **Ghidra GUI import,
actual decompilation readability, exact staged Ghidra/JDK version and beginner
timing still require the organizer's Debian desktop rehearsal.** Do not claim
those passed from native compilation or symbol inspection alone.
