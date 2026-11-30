#!/usr/bin/env python3
"""Build, capture and verify an isolated Linux guest, then create the player ZIP."""

import argparse
from contextlib import nullcontext
import gzip
import json
import lzma
from pathlib import Path
import re
import shlex
import shutil
import socket
import stat
import struct
import subprocess
import sys
import tempfile
import time
import zipfile

from cases import alert, make_evidence
from check import evidence_digest

HERE = Path(__file__).resolve().parent
PLAYER = HERE.parent / "player"
sys.path.insert(0, str(PLAYER))
from join_clues import join  # noqa: E402

PROCESSES = {"ssh_ingest": "0x42420000", "ssh_triage": "0x43430000"}


def payload(marker, records):
    lines = (marker + " " + json.dumps(row, separators=(",", ":")) for row in records)
    data = ("\n" + "\n".join(lines) + "\n").encode()
    if len(data) > 4096:
        raise ValueError("Evidence exceeds a guest memory page.")
    return ", ".join(str(byte ^ 0xA7) for byte in data)


def cpio_entry(archive, name, mode, data=b"", device=(0, 0)):
    filename = name.encode() + b"\0"
    fields = (0, mode, 0, 0, 1, 0, len(data), 0, 0, *device, len(filename), 0)
    archive.extend(b"070701" + "".join(f"{value:08x}" for value in fields).encode())
    archive.extend(filename)
    archive.extend(b"\0" * (-len(archive) % 4))
    archive.extend(data)
    archive.extend(b"\0" * (-len(archive) % 4))


def compiler_command(command):
    return shlex.split(command)


def initramfs(work, evidence, native_smoke_test=False, cc="cc"):
    ingest = payload("SSH_ALERT", [
        {"case_id": "SSH-1031", "receipt": "decoy", "alert": alert("SSH-1031")},
        evidence["alert"],
    ])
    triage = payload("SSH_TRACE", [
        evidence["trace"],
        {"case_id": "SSH-1059", "receipt": "decoy", "events": [
            {"type": "tool_call", "tool": "escalate", "arguments": {"case_id": "SSH-1059"}}
        ]},
    ])
    (work / "payloads.h").write_text(
        f"static const unsigned char ingest[] = {{{ingest}}};\n"
        f"static const unsigned char triage[] = {{{triage}}};\n"
    )
    binary = work / "init"
    command = [*compiler_command(cc), "-static", "-O2", "-Wall", "-Wextra", "-Werror"]
    if native_smoke_test:
        command.append("-DNATIVE_SMOKE_TEST")
    subprocess.run([*command, "-I", str(work), str(HERE / "guest_init.c"),
                    "-o", str(binary)], check=True)
    archive = bytearray()
    cpio_entry(archive, "dev", stat.S_IFDIR | 0o755)
    cpio_entry(archive, "dev/console", stat.S_IFCHR | 0o600, device=(5, 1))
    cpio_entry(archive, "init", stat.S_IFREG | 0o755, binary.read_bytes())
    cpio_entry(archive, "TRAILER!!!", 0)
    path = work / "initramfs.cpio.gz"
    path.write_bytes(gzip.compress(archive, mtime=0))
    return path


def qmp_call(stream, command, **arguments):
    stream.write((json.dumps({"execute": command, "arguments": arguments}) + "\n").encode())
    stream.flush()
    while line := stream.readline():
        message = json.loads(line)
        if "error" in message:
            raise RuntimeError(f"QEMU {command}: {message['error']['desc']}")
        if "return" in message:
            return message["return"]
    raise RuntimeError(f"QEMU disconnected during {command}.")


def capture(work, kernel, ramdisk):
    serial = work / "serial.log"
    dump = work / "guest.elf"
    command = [
        "qemu-system-x86_64", "-machine", "pc,accel=tcg", "-m", "256M",
        "-nodefaults", "-display", "none", "-no-reboot", "-nic", "none",
        "-serial", f"file:{serial}", "-qmp", "unix:qmp.sock,server=on,wait=off",
        "-kernel", str(kernel), "-initrd", str(ramdisk),
        "-append", "console=ttyS0 rdinit=/init nokaslr panic=1",
    ]
    with (work / "qemu.log").open("w+") as log:
        process = subprocess.Popen(command, cwd=work, stdout=log, stderr=log)
        try:
            deadline = time.monotonic() + 150
            output = ""
            while time.monotonic() < deadline and process.poll() is None:
                output = serial.read_text(errors="replace") if serial.exists() else ""
                if "CTF_MEMORY_READY" in output:
                    break
                if "CTF_MEMORY_FAILED" in output:
                    raise RuntimeError(output[-4000:])
                time.sleep(0.25)
            else:
                log.seek(0)
                raise RuntimeError(f"Guest did not signal readiness.\n{log.read()}\n{output[-4000:]}")
            with socket.socket(socket.AF_UNIX) as connection:
                connection.settimeout(90)
                connection.connect(str(work / "qmp.sock"))
                with connection.makefile("rwb") as stream:
                    json.loads(stream.readline())
                    qmp_call(stream, "qmp_capabilities")
                    qmp_call(stream, "stop")
                    qmp_call(stream, "dump-guest-memory", paging=False, protocol=f"file:{dump}")
        finally:
            if process.poll() is None:
                process.kill()
            process.wait()
    return dump


def elf_to_raw(elf, raw, physical_limit=None):
    """Copy ELF PT_LOAD ranges to their original physical addresses."""
    with elf.open("rb") as source, raw.open("wb") as target:
        header_data = source.read(64)
        if len(header_data) != 64:
            raise ValueError("Truncated ELF header.")
        header = struct.unpack("<16sHHIQQQIHHHHHH", header_data)
        if header[0][:6] != b"\x7fELF\x02\x01" or header[1] != 4 or header[9] != 56:
            raise ValueError("Expected a little-endian ELF64 core dump.")
        table_offset, count = header[5], header[10]
        for index in range(count):
            source.seek(table_offset + index * 56)
            segment = source.read(56)
            if len(segment) != 56:
                raise ValueError("Truncated ELF segment header.")
            kind, _, offset, _, physical, size, memsize, _ = struct.unpack("<IIQQQQQQ", segment)
            if size > memsize:
                raise ValueError("ELF segment file size exceeds memory size.")
            if kind != 1 or size == 0:
                continue
            if physical_limit is not None:
                if physical >= physical_limit:
                    continue
                size = min(size, physical_limit - physical)
            source.seek(offset)
            target.seek(physical)
            remaining = size
            while remaining:
                data = source.read(min(remaining, 1024 * 1024))
                if not data:
                    raise ValueError("Truncated QEMU ELF segment.")
                target.write(data)
                remaining -= len(data)
        if target.tell() == 0:
            raise ValueError("No physical memory segments in the QEMU dump.")


def process_pid(listing, name):
    """Resolve a unique process by named columns, never by offset position."""
    columns = None
    matches = []
    for line in listing.splitlines():
        cells = re.sub(r"OFFSET\s+\(V\)", "OFFSET", line).split()
        if "PID" in cells and "COMM" in cells:
            columns = cells
            continue
        if columns is None or len(cells) <= max(columns.index("PID"), columns.index("COMM")):
            continue
        pid, comm = cells[columns.index("PID")], cells[columns.index("COMM")]
        if comm == name and pid.isdigit():
            matches.append(pid)
    if len(matches) != 1:
        raise RuntimeError(f"Expected one Volatility process named {name}; found {len(matches)}.\n{listing}")
    return matches[0]


def verify_capture(vol, raw, symbols, work, expected):
    base = [vol, "--offline", "-f", str(raw), "-s", str(symbols)]
    listing = subprocess.check_output([*base, "linux.pslist.PsList"], text=True)
    (work / "volatility-pslist.txt").write_text(listing)
    dumps = []
    for name, address in PROCESSES.items():
        pid = process_pid(listing, name)
        dest = work / name
        dest.mkdir()
        subprocess.run([*base, "-o", str(dest), "linux.proc.Maps",
                        "--pid", pid, "--address", address, "--dump"], check=True)
        files = list(dest.glob("*.dmp"))
        if len(files) != 1:
            raise RuntimeError(f"Expected one Volatility mapping dump for {name}.")
        dumps.append(files[0])
    if join(*dumps) != expected:
        raise RuntimeError("The two Volatility dumps did not reproduce the evidence manifest.")


def write_player_zip(path, raw, isf, evidence):
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED, compresslevel=6) as bundle:
        bundle.write(raw, raw.name)
        bundle.write(isf, "symbols/linux/" + isf.name)
        for name in ("README.md", "agent.py", "join_clues.py"):
            bundle.write(PLAYER / name, name)
        bundle.write(HERE / "check.py", "check.py")
        bundle.writestr("check-config.json", json.dumps({
            "alert_sha256": evidence_digest(evidence["alert"]),
            "evidence_sha256": evidence_digest(evidence),
        }) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel", required=True, type=Path, help="x86-64 Linux bzImage")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--isf", type=Path, help="Matching Linux .json or .json.xz symbol table")
    source.add_argument("--vmlinux", type=Path, help="Matching unstripped DWARF kernel ELF")
    parser.add_argument("--system-map", type=Path)
    parser.add_argument("--vol", default="vol", help="Path to the Volatility 3 CLI")
    parser.add_argument("--cc", default="cc", help="x86-64 static compiler command, optionally a wrapper")
    parser.add_argument("--work-dir", type=Path, help="Fresh directory to preserve capture diagnostics")
    parser.add_argument("--output", type=Path, default=Path("release"))
    args = parser.parse_args()
    for path in (args.kernel, args.isf, args.vmlinux, args.system_map):
        if path is not None and not path.is_file():
            parser.error(f"Input file is not readable: {path}")
    required = [compiler_command(args.cc)[0], "qemu-system-x86_64", args.vol]
    if args.vmlinux:
        required.append("dwarf2json")
    missing = [command for command in required if shutil.which(command) is None]
    if missing:
        parser.error("Install first: " + ", ".join(missing))
    if args.system_map and not args.vmlinux:
        parser.error("--system-map applies only when generating symbols with --vmlinux.")

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    release = output / "the-tool-said-so-player.zip"
    manifest = output / "private-evidence.json"
    if release.exists() or manifest.exists():
        parser.error("Choose a fresh output directory. A release and its manifest must stay paired.")
    expected = make_evidence()
    if args.work_dir:
        args.work_dir = args.work_dir.resolve()
        args.work_dir.mkdir(parents=True, exist_ok=False)
    context = nullcontext(str(args.work_dir)) if args.work_dir else tempfile.TemporaryDirectory(prefix="ctf-ram-")
    with context as directory:
        work = Path(directory)
        symbols = work / "symbols"
        (symbols / "linux").mkdir(parents=True)
        isf = symbols / "linux" / "lab-kernel.json.xz"
        if args.isf and args.isf.name.endswith(".xz"):
            shutil.copyfile(args.isf, isf)
        elif args.isf:
            with args.isf.open("rb") as source, lzma.open(isf, "wb") as target:
                shutil.copyfileobj(source, target)
        else:
            command = ["dwarf2json", "linux", "--elf", str(args.vmlinux)]
            if args.system_map:
                command += ["--system-map", str(args.system_map)]
            with (work / "kernel.json").open("wb") as data:
                subprocess.run(command, stdout=data, check=True)
            with (work / "kernel.json").open("rb") as source, lzma.open(isf, "wb") as target:
                shutil.copyfileobj(source, target)

        guest = capture(work, args.kernel.resolve(strict=True), initramfs(work, expected, cc=args.cc))
        raw = work / "case-memory.raw"
        # The 256 MiB guest also exports a high-address firmware ROM PT_LOAD.
        # Preserve all RAM addresses, but do not expand player RAM to 4 GiB.
        elf_to_raw(guest, raw, physical_limit=256 * 1024 * 1024)
        verify_capture(args.vol, raw, symbols, work, expected)
        write_player_zip(work / release.name, raw, isf, expected)
        with manifest.open("x") as stream:
            manifest.chmod(0o600)
            json.dump(expected, stream, indent=2)
        with (work / release.name).open("rb") as source, release.open("xb") as target:
            shutil.copyfileobj(source, target)
    print(f"Verified both extractions. Player ZIP and private manifest: {output}")


if __name__ == "__main__":
    main()
