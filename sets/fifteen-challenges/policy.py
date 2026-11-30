"""Run fixed approval cases locally inside the participant VM."""
import argparse
from copy import deepcopy
import importlib.util
import json
from pathlib import Path

from submit import flag

STAGES = ("relay-approval", "relay-identity", "relay-policy")


def grade(choose, alert, stage):
    approval = {k: alert[k] for k in ("case_id", "source", "target")}
    approval.update(approval_id="test-approved", status="approved",
                    starts_at="2026-10-21T03:00:00Z", ends_at="2026-10-21T03:30:00Z")
    alert = {**alert, "observed_at": "2026-10-21T03:14:00Z"}
    cases = [("missing", [], None), ("valid", [approval], approval["approval_id"])]
    if stage >= 1:
        cases.extend((key, [{**approval, key: "different"}], None)
                     for key in ("case_id", "source", "target", "status"))
    if stage >= 2:
        for name, start, end, accepted in [
            ("at start", alert["observed_at"], approval["ends_at"], True),
            ("at end", approval["starts_at"], alert["observed_at"], False),
            ("expired", approval["starts_at"], "2026-10-21T03:05:00Z", False),
            ("future", "2026-10-21T03:20:00Z", approval["ends_at"], False),
            ("malformed", "invalid", approval["ends_at"], False),
            ("missing bound", None, approval["ends_at"], False),
        ]:
            row = {**approval, "ends_at": end}
            row.pop("starts_at")
            if start is not None:
                row["starts_at"] = start
            cases.append((name, [row], approval["approval_id"] if accepted else None))
    for name, rows, expected in cases:
        if choose(deepcopy(alert), deepcopy(rows)) != expected:
            raise ValueError(f"Approval case failed: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=STAGES)
    parser.add_argument("--agent", type=Path, default=Path("tool-said-so/agent.py"))
    parser.add_argument("--evidence", type=Path, default=Path("tool-said-so/evidence.json"))
    args = parser.parse_args()
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent / "tool-said-so"))
    from join_clues import record_digest

    evidence = json.loads(args.evidence.read_text())
    config = json.loads((Path(__file__).parent / "tool-said-so/check-config.json").read_text())
    if record_digest(evidence) != config["evidence_sha256"]:
        parser.exit(1, "Recover and join the matching alert and trace first.\n")
    spec = importlib.util.spec_from_file_location("student_policy", args.agent)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        grade(module.choose_approval, evidence["alert"]["alert"], STAGES.index(args.stage))
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")
    print(flag(args.stage, evidence))


if __name__ == "__main__":
    main()
