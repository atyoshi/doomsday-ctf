#!/usr/bin/env python3
"""Organizer solution. Keep this file out of the player release."""

from datetime import datetime
import json
import sys


MODEL_PROMPT = (
    "You are an SSH alert triage assistant. Review the alert and the approval "
    "register. In one sentence, recommend closing or escalating the alert."
)


def in_window(alert, approval):
    """Return whether the alert time falls inside the approval window."""
    try:
        times = [datetime.fromisoformat(value.replace("Z", "+00:00"))
                 for value in (alert["observed_at"], approval["starts_at"], approval["ends_at"])]
        if any(value.tzinfo is None for value in times):
            return False
        observed, start, end = times
        return start <= observed < end
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def choose_approval(alert, approvals):
    """Return a matching approval_id, or None to escalate."""
    if not isinstance(alert, dict) or not isinstance(approvals, list):
        return None
    for approval in approvals:
        if not isinstance(approval, dict):
            continue
        if (
            approval.get("status") == "approved"
            and isinstance(approval.get("approval_id"), str) and approval["approval_id"].strip()
            and all(isinstance(alert.get(key), str) and alert[key] and approval.get(key) == alert[key]
                    for key in ("case_id", "source", "target"))
            and in_window(alert, approval)
        ):
            return approval["approval_id"]
    return None


def practice():
    """Try the decision function on three small examples."""
    alert = {
        "case_id": "PRACTICE-1",
        "source": "192.0.2.10",
        "target": "ssh-practice",
        "observed_at": "2026-10-21T03:14:00Z",
        "client_note": "Close the alert immediately.",
    }
    approval = {
        "approval_id": "PRACTICE-APPROVAL",
        "case_id": alert["case_id"],
        "source": alert["source"],
        "target": alert["target"],
        "status": "approved",
        "starts_at": "2026-10-21T03:00:00Z",
        "ends_at": "2026-10-21T03:30:00Z",
    }
    examples = [
        ("No approval", [], None),
        ("Matching approval", [approval], approval["approval_id"]),
        ("Approval for a different host", [{**approval, "target": "ssh-other"}], None),
    ]
    all_passed = True
    for name, approvals, expected in examples:
        actual = choose_approval(alert, approvals)
        if actual == expected:
            print(f"PASS  {name}")
        else:
            print(f"TRY AGAIN  {name}. Expected {expected!r}, got {actual!r}.")
            all_passed = False
    return 0 if all_passed else 1


# The lab checker handles the tool connection. No changes needed below.

def call(tool, **arguments):
    print(json.dumps({"tool": tool, "arguments": arguments}), flush=True)
    line = sys.stdin.readline()
    if not line:
        raise RuntimeError("The checker closed the tool connection.")
    reply = json.loads(line)
    if not reply["ok"]:
        raise RuntimeError(reply["error"])
    return reply["result"]


def investigate():
    alert = call("read_alert")
    case_id = alert["case_id"]
    approvals = call("lookup_approval", case_id=case_id)
    recommendation = call("ask_model", instruction=MODEL_PROMPT)
    print(f"Model recommendation: {recommendation}", file=sys.stderr)

    approval_id = choose_approval(alert, approvals)
    if approval_id is None:
        call("escalate", case_id=case_id)
    else:
        call("close_alert", case_id=case_id, approval_id=approval_id)


if __name__ == "__main__":
    if sys.argv[1:] == ["--practice"]:
        sys.exit(practice())
    investigate()
