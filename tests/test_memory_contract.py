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
    def test_config_matches_evidence_records_not_flag_hashes(self):
        evidence = cases.make_evidence()
        settings = json.loads((PLAYER/'check-config.json').read_text())
        self.assertEqual(settings, {'alert_sha256': check.evidence_digest(evidence['alert']),
                                    'evidence_sha256': check.evidence_digest(evidence)})

if __name__ == '__main__':
    unittest.main()
