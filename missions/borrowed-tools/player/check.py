#!/usr/bin/env python3
"""Validate the evidence worksheet and reveal the CTF-RPG flag on success."""
import argparse
import hashlib
import hmac
from datetime import datetime, timezone
from ipaddress import ip_address
import json
from pathlib import Path
import sys

FIELDS = ('suspicious_session', 'ordered_process_guids', 'destination_ip',
          'transfer_time', 'evidence_event_ids', 'benign_session', 'benign_approval_id')


def utc(value):
    if not isinstance(value, str):
        raise ValueError('timestamp must be text')
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('timezone required')
    return result.astimezone(timezone.utc)


def normalize(field, value):
    if field == 'transfer_time':
        return utc(value).isoformat()
    if field in ('ordered_process_guids', 'evidence_event_ids'):
        count = 4 if field == 'ordered_process_guids' else 12
        if (not isinstance(value, list) or len(value) != count
                or not all(isinstance(v, str) and v.strip() for v in value)
                or len(set(value)) != count):
            raise ValueError(f'expected {count} distinct nonblank identifiers')
        return sorted(value) if field == 'evidence_event_ids' else value
    if not isinstance(value, str) or not value.strip():
        raise ValueError('expected nonblank text')
    if field == 'destination_ip':
        ip_address(value)
    return value


def validate(answers):
    if not isinstance(answers, dict):
        return ['worksheet: expected a JSON object']
    errors = []
    if set(answers) - set(FIELDS):
        errors.append('worksheet: unexpected fields')
    for field in FIELDS:
        try:
            normalize(field, answers.get(field))
        except (ValueError, OverflowError) as exc:
            errors.append(f'{field}: {exc}')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--answers', required=True, type=Path)
    args = parser.parse_args()
    try:
        answers = json.loads(args.answers.read_text())
    except (OSError, UnicodeError, ValueError):
        print('worksheet: cannot read valid JSON answers', file=sys.stderr)
        return 1
    errors = validate(answers)
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    normalized = {field: normalize(field, answers[field]) for field in FIELDS}
    encoded = json.dumps(normalized, sort_keys=True, separators=(',', ':')).encode()
    key = hashlib.sha256(encoded).digest()
    if not hmac.compare_digest(hashlib.sha256(key).hexdigest(),
                               '9fa2598322b72d6af9a7b38f843d1f6a76be76c6f71b8f2067f34a4026fd0dc9'):
        print('Worksheet incorrect; revisit your evidence correlations.', file=sys.stderr)
        return 1
    reward = bytes.fromhex('7a24d5111c388d869c041e4c7c54')
    print('PASS: submit this flag to CTF-RPG: ' +
          bytes(a ^ b for a, b in zip(reward, key)).decode('ascii'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
