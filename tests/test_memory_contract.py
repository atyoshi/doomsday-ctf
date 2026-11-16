"""Memory mission regression tests; no RAM fixtures pretend to be captures."""
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
ORG = ROOT / 'missions/tool-said-so/organizer'
PLAYER = ORG.parent / 'player'
sys.path.insert(0, str(ORG))
sys.path.insert(0, str(PLAYER))

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

import cases
import check

class MemoryContract(unittest.TestCase):
    def test_exact_flags(self):
        evidence = cases.make_evidence()
        self.assertEqual(evidence['alert']['receipt'], 'FLAG{d0omsD@y}')
        self.assertEqual(evidence['trace']['receipt'], 'FLAG{wAk@ndA_f0r3v3r}')
        self.assertEqual(check.completion_flag(evidence), 'FLAG{iR0nM@n}')
        expected = json.dumps(evidence, sort_keys=True, separators=(',', ':'))
        from hashlib import sha256
        self.assertEqual(check.evidence_digest(evidence), sha256(expected.encode()).hexdigest())

if __name__ == '__main__':
    unittest.main()
