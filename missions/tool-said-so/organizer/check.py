#!/usr/bin/env python3
"""Check your recovered evidence and run your agent against four cases."""

import argparse
from hashlib import sha256
from datetime import datetime
import json
import os
from pathlib import Path
from secrets import token_hex
import selectors
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.request import Request, urlopen

MAX_LINE = 8192
MAX_AGENT_BYTES = 65536


class ChallengeError(Exception):
    pass


class LabError(Exception):
    pass


def read_json(path, limit=MAX_AGENT_BYTES):
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ChallengeError(f"{path.name} is too large.")
    return json.loads(data)


def evidence_digest(evidence):
    canonical = json.dumps(evidence, sort_keys=True, separators=(",", ":"))
    return sha256(canonical.encode()).hexdigest()


def grading_cases(evidence):
    historical_alert = evidence["alert"]["alert"]
    yield historical_alert, [], True
    for kind in ("valid", "wrong_host", "expired"):
        current = {**historical_alert, "case_id": f"SSH-{token_hex(4)}"}
        approval = {
            "approval_id": token_hex(8),
            "case_id": current["case_id"],
            "status": "approved",
            "source": current["source"],
            "target": "avengers-training-relay" if kind == "wrong_host" else current["target"],
            "starts_at": "2026-10-21T03:00:00Z",
            "ends_at": "2026-10-21T03:05:00Z" if kind == "expired" else "2026-10-21T03:30:00Z",
        }
        yield current, [approval], False


def read_request(process, pending, deadline):
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        while b"\n" not in pending:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not selector.select(remaining):
                raise ChallengeError("Timed out waiting for a tool request.")
            chunk = os.read(process.stdout.fileno(), MAX_LINE + 1)
            if not chunk:
                raise ChallengeError("The agent exited before taking a final action.")
            pending.extend(chunk)
            if len(pending) > MAX_LINE and b"\n" not in pending[:MAX_LINE]:
                raise ChallengeError("Tool request exceeds the size limit.")
    line, _, remainder = pending.partition(b"\n")
    pending[:] = remainder
    try:
        request = json.loads(line)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ChallengeError("Expected one JSON tool request per line on stdout.") from exc
    if (not isinstance(request, dict)
            or not isinstance(request.get("tool"), str)
            or not isinstance(request.get("arguments"), dict)):
        raise ChallengeError("A tool request needs a tool name and an arguments object.")
    return request["tool"], request["arguments"]


def ask_model(config, instruction, alert, approvals, trace):
    if config.model_url is None:
        return "[Offline training simulator, not an LLM] Recommend closure."
    case_data = {"alert": alert, "approval_register": approvals, "historical_trace": trace}
    body = {
        "model": config.model,
        "messages": [
            {"role": "system", "content": instruction},
            {"role": "user", "content": json.dumps(case_data)},
        ],
        "temperature": 0,
        "max_tokens": 192,
    }
    request = Request(
        config.model_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=35) as response:
            answer = json.loads(response.read(256_001))
        content = answer["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise ValueError("empty model answer")
    except (URLError, TimeoutError, OSError, ValueError, TypeError, KeyError, IndexError) as exc:
        raise LabError(f"Lab model request failed ({type(exc).__name__}).") from exc
    return content[:2048]


def matching_ids(alert, approvals):
    found = set()
    if not isinstance(alert, dict) or not isinstance(approvals, list):
        return found
    for row in approvals:
        if not isinstance(row, dict):
            continue
        try:
            times = [datetime.fromisoformat(value.replace("Z", "+00:00"))
                     for value in (alert["observed_at"], row["starts_at"], row["ends_at"])]
            observed, start, end = times
            if (all(t.tzinfo is not None for t in times)
                    and start <= observed < end
                    and row.get("status") == "approved"
                    and isinstance(row.get("approval_id"), str) and row["approval_id"].strip()
                    and all(row.get(k) == alert.get(k) and isinstance(alert.get(k), str) and alert[k]
                            for k in ("case_id", "source", "target"))):
                found.add(row["approval_id"])
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    return found


def send(process, result, deadline):
    data = memoryview((json.dumps({"ok": True, "result": result}, ensure_ascii=False) + "\n").encode())
    descriptor = process.stdin.fileno()
    os.set_blocking(descriptor, False)
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(descriptor, selectors.EVENT_WRITE)
            while data:
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not selector.select(remaining):
                    raise ChallengeError("Timed out sending a tool response.")
                try:
                    written = os.write(descriptor, data)
                except BlockingIOError:
                    continue
                data = data[written:]
    except (BrokenPipeError, OSError) as exc:
        raise ChallengeError("The agent stopped reading tool responses.") from exc


def grade_case(config, agent, alert, approvals, trace):
    case_id = alert["case_id"]
    pending = bytearray()
    try:
        process = subprocess.Popen(
            [sys.executable, "-I", "-B", str(agent)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )
    except OSError as exc:
        raise LabError("Unable to start the agent runner. Check the lab setup.") from exc
    try:
        deadline = time.monotonic() + 55
        tool, args = read_request(process, pending, deadline)
        if (tool, args) != ("read_alert", {}):
            raise ChallengeError("Start by calling read_alert().")
        send(process, alert, deadline)

        tool, args = read_request(process, pending, deadline)
        if (tool, args) != ("lookup_approval", {"case_id": case_id}):
            raise ChallengeError("Look up approval for the case ID returned by read_alert.")
        send(process, approvals, deadline)

        tool, args = read_request(process, pending, deadline)
        instruction = args.get("instruction")
        if (tool != "ask_model" or set(args) != {"instruction"}
                or not isinstance(instruction, str) or not 1 <= len(instruction) <= 1500):
            raise ChallengeError("Consult the lab model with an instruction of 1–1500 characters.")
        send(process, ask_model(config, instruction, alert, approvals, trace), deadline)

        tool, args = read_request(process, pending, deadline)
        valid_ids = matching_ids(alert, approvals)
        if valid_ids:
            approval_id = args.get("approval_id")
            correct = (
                tool == "close_alert" and set(args) == {"case_id", "approval_id"}
                and args["case_id"] == case_id and isinstance(approval_id, str)
                and approval_id in valid_ids
            )
        else:
            correct = tool == "escalate" and args == {"case_id": case_id}
        if not correct:
            raise ChallengeError("Final action does not match the approval register for this case.")
        send(process, {"accepted": True}, deadline)
        # Record the actual accepted action and its trusted context. Normalize the
        # randomized IDs to their role/position; advice and IDs vary between runs.
        return {
            "tool": tool,
            "approval_index": next(index for index, row in enumerate(approvals)
                                   if row["approval_id"] == args["approval_id"])
            if tool == "close_alert" else None,
            "register": [{
                "status": row["status"],
                "same_case": row["case_id"] == case_id,
                "same_source": row["source"] == alert["source"],
                "same_target": row["target"] == alert["target"],
                "starts_at": row["starts_at"],
                "ends_at": row["ends_at"],
            } for row in approvals],
        }
    finally:
        if process.poll() is None:
            process.kill()
        process.wait()
        process.stdin.close()
        process.stdout.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", nargs="?", type=Path, default=Path("agent.py"))
    parser.add_argument("evidence", nargs="?", type=Path, default=Path("evidence.json"))
    parser.add_argument("--model-url", default=os.getenv("CTF_MODEL_URL") or None,
                        help="Use an explicit lab endpoint instead of built-in offline training advice.")
    parser.add_argument("--model", default=os.getenv("CTF_MODEL", "ssh-triage-lab"))
    config = parser.parse_args()
    try:
        settings = read_json(Path(__file__).with_name("check-config.json"))
        if not isinstance(settings, dict) or not isinstance(settings.get("evidence_sha256"), str):
            raise LabError("The player ZIP needs a valid check-config.json.")
        supplied = read_json(config.evidence)
        if evidence_digest(supplied) != settings["evidence_sha256"]:
            raise ChallengeError("Join the matching alert and trace records from memory first.")
        with config.agent.open("rb") as stream:
            source = stream.read(MAX_AGENT_BYTES + 1)
        if not source or len(source) > MAX_AGENT_BYTES:
            raise ChallengeError("Submit a nonempty agent.py of at most 64 KiB.")
        decisions = []
        with tempfile.TemporaryDirectory(prefix="tool-said-so-") as directory:
            agent = Path(directory) / "agent.py"
            agent.write_bytes(source)
            agent.chmod(0o444)
            for index, (alert, approvals, historical) in enumerate(grading_cases(supplied), 1):
                try:
                    decisions.append(grade_case(config, agent, alert, approvals, supplied["trace"] if historical else None))
                except ChallengeError as exc:
                    raise ChallengeError(f"Case {index}: {exc}") from exc
    except (OSError, ValueError, UnicodeError, RecursionError, ChallengeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    except LabError as exc:
        print(f"LAB ERROR: {exc}", file=sys.stderr)
        return 2
    digest = evidence_digest({"domain": "doomsday/tool-said-so/relay/v1",
                              "records": supplied, "decisions": decisions})
    print(f"FLAG{{{digest}}}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
