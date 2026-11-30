# VMware Debian ARM rehearsal and Kali release gates

Debian ARM64 in Fusion is a rehearsal workstation. **Kali is the intended event workstation.** Do not describe this VM or the existing Debian amd64 bootstrap as a verified Kali build.

## Verified in the Debian guest

- The student account has an unsolved copy of the release under `~/doomsday`; its internal checksums pass. The rehearsal used a separate workspace.
- Temurin JDK 25 and the pinned Volatility installation run. Volatility enumerated the expected processes, dumped both mappings from the released memory image, and the supplied joiner produced evidence. The guest loopback training simulator answered; the untouched agent starter was rejected as intended.
- Ghidra 12.2 built Linux ARM64 native helpers with Gradle 9.2.1 and GCC. The native decompiler imported the released x86-64 ELF and the organizer check confirmed the intended function decompiled. Static cross-architecture `objdump` also worked. Ghidra's desktop project manager now opens past the first-run agreement. Manual CodeBrowser import and decompilation remain unverified.

## Verified separately on the Mac

- Ran the unmodified student rehearsal harness on a fresh release copy: real memory extraction and join, untouched starter rejection, all four authorization cases passing with the private reference against the deterministic simulator, the accepted Borrowed Tools worksheet, and successful execution of the released diagnostic under Linux amd64 in Docker. This was not a live-model test.
- Rehearsed the pinned CTF-RPG release against a fresh, isolated loopback SQLite instance: exact import/readback, prerequisite and case checks, five awards totaling 350, and zero repeat teammate awards. No scoring server is installed in the Debian guest. This was not a CTFd import test.
- Node project tests: 5 passed. After starting Docker Desktop, all 57 Python tests and 21 subtests passed. This includes rebuilding the diagnostic, running it under Linux amd64, and verifying that the rebuilt bytes match the staged player file. Guest Ghidra decompilation was verified independently.

## Project fixes and release gates

1. **Separate install from provisioning.** The offline installer reached a working Debian desktop but its custom late command exited 1. It had already staged the exercises, JDK and Volatility; Ghidra needed a separate build as the logged-in student. The original privileged build log was not read, so its exact first failure is unconfirmed. Retain phase logs in a persistent guest path, identify the exact failed command, and make setup retryable without replacing student work. A later headless failure was reproduced: Ghidra rejects project paths containing hidden directory components such as `~/.local`. A visible-path project succeeded. Add a regression for this when adding the ARM path to the project.
2. **Make the supported architecture explicit.** Keep the existing Debian amd64 path intact. For Kali, choose amd64 if students must execute the x86-64 diagnostic natively; otherwise validate Kali ARM with pinned native Ghidra helpers, a compatible JDK, and static analysis of the unchanged x86-64 sample. Keep any architecture workaround out of the student solve path where possible.
3. **Keep binary verification explicit.** `scripts/rehearse-student.py` now accepts `--vol` and `--binary-backend docker|native`. Both paths passed a full rehearsal, including direct execution inside a Linux x86-64 container. `native` rejects other architectures before creating a workspace. Static decompilation is a separate check; the harness does not silently substitute it for execution. Keep private fixtures and output out of player media.
4. **Rehearse the actual event environment.** Run a clean Kali pilot with student-only access, Ghidra GUI import/decompile, both real Volatility dumps, exact checker outcomes, and all five submissions. If deploying CTFd rather than CTF-RPG, test its import, prerequisites, case behavior, and team scoring separately. If using an actual LLM at the event, test its endpoint against the four cases; the rehearsal simulator does not cover that dependency.
5. **Publish one student start path.** Align the guide with the chosen Kali build, tool launcher, scoreboard address, and endpoint mode. Verify clipboard only if required; all student files should already be local. Keep the VM isolated until its temporary local password is changed and updates are applied.
