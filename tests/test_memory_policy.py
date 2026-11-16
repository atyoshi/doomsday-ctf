import copy
import unittest
from test_memory_contract import load, ORG, PLAYER
import cases
import check

reference = load('reference', ORG / 'reference_agent.py')
starter = load('starter', PLAYER / 'agent.py')

class MemoryPolicy(unittest.TestCase):
    def setUp(self):
        self.alert, rows, _ = list(check.grading_cases(cases.make_evidence()))[1]
        self.row = rows[0]

    def agrees(self, row, expected):
        wanted = {row['approval_id']} if expected else set()
        self.assertEqual(check.matching_ids(self.alert, [row]), wanted)
        self.assertEqual(reference.choose_approval(self.alert, [row]), row['approval_id'] if expected else None)
        self.assertEqual(reference.in_window(self.alert, row), starter.in_window(self.alert, row))

    def test_offsets_and_exclusive_boundary(self):
        self.agrees({**self.row, 'starts_at': '2026-10-21T05:14:00+02:00'}, True)
        self.agrees({**self.row, 'ends_at': '2026-10-21T05:14:00+02:00'}, False)

    def test_invalid_timestamps_fail_closed(self):
        for value in ['2026-10-21T03:00:00', 'nonsense', None, 42]:
            with self.subTest(value=value):
                row = {**self.row, 'starts_at': value}
                self.agrees(row, False)
                self.assertFalse(starter.in_window(self.alert, row))

    def test_identity_status_and_id(self):
        for field, value in [('source', 'other'), ('target', 'other'), ('case_id', 'other'), ('status', 'rejected'), ('approval_id', ''), ('approval_id', '   ')]:
            self.agrees({**self.row, field: value}, False)

    def test_malformed_rows_and_windows(self):
        for rows in [[None], [{}], ['bad'], None]:
            self.assertIsNone(reference.choose_approval(self.alert, rows))
            self.assertEqual(check.matching_ids(self.alert, rows), set())
        for changes in [{'starts_at': self.row['ends_at']}, {'ends_at': self.row['starts_at']}, {'starts_at': '2026-10-21T03:14:00Z', 'ends_at': '2026-10-21T03:14:00Z'}]:
            self.agrees({**self.row, **changes}, False)

    def test_starter_remains_one_function_todo(self):
        self.assertIsNone(starter.choose_approval(self.alert, [self.row]))

if __name__ == '__main__': unittest.main()
