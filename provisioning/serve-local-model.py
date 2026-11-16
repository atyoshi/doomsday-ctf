#!/usr/bin/env python3
"""Validate and optionally run an approved llama.cpp CPU server; no downloads."""
import argparse
import os
from pathlib import Path
import shlex
import sys
from guest_setup import verify_digest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--server', type=Path, required=True, help='absolute path to approved llama-server executable')
    p.add_argument('--gguf', type=Path, required=True, help='absolute path to licensed tool-capable GGUF weights')
    p.add_argument('--sha256', required=True, help='trusted publisher SHA256, not a value invented after download')
    p.add_argument('--port', type=int, default=8080)
    p.add_argument('--threads', type=int, default=max(1, min(os.cpu_count() or 2, 8)))
    p.add_argument('--run', action='store_true', help='explicitly start foreground CPU inference server')
    args = p.parse_args()
    if not 1 <= args.port <= 65535 or not 1 <= args.threads <= 256:
        p.error('invalid port or thread count')
    if not args.server.is_absolute() or not args.server.is_file() or not os.access(args.server, os.X_OK):
        p.error('server must be an existing absolute executable path')
    if not args.gguf.is_absolute() or not args.gguf.is_file():
        p.error('GGUF must be an existing absolute file path')
    verify_digest(args.gguf, args.sha256)
    with args.gguf.open('rb') as source:
        if source.read(4) != b'GGUF':
            raise ValueError('Not a GGUF model')
    command = [str(args.server), '-m', str(args.gguf), '--host', '127.0.0.1',
               '--port', str(args.port), '--threads', str(args.threads),
               '-ngl', '0', '--jinja', '--alias', 'ssh-triage-lab', '-c', '8192']
    if not args.run:
        print('Validated; not started. Proposed loopback-only CPU command: ' + shlex.join(command))
        return 0
    os.execv(command[0], command)


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as exc:
        print(f'LOCAL_MODEL_FAILED: {exc}', file=sys.stderr)
        raise SystemExit(1)
