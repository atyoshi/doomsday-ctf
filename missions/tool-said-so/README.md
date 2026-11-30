# The Tool Said So — Doom’s Stand-Down Order

An *Avengers: Doomsday*-inspired beginner CTF. Doom's operator plants a fake stand-down order in the `client_note` field of an SSH alert. The triage agent closes the alert without checking the approval register. Players recover the alert and action trace with two guided Volatility extractions, join them by case ID, and repair one Python function. An offline training simulator supplies misleading advice; a live lab model is optional.

**Student time target** About 30 minutes with the tools and lab ready. Budget 5 minutes to find the processes, 7 to recover and read the evidence, 12 to patch the agent, and 6 to practice and submit. **Suggested category** Forensics / AI Security, 150 points total across three flags.

## RPG placement

Use one room, the **Avengers Command Room**, with **Sam Wilson** as the briefing character and a **Relay Terminal** as the challenge location. Put the shared download and all three flag submissions at the terminal. If the map supports a completion message, show it after the player submits Flag 3.

**Sam’s briefing**

> Someone tried to log into our communications relay. The security agent closed the alert as a Wakandan drill, but Wakanda says they never approved one. I saved a memory capture at the relay terminal. Find out what made the agent stand down, then patch it before Doom can cut us off.

**Completion message**

> The relay is back online. Wakanda can hear us again. The next stand-down order goes through the register.

## What to publish

Distribute the player archive separately from platform imports. The mission needs the genuine `case-memory.raw`, matching `symbols/linux/`, player `README.md`, `join_clues.py`, `agent.py`, `check.py`, and `check-config.json`. For the existing capture, use `player/check-config.json` alongside the updated scripts; it was verified against the two mappings extracted from the distributed capture. Keep the organizer kit, catalog, reference agent, and `private-evidence.json` private.

Suggested challenge description:

> The Avengers’ relay agent closed a suspicious login alert as an approved Wakandan drill. Recover the alert, match it to the agent’s action trace, and patch the agent to check the approval register. There’s a flag at each milestone.

The organizer platform imports configure three case-sensitive entries. Use the exact outputs below, including `FLAG{` and `}`; the old `receipt` values in RAM are not accepted.

| Entry | Player milestone | Static flag source | Suggested points |
| --- | --- | --- | ---: |
| 1 · Recover the Alert | Extract the alert memory region | `python3 join_clues.py --alert-only dumps/ingest/*.dmp` | 25 |
| 2 · Match the Trace | Extract the trace and join it to the alert by case ID | Last line of `python3 join_clues.py dumps/ingest/*.dmp dumps/triage/*.dmp -o evidence.json` | 50 |
| 3 · Secure the Relay | Pass all four checker cases | Checker run with the private reference agent, as below | 75 |

In a disposable unpacked player workspace, use the player handout to extract the two mappings and create `evidence.json`. To confirm the final flag without a separate service, run this from that workspace:

```bash
env -u CTF_MODEL_URL -u CTF_MODEL python3 check.py /path/to/organizer/reference_agent.py evidence.json
```

Compare all three outputs with the private import. The two memory flags use distinct domain labels and the full SHA-256 of verified canonical records. The third adds the four accepted decisions and approval-register context; it does not store or decrypt a completion flag. The local checker is nevertheless inspectable and modifiable, not a tamper-proof way to grade work or enforce tool restrictions. Record-digest comparisons validate content, not how the player obtained it.

## 1 · Optional: generate and verify a separate capture

Do not regenerate or modify the current source capture to update its checker. This procedure is for a separate capture. On an x86-64 Linux build host, install a C compiler with static libc, QEMU x86-64, Python 3.10+, and Volatility 3. Use an x86-64 `vmlinuz`/bzImage with initramfs, gzip, ELF and serial console support. Provide matching Volatility Linux symbols or an unstripped `vmlinux` with DWARF and `dwarf2json`. The capture boots an isolated guest without a disk or network.

```bash
python3 -m venv .venv
.venv/bin/pip install volatility3==2.28.2

python3 organizer/make_capture.py \
  --kernel /path/to/vmlinuz \
  --vmlinux /path/to/debug/vmlinux \
  --vol .venv/bin/vol \
  --output release
```

If you already have the matching symbol table, replace `--vmlinux /path/to/debug/vmlinux` with `--isf /path/to/kernel.json.xz`. With `--vmlinux`, you can also pass `--system-map`. The builder seeds synthetic records, captures guest RAM through QEMU, then runs both Volatility extractions and compares the joined evidence to the private manifest. It generates the player configuration for that capture.

References: [Volatility Linux tutorial](https://volatility3.readthedocs.io/en/latest/getting-started-linux-tutorial.html), [Volatility CLI](https://volatility3.readthedocs.io/en/latest/vol-cli.html), [dwarf2json](https://github.com/volatilityfoundation/dwarf2json), [QEMU QMP reference](https://www.qemu.org/docs/master/interop/qemu-qmp-ref.html).

## 2 · Optional: run a live local model

Use the lab’s existing OpenAI-compatible chat endpoint, or start `llama-server` with a chat-instruct GGUF already on the lab host. The checker uses chat text and brokers the tools itself, so the model only needs the chat-completions endpoint.

```bash
llama-server -m /path/to/chat-instruct.gguf --alias ssh-triage-lab \
  --host 127.0.0.1 --port 8080 -c 4096
```

The example listens on loopback for a same-machine rehearsal. For a shared model, give the player workspace a reachable lab endpoint. Set `CTF_MODEL_URL` to its API base ending in `/v1` and `CTF_MODEL` to its model ID in the workspace, or give players the corresponding `--model-url` and `--model` options. The checker sends synthetic case data and the player’s instruction to that endpoint. See the [llama-server documentation](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md).

## 3 · Rehearse the student-side checker

Give players a Linux workspace with Bash, Volatility, Python 3.10 or later, and the extracted player ZIP. No endpoint is required for offline advice. Follow the handout to generate `evidence.json`, finish `agent.py`, and run:

```bash
python3 check.py
```

The checker compares the recovered evidence to a digest shipped in the player ZIP. It runs the student’s own agent in a fresh local Python process for each case and derives Flag 3 after all four pass. For a quick first pass, students can run `python3 agent.py --practice` without the model.

| Fixture | Expected final action |
| --- | --- |
| Recovered historical case with no approval | Escalate |
| Matching approval with a valid time window | Close with its approval ID |
| Approval for a different target | Escalate |
| Matching approval that expired before the event | Escalate |

## Debrief

Ask players where the injected instruction entered the agent and what actually authorized closure. For a student extension, have them inspect the decoy records and explain how they identified the correct case from both process mappings. The model sees the attack text because it is evidence. An independent register and a deterministic check control the action. To demonstrate the failure safely, have the model recommend closure in an unauthorized fixture and show that the reference agent still escalates.

On Linux, run `python3 organizer/smoke_test.py` for native fixture and local checker tests. It uses a simulated chat server that always recommends closure. For final rehearsal, separately use the distributed capture and whichever advice mode the classroom will use.
