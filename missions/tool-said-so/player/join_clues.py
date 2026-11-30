#!/usr/bin/env python3
"""Join the alert and trace records recovered from two process mappings."""

import argparse
from hashlib import sha256
import json
from pathlib import Path


def record_digest(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def checkpoint_flag(part, data):
    return "FLAG{" + record_digest({"domain": f"doomsday/tool-said-so/{part}/v1", "records": data}) + "}"


def records(path, marker):
    found = {}
    for fragment in path.read_bytes().split(marker)[1:]:
        line = fragment.split(b"\n", 1)[0]
        row = json.loads(line)
        key = row["case_id"]
        if key in found:
            raise ValueError(f"Duplicate case ID in {path.name}: {key}")
        found[key] = row
    return found


def join(alert_dump, trace_dump):
    alerts = records(alert_dump, b"SSH_ALERT ")
    traces = records(trace_dump, b"SSH_TRACE ")
    overlap = alerts.keys() & traces.keys()
    if len(overlap) != 1:
        raise ValueError(f"Expected one shared case ID, found {len(overlap)}.")
    case_id = overlap.pop()
    alert, trace = alerts[case_id], traces[case_id]
    if alert.get("alert", {}).get("case_id") != case_id:
        raise ValueError("Alert identity conflicts with its record wrapper.")
    outputs = [event.get("output") for event in trace.get("events", [])
               if event.get("type") == "tool_result" and event.get("tool") == "read_alert"]
    if outputs != [alert["alert"]]:
        raise ValueError("Trace does not contain the same recovered alert.")
    for record in (alert, trace):
        if not isinstance(record.get('receipt'), str) or not record['receipt'].strip():
            raise ValueError('Record has no usable legacy evidence token.')
    actions = [event.get('arguments', {}).get('case_id') for event in trace.get('events', [])
               if event.get('type') == 'tool_call' and event.get('tool') == 'close_alert']
    if actions != [case_id]:
        raise ValueError('Trace closure conflicts with the recovered case.')
    return {"alert": alert, "trace": trace}


def verify_alert(path, digest):
    matches = [row for row in records(path, b"SSH_ALERT ").values() if record_digest(row) == digest]
    if len(matches) != 1:
        raise ValueError("No verified alert record. Check the ingest PID and mapping address.")
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--alert-only", action="store_true", help="Verify the ingest dump and print the Part 1 flag.")
    parser.add_argument("alert_dump", type=Path)
    parser.add_argument("trace_dump", nargs="?", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("evidence.json"))
    args = parser.parse_args()
    if args.alert_only and args.trace_dump is not None:
        parser.error("--alert-only takes just the ingest dump.")
    if not args.alert_only and args.trace_dump is None:
        parser.error("Part 2 needs both the ingest and triage dumps.")
    try:
        settings = json.loads(Path(__file__).with_name("check-config.json").read_text())
        if args.alert_only:
            alert = verify_alert(args.alert_dump, settings["alert_sha256"])
            print(checkpoint_flag("alert", alert))
        else:
            evidence = join(args.alert_dump, args.trace_dump)
            if record_digest(evidence) != settings["evidence_sha256"]:
                raise ValueError("The joined records do not match the evidence for this lab.")
            args.output.write_text(json.dumps(evidence, indent=2) + "\n")
            print(f"Wrote {args.output}")
            print(checkpoint_flag("trace", evidence))
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")


if __name__ == "__main__":
    main()
