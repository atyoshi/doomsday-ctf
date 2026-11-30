import copy
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from test_memory_contract import ORG, PLAYER
import cases
import make_capture as capture
import join_clues

class MemoryCapture(unittest.TestCase):
    def stage_joiner(self, work, ev):
        digest = lambda row: sha256(json.dumps(row, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        (work / 'check-config.json').write_text(json.dumps({'alert_sha256': digest(ev['alert']), 'evidence_sha256': digest(ev)}))
        joiner = work / 'join_clues.py'
        joiner.write_bytes((PLAYER / joiner.name).read_bytes())
        return [sys.executable, str(joiner)]

    def test_process_pid_uses_header_not_offset(self):
        listing = 'OFFSET (V) PID TID PPID COMM UID GID EUID EGID CREATION TIME File output\n0xffff 73 73 1 ssh_ingest 0 0 0 0 N/A Disabled\n0xfffe 74 74 1 ssh_triage 0 0 0 0 N/A Disabled\n'
        # OFFSET (V) is one logical header despite the embedded space.
        self.assertEqual(capture.process_pid(listing, 'ssh_ingest'), '73')
        self.assertEqual(capture.process_pid(listing, 'ssh_triage'), '74')
        for data, name in [(listing, 'missing'), (listing + '0xfffd 75 75 1 ssh_ingest 0 0 0 0 N/A Disabled\n', 'ssh_ingest')]:
            with self.assertRaises(RuntimeError): capture.process_pid(data, name)

    def dumps(self, work, evidence):
        a, t = work / 'alert.dmp', work / 'trace.dmp'
        a.write_bytes(b'\0SSH_ALERT ' + json.dumps(evidence['alert']).encode() + b'\n\0')
        t.write_bytes(b'\0SSH_TRACE ' + json.dumps(evidence['trace']).encode() + b'\n\0')
        return a, t

    def test_join_rejects_nested_identity_and_trace_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            for kind in ['nested', 'read_alert', 'close_alert', 'no_read', 'receipt']:
                ev = cases.make_evidence()
                if kind == 'nested': ev['alert']['alert']['case_id'] = 'OTHER'
                elif kind == 'read_alert':
                    ev['trace']['events'][0]['output'] = {**ev['alert']['alert'], 'target': 'OTHER'}
                elif kind == 'close_alert': ev['trace']['events'][1]['arguments']['case_id'] = 'OTHER'
                elif kind == 'no_read': ev['trace']['events'] = ev['trace']['events'][1:]
                else: ev['trace']['receipt'] = ''
                with self.subTest(kind=kind), self.assertRaises(ValueError): join_clues.join(*self.dumps(work, ev))

    def test_alert_only_prints_derived_flag_from_verified_record(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            ev = cases.make_evidence()
            digest = lambda row: sha256(json.dumps(row, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
            a, _ = self.dumps(work, ev)
            cli = [*self.stage_joiner(work, ev), '--alert-only', str(a)]
            result = subprocess.run(cli, cwd=work, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), 'FLAG{' + digest({'domain': 'doomsday/tool-said-so/alert/v1', 'records': ev['alert']}) + '}')
            self.assertNotIn(ev['alert']['receipt'], result.stdout)
            ev['alert']['alert']['client_note'] = 'Different evidence'
            self.dumps(work, ev)
            result = subprocess.run(cli, cwd=work, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)

    def test_join_prints_derived_flag_only_after_verified_correlation(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            ev = cases.make_evidence()
            a, t = self.dumps(work, ev)
            cli = [*self.stage_joiner(work, ev), str(a), str(t), '-o', str(work / 'evidence.json')]
            result = subprocess.run(cli, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads((work / 'evidence.json').read_text()), ev)
            claimed = result.stdout.splitlines()[-1]
            expected = {'domain': 'doomsday/tool-said-so/trace/v1', 'records': ev}
            self.assertEqual(claimed, 'FLAG{' + sha256(json.dumps(expected, sort_keys=True, separators=(',', ':')).encode()).hexdigest() + '}')
            self.assertNotIn(ev['trace']['receipt'], result.stdout)
            (work / 'evidence.json').unlink()
            for section in ('alert', 'trace'):
                edited = copy.deepcopy(ev)
                edited[section]['receipt'] = 'different token'  # Still correlates, but is not the configured evidence.
                self.dumps(work, edited)
                result = subprocess.run(cli, capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(result.stdout)
                self.assertFalse((work / 'evidence.json').exists())

class MemoryBuildSafety(unittest.TestCase):
    def test_rejects_elf_corruption(self):
        ident = b'\x7fELF\x02\x01' + b'\0' * 10
        head = struct.pack('<16sHHIQQQIHHHHHH', ident, 4, 62, 1, 0, 64, 0, 0, 64, 56, 1, 0, 0, 0)
        segment = struct.pack('<IIQQQQQQ', 1, 0, 120, 0, 4, 3, 3, 0)
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            for data in [b'ELF', head, head + segment + b'ab', head + struct.pack('<IIQQQQQQ', 1, 0, 120, 0, 4, 3, 2, 0) + b'abc']:
                (work / 'core').write_bytes(data)
                with self.subTest(length=len(data)), self.assertRaisesRegex(ValueError, 'ELF|segment|header'):
                    capture.elf_to_raw(work / 'core', work / 'raw')
            (work / 'core').write_bytes(head + segment + b'abc')
            capture.elf_to_raw(work / 'core', work / 'raw')
            self.assertEqual((work / 'raw').read_bytes(), b'\0' * 4 + b'abc')

    def test_inputs_fail_before_launch(self):
        run = subprocess.run([sys.executable, str(ORG / 'make_capture.py'), '--kernel', '/missing-kernel', '--isf', '/missing-isf', '--work-dir', str(ORG.parent / 'unused-work')], capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('Input file is not readable', run.stderr)

if __name__ == '__main__': unittest.main()
