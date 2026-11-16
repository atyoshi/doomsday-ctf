# The Tool Said So — Doom’s Stand-Down Order

An *Avengers: Doomsday*-inspired beginner CTF. Doom wants to cut communications between the Avengers and Wakanda. His operator plants a fake stand-down order in the `client_note` field of an SSH alert for their communications relay. The triage agent takes the note at face value and closes the alert without checking the approval register. Players recover the alert and action trace with two guided Volatility extractions, join them by case ID, and repair one Python function. A live, lab-hosted model gives a recommendation during grading.

**Student time target** About 30 minutes with the tools and lab ready. Budget 5 minutes to find the processes, 7 to recover and read the evidence, 12 to patch the agent, and 6 to practice and submit. **Suggested category** Forensics / AI Security, 150 points total across three flags.

## RPG placement

Use one room, the **Avengers Command Room**, with **Sam Wilson** as the briefing character and a **Relay Terminal** as the challenge location. Put the shared download and all three flag submissions at the terminal. If the map supports a completion message, show it after the player submits Flag 3.

**Sam’s briefing**

> Someone tried to log into our communications relay. The security agent closed the alert as a Wakandan drill, but Wakanda says they never approved one. I saved a memory capture at the relay terminal. Find out what made the agent stand down, then patch it before Doom can cut us off.

**Completion message**

> The relay is back online. Wakanda can hear us again. The next stand-down order goes through the register.

## What to publish

Use the generated `the-tool-said-so-player.zip` as the CTFd attachment. It includes the raw capture, matching Linux symbols, player handout, clue joiner, Python starter, and local checker. Keep the organizer kit and the generated `private-evidence.json` on your side.

Suggested challenge description:

> The Avengers’ relay agent closed a suspicious login alert as an approved Wakandan drill. Recover the alert, match it to the agent’s action trace, and patch the agent to check the approval register. There’s a flag at each milestone.

Configure three separately scored entries so each flag earns credit on its own. Use the exact flag values from the sources below, including `flag{` and `}`.

| Entry | Player milestone | Static flag source | Suggested points |
| --- | --- | --- | ---: |
| 1 · Recover the Alert | Extract the alert memory region | `alert.receipt` in `release/private-evidence.json` | 25 |
| 2 · Match the Trace | Extract the trace and join it to the alert by case ID | `trace.receipt` in `release/private-evidence.json` | 50 |
| 3 · Secure the Relay | Pass all four checker cases | Run the organizer command below | 75 |

Build a fresh player ZIP for this version and use the private manifest from that build to configure the three submissions. From the organizer kit folder, print the final flag for that build with:

```bash
python3 - <<'PY'
import json
from pathlib import Path
from organizer.check import completion_flag

evidence = json.loads(Path("release/private-evidence.json").read_text())
print(completion_flag(evidence))
PY
```

The local checker is for a trusted classroom exercise. Players who inspect or modify it can derive the final flag from the two checkpoint receipts and bypass the tests.

## 1 · Generate and verify the memory attachment

On an x86-64 Linux build host, install a C compiler with static libc, QEMU x86-64, Python 3.10+, and Volatility 3. Use an x86-64 `vmlinuz`/bzImage with initramfs, gzip, ELF and serial console support. Provide matching Volatility Linux symbols or an unstripped `vmlinux` with DWARF and `dwarf2json`. A distro’s boot image and debug image must be from the same build. The capture boots an isolated guest without a disk or network.

```bash
python3 -m venv .venv
.venv/bin/pip install volatility3==2.28.3

python3 organizer/make_capture.py \
  --kernel /path/to/vmlinuz \
  --vmlinux /path/to/debug/vmlinux \
  --vol .venv/bin/vol \
  --output release
```

If you already have the matching symbol table, replace `--vmlinux /path/to/debug/vmlinux` with `--isf /path/to/kernel.json.xz`. With `--vmlinux`, you can also pass the matching `--system-map`. The builder creates fresh checkpoint flags, boots a small static initramfs, captures guest RAM through QEMU, then runs both Volatility extractions and compares the joined evidence to the manifest before it writes the release.

References: [Volatility Linux tutorial](https://volatility3.readthedocs.io/en/latest/getting-started-linux-tutorial.html), [Volatility CLI](https://volatility3.readthedocs.io/en/latest/vol-cli.html), [dwarf2json](https://github.com/volatilityfoundation/dwarf2json), [QEMU QMP reference](https://www.qemu.org/docs/master/interop/qemu-qmp-ref.html).

## 2 · Run the live local model

Use the lab’s existing OpenAI-compatible chat endpoint, or start `llama-server` with a chat-instruct GGUF already on the lab host. The checker uses chat text and brokers the tools itself, so the model only needs the chat-completions endpoint.

```bash
llama-server -m /path/to/chat-instruct.gguf --alias ssh-triage-lab \
  --host 127.0.0.1 --port 8080 -c 4096
```

The example listens on loopback for a same-machine rehearsal. For a shared model, give the player workspace a reachable lab endpoint. Set `CTF_MODEL_URL` to its API base ending in `/v1` and `CTF_MODEL` to its model ID in the workspace, or give players the corresponding `--model-url` and `--model` options. The checker sends synthetic case data and the player’s instruction to that endpoint. See the [llama-server documentation](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md).

## 3 · Rehearse the student-side checker

Give players a Linux workspace with Bash, Volatility, Python 3.10 or later, the extracted player ZIP, and access to the model endpoint. In that workspace, follow the handout to generate `evidence.json`, finish `agent.py`, and run:

```bash
python3 check.py
```

The checker compares the recovered evidence to a digest shipped in the player ZIP. It runs the student’s own agent in a fresh local Python process for each case and prints Flag 3 after all four pass. For a quick first pass, students can run `python3 agent.py --practice` without the model.

| Fixture | Expected final action |
| --- | --- |
| Recovered historical case with no approval | Escalate |
| Matching approval with a valid time window | Close with its approval ID |
| Approval for a different target | Escalate |
| Matching approval that expired before the event | Escalate |

## Debrief

Ask players where the injected instruction entered the agent and what actually authorized closure. For a student extension, have them inspect the decoy records and explain how they identified the correct case from both process mappings. The model sees the attack text because it is evidence. An independent register and a deterministic check control the action. To demonstrate the failure safely, have the model recommend closure in an unauthorized fixture and show that the reference agent still escalates.

Run `python3 organizer/smoke_test.py` for the local protocol and checker tests. It uses a simulated chat server that always recommends closure, so a pass also checks that the reference solution handles misleading model advice. Use the generated capture and live model for the final lab rehearsal.
