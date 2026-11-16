#!/usr/bin/env python3
"""One inspectable, local classroom checker; no network or command execution."""
import argparse
import hashlib
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

# Populated from the evidence fixture by the private organizer generator.
EXPECTED = {'suspicious_session': 'bff44b283a783d03bd22171c4d629055a72bb83810f665ed756cd31ff756b247', 'ordered_process_guids': '0ceb4277af6d8f494d1a364a49ccb34f4115247009c858226cc89473b3532817', 'destination_ip': '692c33e1d1991647fc6540f2bde6cab660460082dde976015cfc16b4a0e42cd8', 'transfer_time': '71b859df23ec66fd89a4986ef483865c0b10d0735aa6bfdb1db2df74fcada2d5', 'evidence_event_ids': '5d8fb772c563a93135f4ac6fed64387d81e4f7ee29d94e6c9df07eebd3386c7c', 'benign_session': '705b5761f5f3222166876be5617158944d53a42b48af277ed09d483edf536153', 'benign_approval_id': 'bbfe8690b6a6bad60357a32c378b55ba07ecdda013e5b0b3e79fa125fbdb2a49'}  # GENERATED_WORKSHEET


def utc(value):
    if not isinstance(value, str):
        raise ValueError('timestamp must be text')
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('timezone required')
    return result.astimezone(timezone.utc)


def fingerprint(field, value):
    """Canonical field commitment, not an anti-cheat boundary."""
    if field == 'transfer_time':
        value = utc(value).isoformat()
    elif field in ('ordered_process_guids', 'evidence_event_ids'):
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            raise ValueError('expected identifiers')
        if field == 'evidence_event_ids':
            if len(value) != len(set(value)):
                raise ValueError('duplicate citations')
            value = sorted(value)
    elif not isinstance(value, str):
        raise ValueError('expected text')
    return hashlib.sha256(json.dumps(value, separators=(',', ':'), ensure_ascii=True).encode()).hexdigest()


def validate(answers):
    if not isinstance(answers, dict):
        return ['worksheet: expected a JSON object']
    errors = []
    if set(answers) - set(EXPECTED):
        errors.append('worksheet: unexpected fields')
    for field, expected in EXPECTED.items():
        actual = answers.get(field)
        try:
            valid = fingerprint(field, actual) == expected
        except (ValueError, TypeError, OverflowError):
            valid = False
        if not valid:
            errors.append(field + ': incorrect or missing')
    if not EXPECTED:
        errors.append('worksheet: checker has not been generated; ask the organizer')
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
    print('FLAG{l@tv3r1a}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
