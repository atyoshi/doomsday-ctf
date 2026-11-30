"""Build participant files and a private catalog from the verified baseline."""
import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

from policy import STAGES
from submit import digest, flag

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RELAY, OFFICE, ORBIT = "post-office", "latverian-offices", "orbital-station"


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def build(args):
    args.output.mkdir(parents=True, exist_ok=True)
    rows, checks, templates, proofs = [], {}, {}, {}
    with tempfile.TemporaryDirectory() as directory, ZipFile(args.baseline) as baseline:
        player = Path(directory)
        names = [n for n in baseline.namelist()
                 if n.startswith(("tool-said-so/", "borrowed-tools/", "relay-diagnostic/"))]
        with baseline.open("tool-said-so/case-memory.raw") as archived, (args.dumps / "case-memory.raw").open("rb") as recovered:
            if file_digest(archived, "sha256").digest() != file_digest(recovered, "sha256").digest():
                raise ValueError("The archived capture does not match the capture used for the verified dumps.")
        baseline.extractall(player, names)
        relay = player / "tool-said-so"
        files = player / "borrowed-tools"
        for mission in ("tool-said-so", "borrowed-tools", "relay-diagnostic"):
            source = ROOT / "missions" / mission / "player"
            for path in source.iterdir():
                if path.is_file() and not path.name.startswith("."):
                    shutil.copyfile(path, player / mission / path.name)
        shutil.copyfile(ROOT / "missions/tool-said-so/organizer/check.py", relay / "check.py")
        sys.path.insert(0, str(relay))
        from join_clues import join, verify_alert, checkpoint_flag, record_digest, records

        def add(key, title, area, xy, answer, task, hint, *, after=None, reward=None, optional=False):
            ident = "dw26-event-" + key
            command = f"From the extracted VM folder run python3 submit.py {key} answers/{key}.json after filling in that template."
            expected = reward
            if reward is None:
                proofs[key] = answer
                checks[key] = digest("doom-event-check-v1", key, answer)
                templates[key] = {name: None for name in answer}
                expected = flag(key, answer)
                task += " " + command
            rows.append(dict(id=ident, object=title, map=area,
                             location=dict(zip(("x", "y"), xy)), region=area,
                             text=task, points=100, dependsOn=["dw26-event-" + after] if after else [],
                             flags=[expected], caseSensitive=True, grading="automatic",
                             icon="star", iconSize=1, downloads=[],
                             hints=[dict(id="nudge", label="Hint", text=hint, cost=0)],
                             optional=optional))

        ingest, triage = (next(args.dumps.glob(f"**/pid.*.vma.0x{address}-*.dmp"))
                         for address in ("42420000", "43430000"))
        settings = json.loads((relay / "check-config.json").read_text())
        evidence = join(ingest, triage)
        if record_digest(evidence) != settings["evidence_sha256"]:
            raise ValueError("The memory extracts do not match the baseline.")
        alert = verify_alert(ingest, settings["alert_sha256"])
        listing = [line.split("\t") for line in args.pslist.read_text().splitlines()]
        pids = {row[4]: int(row[1]) for row in listing if len(row) > 4
                and row[4] in ("ssh_ingest", "ssh_triage")}
        def mapping(path, process):
            _, pid, _, bounds, _ = path.name.split(".")
            if int(pid) != pids[process]:
                raise ValueError("Process list and dump disagree.")
            return dict(pid=int(pid), bounds=bounds, sha256=sha256(path.read_bytes()).hexdigest())

        add("alert-inventory", "Inventory the Relay", RELAY, (10,18), pids,
            "Use the memory guide and record the PID of ssh_ingest and ssh_triage as JSON numbers.",
            "Read the PID column of the saved process list.")
        add("alert-mapping", "Isolate Relay Memory", RELAY, (11,17), mapping(ingest, "ssh_ingest"),
            "Extract the ingest mapping. Record its PID, its start-end bounds as written in the dump filename, and the dump SHA-256.",
            "Run sha256sum on the ingest dump.", after="alert-inventory")
        add("alert", "Recover the Alert", RELAY, (12,18), None,
            "Use the alert-only joiner command in the memory guide. Submit the flag it prints.",
            "Use the ingest dump.", after="alert-mapping", reward=checkpoint_flag("alert", alert))
        add("trace-mapping", "Locate the Agent Trace", RELAY, (13,17),
            {**mapping(triage, "ssh_triage"), "case_ids": list(records(triage, b"SSH_TRACE "))},
            "Extract the trace mapping. Record PID, bounds and SHA-256 as before, plus case IDs in file order.",
            "Look for SSH_TRACE markers in the triage dump.", after="alert")
        add("trace-attribution", "Explain the Stand-Down", RELAY, (13,19),
            dict(case_id=alert["case_id"], input_field="client_note", action_tool="close_alert",
                 note_is_approval=False),
            "Find the shared case ID, the alert field that carried the request, and the action tool. Record whether the note is itself approval as a JSON boolean.",
            "Compare the alert to the trace's tool result and call.", after="trace-mapping")
        add("trace", "Match the Trace", RELAY, (14,18), None,
            "Run the two-dump join command. Submit its flag and keep evidence.json.",
            "Pass ingest first and triage second.", after="trace-attribution",
            reward=checkpoint_flag("trace", evidence))
        for i, (key, title, xy, task) in enumerate(zip(STAGES,
                ("Require Independent Approval", "Bind Approval to the Case", "Secure the Relay"),
                ((15,17), (15,19), (16,18)),
                ("Handle missing and matching approvals.", "Also reject wrong case, source, host or status.",
                 "Also check start and end bounds, including absent or invalid timestamps."))):
            add(key, title, RELAY, xy, None,
                f"Edit choose_approval in tool-said-so/agent.py. {task} Run python3 policy.py {key} from the extracted folder and submit its flag.",
                "The approval register determines what your code can authorize.",
                after=("trace", *STAGES)[i], reward=flag(key, evidence))

        def logs(name):
            return [json.loads(line) for line in (files / f"{name}.jsonl").read_text().splitlines()]

        sessions = sorted(logs("auth"), key=lambda r: r["session_id"])
        processes, transfers = logs("process"), logs("network")
        def same_session(event, session):
            return all(event[key] == session[key] for key in ("host", "session_id"))
        add("lotl-sessions", "Follow Both Sessions", OFFICE, (18,18),
            {"sessions": {s["session_id"]: [r["process_guid"] for r in sorted(processes,
                          key=lambda r: (r["timestamp"], r["event_id"])) if same_session(r, s)]
                          for s in sessions}},
            "Using borrowed-tools/auth.jsonl and process.jsonl, map each session ID to its list of process GUIDs in timestamp order.",
            "Join on both host and session ID before ordering by time.")
        add("lotl-transfers", "Attribute the Transfers", OFFICE, (18,22),
            {"transfers": {r["session_id"]: {k: r[k] for k in
                           ("event_id", "process_guid", "destination_ip", "timestamp")} for r in transfers}},
            "Using network.jsonl, map each session ID to an object with event_id, process_guid, destination_ip and timestamp. Copy timestamps as recorded.",
            "Use the network timestamp and link each row back to its process.", after="lotl-sessions")
        worksheet = ROOT / "missions/borrowed-tools/organizer/answers.private.json"
        solved = subprocess.check_output([sys.executable, str(files / "check.py"), "--answers", str(worksheet)], text=True)
        add("lotl", "Borrowed Tools", OFFICE, (18,20), None,
            "Complete the worksheet in borrowed-tools and run its checker. Submit the printed flag.",
            "Compare both sessions with the maintenance record and cite both timelines.",
            after="lotl-transfers", reward=re.search(r"FLAG\{[^}]+\}", solved)[0])

        source = (ROOT / "missions/relay-diagnostic/organizer/relay_diag.c").read_text()
        encoded = bytes(int(x, 16) for x in re.findall(r"0x[0-9a-f]+", source.split("encoded_message[]")[1].split(";")[0]))
        if encoded not in (player / "relay-diagnostic/relay-diag").read_bytes():
            raise ValueError("The diagnostic source bytes do not match the shipped binary.")

        def decode(data, index=0):
            return bytes(v ^ ((0x5a+i) & 255) for i, v in enumerate(data, index))
        add("diagnostic-data", "Locate the Encoded Bytes", ORBIT, (18,18),
            dict(length=len(encoded), encoded_hex=encoded.hex()),
            "Open relay-diagnostic/relay-diag in Ghidra and inspect decode_message. Submit the byte count and lowercase hex with no spaces.",
            "Follow the array reference from the decompiler. Exclude the output terminator.")
        add("diagnostic-rule", "Reconstruct the Decoder", ORBIT, (18,22),
            dict(operation="xor", initial_key=90, step=1, mask=255,
                 practice_decoded_hex=decode(bytes.fromhex("1f293f"), 3).hex()),
            "Record the lowercase operation name, decimal initial_key, step, and mask, plus practice_decoded_hex for 1f293f starting at index 3.",
            "The loop index changes the byte key.", after="diagnostic-data")
        add("diagnostic", "The Relay Diagnostic", ORBIT, (18,20),
            {"message": decode(encoded).decode("ascii")},
            "Decode the complete message. Enter it exactly, including any punctuation, in the message field.",
            "Apply the rule from the previous step to the recovered bytes.", after="diagnostic-rule")

        extra = player / "extras"
        extra.mkdir()
        for name in ("hidden-message", "locked-control"):
            subprocess.run([*args.compiler, "-O0", str(HERE / f"{name}.c"), "-o", str(extra / name)], check=True)
        write(extra / "login.json", {"approved_device": "desk-7", "sign_ins": [
            {"event_id": "L31", "account": "archivist", "device": "desk-7"},
            {"event_id": "L39", "account": "archivist", "device": "desk-2"}]})
        (extra / "memory.txt").write_text("SESSION case=ICE-14 status=idle\n"
                                           "INCIDENT case=ICE-22 station=North Beacon\n"
                                           "SESSION case=ICE-30 status=ready\n")
        write(extra / "approval.json", {"case_target": "relay-north", "approval_target": "relay-west",
              "case_id_matches": True, "source_matches": True, "time_valid": True,
              "decision": "accepted"})
        add("hidden-message", "Hidden Message (Optional)", ORBIT, (20,18), {"message": "EMBER LIGHT"},
            "Inspect extras/hidden-message in Ghidra. Recover the beacon message.",
            "Start at decode_beacon and follow its byte loop.", optional=True)
        add("locked-control", "Locked Control (Optional)", ORBIT, (20,22), {"code": 24},
            "Inspect extras/locked-control in Ghidra. Which integer makes panel_mode return 2?",
            "Check the range and remainder conditions together.", optional=True)
        add("suspicious-login", "Suspicious Login (Optional)", OFFICE, (20,22), {"event_id": "L39"},
            "Find the sign-in from a device outside the approved list in extras/login.json.",
            "Compare each device with approved_device.", optional=True)
        add("memory-clue", "Memory Clue (Optional)", RELAY, (11,20),
            {"case_id": "ICE-22", "station": "North Beacon"},
            "Find the incident case and station in extras/memory.txt, a fictional text extract.",
            "Look for the INCIDENT record.", optional=True)
        add("approval-mistake", "Approval Mistake (Optional)", RELAY, (16,20), {"field": "target"},
            "In extras/approval.json, identify the approval field that should have prevented acceptance.",
            "Compare the relay names.", optional=True)

        for name in ("submit.py", "policy.py"):
            shutil.copyfile(HERE / name, player / name)
        shutil.copyfile(ROOT / "lab/simulator.py", player / "simulator.py")
        shutil.copyfile(HERE / "PLAYER.md", player / "README.md")
        # Retain the baseline evidence commands without the old scoring and decoder walkthrough.
        guide = (relay / "README.md").read_text()
        guide = guide[guide.index("## Part 1:"):guide.index("## Part 3:")]
        guide = guide.replace("find the forged order in `client_note`", "identify the field carrying the forged order")
        guide = guide.replace("and a `close_alert` call for that case", "and the matching action for that case")
        (relay / "README.md").write_text("# Memory evidence commands\n\nRun these from tool-said-so/.\n\n" + guide)
        (player / "relay-diagnostic/README.md").unlink()
        write(player / "checks.json", checks)
        (player / "answers").mkdir()
        for key, template in templates.items():
            write(player / "answers" / (key + ".json"), template)
        rewards = {row["id"].removeprefix("dw26-event-"): row["flags"][0] for row in rows}
        with tempfile.TemporaryDirectory() as private:
            proof_dir = Path(private)
            answer_file = proof_dir / "proof.json"
            for key, proof in proofs.items():
                write(answer_file, proof)
                result = subprocess.check_output([sys.executable, str(player / "submit.py"), key, str(answer_file)], text=True)
                if result.strip() != rewards[key]:
                    raise ValueError(f"Incorrect reward for {key}.")
            write(answer_file, {})
            rejected = subprocess.run([sys.executable, str(player / "submit.py"),
                                       "lotl-sessions", str(answer_file)], capture_output=True)
            if rejected.returncode != 1 or rejected.stdout:
                raise ValueError("The submission tool accepted a blank evidence answer.")
            evidence_file = proof_dir / "evidence.json"
            write(evidence_file, evidence)
            for stage in STAGES:
                reference = ROOT / "missions/tool-said-so/organizer/reference_agent.py"
                command = [sys.executable, str(player / "policy.py"), stage, "--evidence", str(evidence_file)]
                result = subprocess.check_output([*command, "--agent", str(reference)], text=True, timeout=10)
                if result.strip() != rewards[stage]:
                    raise ValueError(f"Incorrect policy reward for {stage}.")
            starter = subprocess.run([*command, "--agent", str(relay / "agent.py")], capture_output=True, timeout=10)
            if starter.returncode != 1 or starter.stdout:
                raise ValueError("The unchanged agent passed the policy check.")
        with ZipFile(args.output / "student-vm.zip", "w", ZIP_DEFLATED) as archive:
            for path in sorted(player.rglob("*")):
                if path.is_file() and "__pycache__" not in path.parts:
                    archive.write(path, path.relative_to(player))
        with ZipFile(args.output / "student-vm.zip") as archive:
            for name in archive.namelist():
                payload = archive.read(name)
                if any(reward.encode() in payload for reward in rewards.values()):
                    raise ValueError(f"An accepted flag appears in player file {name}.")
        catalog = args.output / "catalog.private.json"
        catalog.touch(mode=0o600)
        catalog.chmod(0o600)
        write(catalog, rows)
        print(f"Verified staged answers for {len(proofs)} evidence entries and three policy stages.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build/expanded-event")
    parser.add_argument("--baseline", type=Path, default=ROOT / "release/student-lab.zip")
    parser.add_argument("--dumps", type=Path, default=ROOT / "build/capture/release-readback")
    parser.add_argument("--pslist", type=Path, default=ROOT / "build/capture/final/volatility-pslist.txt")
    parser.add_argument("--compiler", nargs=argparse.REMAINDER, default=["cc"])
    build(parser.parse_args())
