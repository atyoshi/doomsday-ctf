#!/usr/bin/env python3
"""Build the relay diagnostic with the pinned local Linux amd64 image."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

IMAGE = 'doomsday-additional-builder@sha256:c7fdd9fd1f97febaa7537cfbe960ae2dfec2354d81ac6e5210742d700e7bceb1'


def build(output):
    from generate import generate

    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as directory:
        directory = Path(directory)
        generate(directory / 'relay_diag.c')
        subprocess.run(
            ['docker', 'run', '--rm', '--pull=never', '--platform=linux/amd64',
             '--network=none', '--read-only', '--cap-drop=ALL',
             '--security-opt=no-new-privileges', '--user', f'{os.getuid()}:{os.getgid()}',
             '--env', 'TMPDIR=/build', '--workdir=/build',
             '--mount', f'type=bind,source={directory},target=/build', IMAGE,
             'cc', '-O0', '-fno-inline', '-o', 'relay-diag', 'relay_diag.c'],
            check=True,
        )
        binary = output / 'relay-diag'
        (directory / binary.name).replace(binary)
    return binary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path, help='directory for relay-diag')
    print(build(parser.parse_args().output))
