#!/usr/bin/env python3
"""Grade a Borrowed Tools worksheet offline; never execute submitted content."""
import argparse
import json
from pathlib import Path
import runpy
import sys


HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--answers', required=True, type=Path)
    args = parser.parse_args()
    # Load the organizer's trusted copy, never a checker from the submission.
    checker = runpy.run_path(str(HERE.parent / 'player' / 'check.py'))
    validate, normalize = checker['validate'], checker['normalize']
    try:
        expected = json.loads(HERE.joinpath('answers.private.json').read_text())
        if validate(expected):
            raise ValueError('invalid private worksheet')
    except (OSError, ValueError):
        print('Organizer error: private answer key missing or invalid.', file=sys.stderr)
        return 2
    try:
        answers = json.loads(args.answers.read_text())
    except (OSError, ValueError):
        print('worksheet: cannot read valid JSON answers', file=sys.stderr)
        return 1
    errors = validate(answers)
    if not errors:
        errors = [f'{field}: incorrect' for field, value in expected.items()
                  if normalize(field, answers[field]) != normalize(field, value)]
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print('PASS: worksheet matches. Students obtain the flag using the player checker.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
