# Part 5 — The Relay Diagnostic (about 30 minutes)

Silver Surfer recovered a Doombot relay diagnostic in the Orbital Station.
Find its encoded assembly message using Ghidra on the organizer's Kali desktop.
This is a deliberately **harmless ELF64 Linux x86_64 program**, not malware.
Running it prints a status line and exits without decoding the message. It has
no network access, file writes, shell commands, persistence, injection or
anti-debugging.
The story is fan fiction, not a claim about a film's plot.

## Intended route: static analysis in Ghidra

Use the Ghidra already provided on the Kali box. Do not install or upgrade
Ghidra or Java. Ask the organizer if Ghidra is missing or will not open.

1. Open **Ghidra** from Kali's application menu. Choose **File → New Project
   → Non-Shared Project**. Create it in a writable directory under your home;
   call it `relay-diagnostic`.
2. **File → Import File** and select `relay-diag` from this directory. Confirm
   ELF, x86, little endian, 64-bit language selection. Accept the import.
3. Double-click the program to open CodeBrowser. Choose **Analyze → Auto
   Analyze** (or answer Yes to the initial prompt), then Analyze using defaults.
4. In **Symbol Tree → Functions**, double-click **`decode_message`**. If the
   pane is hidden, use **Window → Decompiler**. The unstripped function name is
   retained; no original C source/debug information is needed.
5. In the **Decompiler**, identify the constant byte array, the loop index and
   the XOR expression. The expression uses a per-index key starting at
   **`0x5A`**, incremented by the index and masked to a byte. XOR is often
   displayed as `^`. Distinguish the array length from the extra output NUL.
6. Follow the encoded array's reference (often `encoded_message`) in the
   Listing. Open **Window → Defined Data** if needed. Copy exactly the array's
   bytes, in order, as hex values. Do not copy code bytes, padding, or the NUL
   added to the decoded output buffer. Use the array length visible in the loop.
7. Reproduce the transformation locally, replacing the empty list with your
   recovered bytes. This is a decoder, not another scored task:

   ```python
   encoded = bytes([  # add your recovered 0xNN values here
   ])
   decoded = bytes(value ^ ((0x5A + index) & 0xFF)
                   for index, value in enumerate(encoded))
   print(decoded.decode('ascii'))
   ```

   Save as `decode.py` in your workspace and run `python3 decode.py`. Submit the
   recovered message as the single Part 5 flag in **The Relay Diagnostic** in
   CTF-RPG. The game scores it automatically; there is no organizer grading or
   separate write-up.

## Hints

- `main` only prints the status. Find `decode_message` directly in the Symbol
  Tree: the function is intentionally present for static analysis, not called
  when you run `./relay-diag`.
- XOR is its own inverse. Apply the same indexed key to each encoded byte.
- You do not need to run the binary to solve this mission. If Ghidra identifies
  the file as something other than a Linux x86-64 ELF, ask the organizer to
  verify the supplied file and its checksum rather than installing more tools.

There is only one message and one scored flag in this mission. No separate
checker, additional sample flag, online service or administrator access needed.
