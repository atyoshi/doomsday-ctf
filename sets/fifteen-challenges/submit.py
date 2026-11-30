"""Check a JSON answer from the event VM and print its scoreboard flag."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(domain, challenge, answer):
    data = json.dumps([domain, challenge, answer], sort_keys=True,
                      separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return hashlib.sha256(data.encode("ascii")).hexdigest()


def flag(challenge, answer):
    return "FLAG{" + digest("doom-event-reward-v1", challenge, answer) + "}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("challenge")
    parser.add_argument("answer", type=Path)
    args = parser.parse_args()
    try:
        expected = json.loads(Path(__file__).with_name("checks.json").read_text())
        answer = json.loads(args.answer.read_text())
        if digest("doom-event-check-v1", args.challenge, answer) != expected[args.challenge]:
            parser.exit(1, "Answer did not match. Check the evidence and JSON format.\n")
    except (OSError, KeyError, ValueError) as exc:
        parser.exit(2, f"Cannot check answer: {exc}\n")
    print(flag(args.challenge, answer))


if __name__ == "__main__":
    main()
