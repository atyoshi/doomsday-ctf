#!/usr/bin/env python3
"""Build and actually execute Part 5 using Linux amd64, natively or Docker.

No host installs. Docker uses an ordinary ephemeral Debian 12 build container.
PRIVATE verification records document the build; never publish them.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ORGANIZER = ROOT / 'missions/relay-diagnostic/organizer'
IMAGE = 'doomsday-additional-builder:bookworm'


def run(command):
    result = subprocess.run([str(v) for v in command], text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError('Command failed: ' + ' '.join(map(str, command)) + '\n' + result.stdout + result.stderr)
    return result.stdout


def build(output, backend='auto'):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    # No stale executable/report may stand in for this build's verification.
    binary = output / 'relay-diag'
    report_path = output / 'verification.private.json'
    binary.unlink(missing_ok=True)
    report_path.unlink(missing_ok=True)
    spec = importlib.util.spec_from_file_location('private_diagnostic', ORGANIZER / 'generate.py')
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    source = generator.generate(output / 'relay_diag.c')
    native = (platform.system() == 'Linux' and platform.machine() in ('x86_64', 'amd64'))
    if backend == 'auto':
        backend = 'native' if native else 'docker'
    if backend == 'native' and not native:
        raise RuntimeError('Native build requires Linux x86_64; use --backend docker or run this builder on Debian 12 amd64.')
    if backend == 'docker':
        if not shutil.which('docker'):
            raise RuntimeError('Docker CLI unavailable; run this builder on Debian 12 amd64 with cc and binutils installed.')
        try:
            run(['docker', 'info', '--format', '{{.OSType}}'])
        except RuntimeError as error:
            raise RuntimeError('Docker daemon unavailable. Start the existing Docker daemon or run --backend native on Debian 12 amd64.\n' + str(error))
        dockerfile = ORGANIZER / 'Dockerfile'
        build_log = run(['docker', 'build', '--platform', 'linux/amd64', '-t', IMAGE,
                         '-f', dockerfile, ORGANIZER])
        (output / 'docker-build.private.log').write_text(build_log)
        base = ['docker', 'run', '--rm', '--platform', 'linux/amd64', '--network', 'none',
                '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges',
                '--user', f'{os.getuid()}:{os.getgid()}', '--mount',
                f'type=bind,source={output},target=/build', '-w', '/build', IMAGE]
        command = ['cc', '-O0', '-fno-inline', '-o', 'relay-diag', 'relay_diag.c']
        run(base + command)
        # Read-only mount and root filesystem for execution, not just the compile.
        readonly = ['docker', 'run', '--rm', '--platform', 'linux/amd64', '--network', 'none',
                    '--read-only', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges',
                    '--user', f'{os.getuid()}:{os.getgid()}', '--mount',
                    f'type=bind,source={output},target=/build,readonly', '-w', '/build', IMAGE]
        stdout = run(readonly + ['./relay-diag'])
        symbols = run(readonly + ['nm', 'relay-diag'])
        sections = run(readonly + ['readelf', '-S', 'relay-diag'])
        compiler = run(readonly + ['cc', '--version'])
        system = run(readonly + ['cat', '/etc/os-release'])
        image_id = run(['docker', 'image', 'inspect', IMAGE, '--format', '{{.Id}}']).strip()
    else:
        for tool in ('cc', 'nm', 'readelf'):
            if not shutil.which(tool):
                raise RuntimeError('Missing Linux builder prerequisite: ' + tool + '; no host installation attempted.')
        command = ['cc', '-O0', '-fno-inline', '-o', str(binary), str(source)]
        run(command)
        stdout = run([binary])
        symbols = run(['nm', binary])
        sections = run(['readelf', '-S', binary])
        compiler = run(['cc', '--version'])
        system = Path('/etc/os-release').read_text()
        image_id = None
    data = binary.read_bytes()
    if (data[:6] != b'\x7fELF\x02\x01' or len(data) < 64
            or int.from_bytes(data[18:20], 'little') != 62):
        raise RuntimeError('Output is not Linux ELF64 little-endian x86_64')
    if generator.FLAG in data:
        raise RuntimeError('Full plaintext unexpectedly present in player binary')
    if '.debug_info' in sections or ' decode_message' not in symbols:
        raise RuntimeError('Required decode_message symbol missing or forbidden debug source present')
    if stdout != 'Relay diagnostic ready. Inspect the binary to recover the message.\n':
        raise RuntimeError('Normal diagnostic execution did not report only its status')
    report = dict(backend=backend, sha256=hashlib.sha256(data).hexdigest(), bytes=len(data),
                  stdout=stdout, returncode=0, symbol_present=True, plaintext_absent=True,
                  compile_command=command, compiler=compiler, os_release=system, image_id=image_id)
    report_path.write_text(json.dumps(report, indent=2) + '\n')
    (output / 'symbols.private.txt').write_text(symbols)
    (output / 'sections.private.txt').write_text(sections)
    print(f'VERIFIED Linux ELF64 x86_64: {binary}\nSHA256 {report["sha256"]}\nPrivate execution report: {report_path}')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'build/additional/relay-diagnostic')
    parser.add_argument('--backend', choices=('auto', 'native', 'docker'), default='auto')
    args = parser.parse_args()
    try:
        build(args.output, args.backend)
    except (OSError, RuntimeError) as error:
        print('BUILD BLOCKED: ' + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
