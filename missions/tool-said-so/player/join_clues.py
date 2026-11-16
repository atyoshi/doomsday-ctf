#!/usr/bin/env python3
"""Join the alert and trace records recovered from two process mappings."""

import argparse
import json
from pathlib import Path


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
            raise ValueError('Record has no usable receipt.')
    actions = [event.get('arguments', {}).get('case_id') for event in trace.get('events', [])
               if event.get('type') == 'tool_call' and event.get('tool') == 'close_alert']
    if actions != [case_id]:
        raise ValueError('Trace closure conflicts with the recovered case.')
    return {"alert": alert, "trace": trace}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("alert_dump", type=Path)
    parser.add_argument("trace_dump", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("evidence.json"))
    args = parser.parse_args()
    args.output.write_text(json.dumps(join(args.alert_dump, args.trace_dump), indent=2) + "\n")
    print(f"Wrote {args.output}")
    print(json.loads(args.output.read_text())["trace"]["receipt"])
