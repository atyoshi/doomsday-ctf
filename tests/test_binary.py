import importlib.util
from pathlib import Path
import tempfile
import subprocess
import sys
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / 'missions/relay-diagnostic/organizer/generate.py'
FLAG = b'FLAG{Av3ng3rs_As53mbl3}'


def load(path):
    spec = importlib.util.spec_from_file_location('diagnostic_generator', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BinaryTests(unittest.TestCase):
    def test_actual_linux_elf_build_execute(self):
        builder = ROOT / 'tools/build_additional.py'
        self.assertTrue(builder.exists(), 'Verified Linux ELF builder missing')
        output = ROOT / 'build/additional/test-binary'
        result = subprocess.run([sys.executable, str(builder), '--output', str(output)],
                                text=True, capture_output=True, timeout=600)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = (output / 'relay-diag').read_bytes()
        self.assertEqual(data[:6], b'\x7fELF\x02\x01')
        self.assertEqual(int.from_bytes(data[18:20], 'little'), 62)
        self.assertNotIn(FLAG, data)
        encoded = load(GEN).transform(FLAG)
        self.assertEqual(data.count(encoded), 1, 'One recoverable encoded message must be present')
        self.assertEqual(load(GEN).transform(encoded), FLAG)
        self.assertEqual((ROOT / 'missions/relay-diagnostic/player/relay-diag').read_bytes(), data,
                         'Staged player executable differs from freshly verified build')
        self.assertIn(b'decode_message', data)
        self.assertNotIn(b'.debug_info', data)
        report = json.loads((output / 'verification.private.json').read_text())
        self.assertEqual(report['stdout'].encode(), FLAG + b'\n')
        self.assertEqual(report['returncode'], 0)
        self.assertTrue(report['symbol_present'])
        self.assertTrue(report['plaintext_absent'])
        self.assertIn('-O0', report['compile_command'])
        self.assertIn('-fno-inline', report['compile_command'])

    def test_player_handout_and_plaintext_absence(self):
        player = ROOT / 'missions/relay-diagnostic/player'
        guide = player / 'README.md'
        self.assertTrue(guide.exists(), 'Ghidra handout missing')
        text = guide.read_text()
        for token in ('New Project', 'Import', 'Analyze', 'decode_message', 'Decompiler', '0x5A', './relay-diag'):
            self.assertIn(token, text)
        self.assertTrue((player.parent / 'organizer/solution.md').exists())
        self.assertTrue((player / 'relay-diag').exists(), 'Verified player ELF not staged')
        for path in player.rglob('*'):
            if path.is_file():
                self.assertNotIn(FLAG, path.read_bytes(), str(path))

    def test_transform_and_private_c_generation(self):
        self.assertTrue(GEN.exists(), 'Private binary generator not implemented')
        generator = load(GEN)
        data = bytes(range(256)) * 2
        self.assertEqual(generator.transform(generator.transform(data)), data)
        encoded = generator.transform(FLAG)
        self.assertEqual(generator.transform(encoded), FLAG)
        self.assertEqual(encoded[0], FLAG[0] ^ 0x5A)
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'relay_diag.c'
            generator.generate(source)
            content = source.read_bytes()
            self.assertNotIn(FLAG, content)
            self.assertIn(b'decode_message', content)
            self.assertIn(b'0x5A', content)
            for value in encoded:
                self.assertIn(('0x%02x' % value).encode(), content)


if __name__ == '__main__':
    unittest.main()
