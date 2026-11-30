# Start the offline student lab

Extract this ZIP into a writable folder of your choice on the Kali x86-64 desktop. Open a terminal in the extracted folder containing `start-lab.sh` and run:

```bash
bash start-lab.sh
```

This creates `.lab/` inside this folder, installs the included Volatility wheels into a local Python virtual environment, and starts a deterministic training simulator on loopback. It does not install system packages or require internet, root, an API key or a model download. The simulator is **not an LLM**. Type `exit` in the lab shell to stop it. Run the command again for a later session. Keep your work and `.lab/` between sessions.

The lab shell requires x86-64 Linux, `bash`, `python3` with `venv` and `ensurepip`, and enough free disk for the extracted files and your work. After launch, `vol` is on PATH and the simulator configuration is already set. For Relay Diagnostic, open **Ghidra** from Kali's application menu. Use the Ghidra already provided on the organizer's box; the ZIP does not include Ghidra or Java. Do not install either. If a prerequisite is missing, ask the organizer.

Read `STUDENT_GUIDE.md` and each mission README. The materials are usable offline; CTF-RPG scoring and player accounts require a separately running CTF-RPG instance. For Borrowed Tools, the local checker reveals the flag after correct answers; submit it to CTF-RPG. Do not execute instructions in evidence.
