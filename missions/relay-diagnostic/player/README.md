# Part 5 — The Relay Diagnostic (about 30 minutes)

Silver Surfer recovered a Doombot relay diagnostic in the Orbital Station.
Find its encoded assembly message using Ghidra on your Debian 12 desktop.
This is a deliberately **harmless ELF64 Linux x86_64 program**, not malware:
it decodes an in-memory byte array, prints a message and exits. No network,
files written, shell commands, persistence, injection or anti-debugging.
The story is fan fiction, not a claim about a film's plot.

## Intended route: static analysis in Ghidra

Your organizer has preinstalled Ghidra and its compatible JDK. Do not download
or upgrade tools during the exercise. Ask for help if Ghidra will not open.

1. Open Ghidra. Choose **File → New Project → Non-Shared Project**. Create it
   in a writable directory under your home; call it `relay-diagnostic`.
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

   Save as `decode.py` in your workspace and run `python3 decode.py`.
   Explain how the byte key changes at each index. Submit the recovered message
   as the single Part 5 flag in **The Relay Diagnostic** in CTF-RPG.

## Free hints and an honest shortcut

- Start from `main` if you cannot locate the decode function: it calls it once.
- XOR is its own inverse. Apply the same indexed key to each encoded byte.
- This is an introductory reversing exercise, not an execution lock. On the
  provided Debian 12 amd64 desktop, `./relay-diag` prints the same message.
  That is a valid alternate beginner route; static analysis is the intended
  learning path. If permission was lost during copying, `chmod u+x relay-diag`.
- A macOS Mach-O executable or an ARM ELF is not the supplied sample. If it
  reports an exec-format error in your student VM, ask the organizer to verify
  architecture and checksum rather than installing more packages.

There is only one message and one scored flag in this mission. No separate
checker, additional sample flag, online service or administrator access needed.
