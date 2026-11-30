import importlib.util
import json
import pathlib
import subprocess
import sys
import copy
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
GEN = ROOT / 'missions/borrowed-tools/organizer/generate.py'
GRADER = GEN.with_name('grade.py')


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LotlTests(unittest.TestCase):
    def test_generated_student_directory_is_complete_and_answers_private(self):
        with tempfile.TemporaryDirectory() as directory:
            out = pathlib.Path(directory)
            answer = load(GEN).generate(out)
            for name in ('README.md', 'answers.template.json', 'check.py', 'auth.jsonl',
                         'process.jsonl', 'network.jsonl', 'maintenance.json'):
                self.assertTrue((out / name).is_file(), name + ' absent from generated player directory')
            code = (out / 'check.py').read_text()
            self.assertNotIn('FLAG{', code)
            self.assertNotIn('EXPECTED', code)
            self.assertFalse((out / 'grade.py').exists())
            self.assertFalse((out / 'answers.private.json').exists())
            self.assertNotIn(answer['suspicious_session'], code)
            self.assertNotIn(answer['benign_approval_id'], code)
            path = out / 'answers.json'
            path.write_text(json.dumps(answer))
            result = subprocess.run([sys.executable, str(out / 'check.py'), '--answers', str(path)],
                                    cwd=out, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('FLAG{l@tv3r1a}', result.stdout)
            wrong = dict(answer, destination_ip='192.0.2.123')
            path.write_text(json.dumps(wrong))
            result = subprocess.run([sys.executable, str(out / 'check.py'), '--answers', str(path)],
                                    cwd=out, text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('FLAG{', result.stdout + result.stderr)
            path.write_text(json.dumps(dict(answer, evidence_event_ids=['same'] * 12)))
            result = subprocess.run([sys.executable, str(out / 'check.py'), '--answers', str(path)],
                                    cwd=out, text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('evidence_event_ids', result.stderr)

    def test_complete_worksheet_checker(self):
        checker = GEN.parent.parent / 'player/check.py'
        self.assertTrue(checker.exists(), 'Player checker missing')
        with tempfile.TemporaryDirectory() as directory:
            out = pathlib.Path(directory)
            answer = load(GEN).generate(out)
            def run(value):
                path = out / 'answers.json'
                path.write_text(json.dumps(value))
                return subprocess.run([sys.executable, str(checker), '--answers', str(path)],
                                      cwd=out, text=True, capture_output=True)
            result = run(answer)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('PASS', result.stdout)
            self.assertIn('FLAG{l@tv3r1a}', result.stdout)
            equivalent = dict(answer, transfer_time='2026-11-16T12:03:02+01:00')
            self.assertEqual(run(equivalent).returncode, 0)
            for field in answer:
                bad = copy.deepcopy(answer)
                bad[field] = [] if isinstance(answer[field], list) else 'incorrect'
                result = run(bad)
                self.assertNotEqual(result.returncode, 0, field)
                self.assertNotIn('FLAG{', result.stdout + result.stderr)
                self.assertNotIn(str(answer[field]), result.stderr)
            for citations in (answer['evidence_event_ids'] + [answer['evidence_event_ids'][0]],
                              answer['evidence_event_ids'] + ['unrelated'],
                              answer['evidence_event_ids'][:-1]):
                self.assertNotEqual(run(dict(answer, evidence_event_ids=citations)).returncode, 0)
            self.assertEqual(run(dict(answer, evidence_event_ids=list(reversed(answer['evidence_event_ids'])))).returncode, 0)
            for bad in ({}, [], None, dict(answer, transfer_time='2026-11-16T11:03:02'),
                        dict(answer, unexpected='field'), dict(answer, evidence_event_ids=[{}])):
                result = run(bad)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn('FLAG{', result.stdout + result.stderr)
            (out / 'broken.json').write_text('{')
            result = subprocess.run([sys.executable, str(checker), '--answers', str(out / 'broken.json')],
                                    text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn('Traceback', result.stderr)

    def test_student_handout_template_and_private_solution(self):
        player = ROOT / 'missions/borrowed-tools/player'
        for name in ('README.md', 'answers.template.json'):
            self.assertTrue((player / name).is_file(), name + ' missing')
        expected = load(GEN).fixture()[1]
        template = json.loads((player / 'answers.template.json').read_text())
        self.assertEqual(set(template), set(expected))
        self.assertTrue(all(v == '' or v == [] for v in template.values()))
        guide = (player / 'README.md').read_text()
        for token in ('check.py --answers answers.json', 'GUID', 'PID', 'maintenance.json', 'UTC', 'inert'):
            self.assertIn(token, guide)
        self.assertNotIn('FLAG{', guide)
        self.assertTrue((player.parent / 'organizer/solution.md').exists())
        for name in ('auth', 'process', 'network'):
            data = [json.loads(s) for s in (player / (name + '.jsonl')).read_text().splitlines()]
            self.assertEqual(data, load(GEN).fixture()[0][name])

    def test_fixture_graph(self):
        self.assertTrue(GEN.exists(), 'LOTL generator not implemented')
        with tempfile.TemporaryDirectory() as directory:
            out = pathlib.Path(directory)
            expected = load(GEN).generate(out)
            rows = {name: [json.loads(s) for s in (out / (name + '.jsonl')).read_text().splitlines()]
                    for name in ('auth', 'process', 'network')}
            events = [row for values in rows.values() for row in values]
            self.assertEqual(len(events), len({r['event_id'] for r in events}))
            sessions = {r['session_id'] for r in rows['auth']}
            processes = {r['process_guid']: r for r in rows['process']}
            for p in processes.values():
                self.assertIn(p['session_id'], sessions)
                if p['parent_guid'] is not None:
                    parent = processes[p['parent_guid']]
                    self.assertEqual((p['session_id'], p['host']), (parent['session_id'], parent['host']))
            for prefix in ('s', 'm'):
                self.assertEqual(processes[prefix + '-guid-3']['parent_guid'], prefix + '-guid-1')
            for n in rows['network']:
                p = processes[n['process_guid']]
                self.assertEqual(n['session_id'], p['session_id'])
                self.assertEqual(n['host'], p['host'])
            self.assertNotEqual(expected['suspicious_session'], expected['benign_session'])
            self.assertLess(len({p['pid'] for p in processes.values()}), len(processes))
            self.assertEqual(len(json.loads((out / 'maintenance.json').read_text())), 1)
            for p in processes.values():
                self.assertIsInstance(p['argv'], list)
            self.assertEqual(set(expected), {'suspicious_session', 'ordered_process_guids', 'destination_ip', 'transfer_time', 'evidence_event_ids', 'benign_session', 'benign_approval_id'})


if __name__ == '__main__':
    unittest.main()
