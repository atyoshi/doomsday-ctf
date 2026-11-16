#!/usr/bin/env python3
"""Write nonsecret kit model configuration only with --apply; never accept API keys."""
import argparse
import ipaddress
import json
import os
from pathlib import Path
import re
import shlex
import urllib.request
from urllib.parse import urlsplit


def validate_url(value):
    try:
        parsed = urlsplit(value)
        host = parsed.hostname
        loopback = host == 'localhost' or ipaddress.ip_address(host or '').is_loopback
    except ValueError:
        # A DNS name is allowed over TLS, but never as an unencrypted remote URL.
        parsed = urlsplit(value)
        host = parsed.hostname
        loopback = host == 'localhost'
    if (not host or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment or any(c.isspace() for c in value)
            or parsed.scheme not in ('http', 'https')
            or (parsed.scheme == 'http' and not loopback)
            or not parsed.path.rstrip('/').endswith('/v1')):
        raise ValueError('Use HTTPS or loopback HTTP API base ending /v1; credentials, queries and fragments forbidden')
    return value.rstrip('/')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--url', required=True, help='OpenAI-compatible API base, ending /v1; no embedded secrets')
    p.add_argument('--model', required=True)
    p.add_argument('--output', type=Path, default=Path.home() / '.config/doomsday/model.env')
    p.add_argument('--apply', action='store_true', help='explicitly create configuration; refuses existing file')
    p.add_argument('--probe', action='store_true', help='make a real minimal chat request (not full lab acceptance)')
    args = p.parse_args()
    try:
        url = validate_url(args.url)
    except ValueError as exc:
        p.error(str(exc))  # Never echo the input URL: it might contain a secret.
    if not re.fullmatch(r'[A-Za-z0-9_./:@+-]{1,200}', args.model):
        p.error('invalid model identifier')
    if args.probe:
        request = urllib.request.Request(url + '/chat/completions',
            data=json.dumps({'model': args.model, 'messages': [{'role': 'user', 'content': 'Reply with READY.'}],
                             'temperature': 0, 'max_tokens': 16, 'stream': False}).encode(),
            headers={'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                data = json.load(response)
            if not isinstance(data['choices'][0]['message']['content'], str):
                raise ValueError('invalid response')
        except Exception:
            # Do not print service responses, HTTP exception URLs or headers.
            print('MODEL_PROBE_FAILED: inspect the approved server privately; no fallback was substituted.')
            return 1
        print('MODEL_CHAT_RESPONDED: basic chat only; four-case tool-calling rehearsal still required.')
    if args.apply:
        args.output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        content = f'export CTF_MODEL_URL={shlex.quote(url)}\nexport CTF_MODEL={shlex.quote(args.model)}\n'
        fd = os.open(str(args.output), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, 'w') as target:
            target.write(content)
        print('Model environment created privately. Source it in the student checker shell; no API key stored.')
    else:
        print('Configuration validated, not written (use --apply to create).')
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except OSError:
        print('MODEL_CONFIG_FAILED: output exists or is not writable; existing configuration was not replaced.')
        raise SystemExit(1)
