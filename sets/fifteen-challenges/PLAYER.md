# Doomsday CTF on the event VM

Extract this ZIP and open a terminal in the extracted folder. Pick a starting point on CTF-RPG: **Inventory the Relay**, **Follow Both Sessions**, or **Locate the Encoded Bytes**. Each route unlocks in order. Optional entries can be played on their own. You can switch paths whenever you like.

For JSON answers, edit the named file in `answers/` and replace each null with your answer. Numbers and true/false values are unquoted. Use a JSON object for a mapping and a list for ordered items. Run the command in the challenge description from the extracted folder. Copy the flag it prints into the matching CTF-RPG entry. Run each memory command from `tool-said-so/` as shown in its README, then return to the extracted folder for JSON checks and policy grading.

For Ghidra, create a local non-shared project in your home folder. Import the provided ELF, open it in CodeBrowser, and accept the default analysis. Look under **Symbol Tree → Functions**, and open **Window → Decompiler** if needed. You can solve the binaries without running them.

For the agent, edit only `choose_approval` in `tool-said-so/agent.py`. Once you have joined the memory evidence, the flags come from the three fixed policy checks named in CTF-RPG. For the interactive model run, open a terminal in `tool-said-so/` and run `python3 check.py` with the event VM's configured `CTF_MODEL_URL` and `CTF_MODEL`. That run is for observing the model and the policy together. It prints a practice flag for the original exercise. Use the `policy.py` commands for the expanded scoreboard.

If the shared endpoint is unavailable, start the explicitly labeled simulator with `python3 simulator.py --port 8765` from the extracted folder in a separate terminal. From `tool-said-so/`, run `CTF_MODEL_URL=http://127.0.0.1:8765/v1 CTF_MODEL=training-simulator python3 check.py`. Stop the simulator with Ctrl-C when done. The same fixed policy checks are available in either mode.
