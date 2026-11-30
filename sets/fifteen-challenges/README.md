# Doomsday CTF expanded event set

This set has fifteen scored steps and five optional standalone challenges. The three main starts are Inventory the Relay, Follow Both Sessions, and Locate the Encoded Bytes. The memory route continues into the approval exercise. See [the accepted event plan](https://chatgpt.com/space/page_820821ab05a08191929bb4a9e0c51df6).

## Build and rehearse

From the repo root, with Python 3.11+, Node with SQLite support, and an x86-64 Linux C compiler:

```bash
python3 sets/fifteen-challenges/build.py
node sets/fifteen-challenges/pack.mjs build/references/CTF-RPG build/expanded-event
node sets/fifteen-challenges/rehearse.mjs build/references/CTF-RPG build/expanded-event release/admin/theme.zip
```

Use `--compiler` as the last argument to supply a cross compiler and its flags. For example, use `--compiler zig cc -target x86_64-linux-musl` on macOS. The builder uses the capture and symbols from the baseline student ZIP, current mission source files, and previously verified memory extracts. Use `build.py --help` to select input locations. The dump directory must also contain the matching `case-memory.raw`.

- Give participants `build/expanded-event/student-vm.zip`. Its README shows where to start and how to submit each answer. The event VM needs Python, Volatility, and Ghidra.
- Organizers can use `ctf-rpg-main.zip` for 15 entries or `ctf-rpg-with-extras.zip` for all 20. Both require the Doom Holiday theme or an event map with equivalent IDs and clear positions.
- The catalog and CTF-RPG import ZIPs contain accepted flags. Keep them organizer-only. Offline checks are for participant feedback and can be inspected in the VM.

## Event integration

These packs use **100 provisional points per entry**. Coordinate final points, placement, and which extras to publish with teammates. The pack builder reads the generated private catalog, so apply event-specific point and placement edits there before repacking. If selecting only some extras, use the challenge studio or combine the selected entries into the team's event catalog.

Treat the ZIPs as content replacements. For a shared event, back up and export the team's catalog, combine the agreed entries, and rehearse the combined import against a disposable copy of the event configuration before updating the event. The rehearsal above imports and scores both variants into fresh in-memory CTF-RPG instances.

Configure `CTF_MODEL_URL` and `CTF_MODEL` on the participant VMs for the interactive agent run. The labeled simulator is a local backup. Controlled policy grading works independently of either model. Before the event, test both modes from the participant VM and time a novice's selection from the exact release on that VM.
