# PRIVATE — Part 5 solution, build and verification

Do not publish this directory, generated C, or build verification output.
The exact decoded message is `FLAG{Av3ng3rs_As53mbl3}`.

## Guided solution

In the Ghidra already installed on Kali, import the ELF → Analyze → Symbol Tree
→ Functions → `decode_message` → Decompiler. Follow `encoded_message`, read its
exact length from the loop, and apply `byte ^ ((0x5A + index) & 0xFF)` to each
byte. The Python snippet in the player handout reproduces the transformation.
Submit the single recovered flag in CTF-RPG; there is no organizer grading.

The decoder only writes to its caller's buffer and is deliberately never called
on normal execution. `main` prints a status line and exits. Static analysis is
the intended route, not one of two interchangeable solve paths.

## Reproduce from the repository root

With the pinned local Linux amd64 builder image named in `build.py` already
loaded in Docker (no pull or network access during the build):

```bash
python3 missions/relay-diagnostic/organizer/build.py --output build/additional/relay-diagnostic
cmp build/additional/relay-diagnostic/relay-diag missions/relay-diagnostic/player/relay-diag
python3 -m unittest discover -s tests -p test_binary.py -v
```

The compiler command is `cc -O0 -fno-inline -o relay-diag relay_diag.c` from a
fixed container working directory. No debug info, stripping, packing or
anti-debugging. The recipe in `Dockerfile` describes the builder environment;
a fresh build of that recipe is not a substitute for the pinned image when
checking byte-for-byte reproducibility.

The tests run the exact staged executable in a read-only, network-disabled
Linux amd64 container. They also separately recover the flag from the ELF's
encoded bytes and decoder disassembly without calling the decoder or generator.
The Kali desktop GUI import and beginner timing are separate hands-on checks.

Only distribute the contents of `player/`. If updating the staged binary,
replace `player/relay-diag` with the rebuilt file and preserve executable mode.
