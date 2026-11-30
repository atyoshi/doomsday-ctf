import importlib.util
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MISSION = ROOT / 'missions/relay-diagnostic'
PLAYER = MISSION / 'player'
GEN = MISSION / 'organizer/generate.py'
BUILD = MISSION / 'organizer/build.py'
FLAG = b'FLAG{Av3ng3rs_As53mbl3}'


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def in_builder(*command):
    return subprocess.run(
        ['docker', 'run', '--rm', '--pull=never', '--platform=linux/amd64',
         '--network=none', '--read-only', '--cap-drop=ALL',
         '--security-opt=no-new-privileges',
         '--mount', f'type=bind,source={PLAYER},target=/player,readonly',
         '--workdir=/player', load(BUILD).IMAGE, *command],
        capture_output=True, timeout=60,
    )


class BinaryTests(unittest.TestCase):
    def test_staged_elf_prints_status_only(self):
        result = in_builder('./relay-diag')
        self.assertEqual(result.returncode, 0, 'Staged ELF failed to execute')
        self.assertEqual(result.stderr, b'', 'Staged ELF wrote to stderr')
        self.assertTrue(FLAG not in result.stdout, 'Plain execution exposes the flag')
        self.assertEqual(result.stdout, b'Relay diagnostic ready. Inspect the binary to recover the message.\n')

    def objdump(self, *options):
        result = in_builder('objdump', *options, 'relay-diag')
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        return result.stdout.decode()

    def test_staged_elf_is_solvable_statically(self):
        data = (PLAYER / 'relay-diag').read_bytes()
        self.assertEqual(data[:6], b'\x7fELF\x02\x01')
        self.assertEqual(int.from_bytes(data[18:20], 'little'), 62)
        self.assertTrue(FLAG not in data, 'The ELF contains the plaintext flag')
        self.assertNotIn(b'.debug_info', data)

        decoder = self.objdump('-d', '--disassemble=decode_message')
        self.assertIn('<decode_message>:', decoder)
        self.assertIn('<encoded_message>', decoder)
        # Read the seed and loop length from instructions, not the generator.
        seed = re.search(r'\badd\s+\$0x([0-9a-f]+),(%e\w+)\n[^\n]*\bxor\s+\2,', decoder)
        bound = re.search(r'\bcmpq\s+\$0x([0-9a-f]+),[^\n]+\n[^\n]*\bjbe\b', decoder)
        if seed is None or bound is None:
            self.fail('Could not identify the decoder XOR key or loop bound')
        key = int(seed[1], 16)
        length = int(bound[1], 16) + 1

        symbol = re.search(r'^([0-9a-f]+)\s+l\s+O\s+\.rodata\s+([0-9a-f]+)\s+encoded_message$',
                           self.objdump('-t'), re.MULTILINE)
        section = re.search(r'^\s*\d+\s+\.rodata\s+[0-9a-f]+\s+([0-9a-f]+)\s+[0-9a-f]+\s+([0-9a-f]+)',
                            self.objdump('-h'), re.MULTILINE)
        if symbol is None or section is None:
            self.fail('Missing encoded array symbol or .rodata section')
        address, size = (int(value, 16) for value in symbol.groups())
        vma, file_offset = (int(value, 16) for value in section.groups())
        self.assertEqual(length, size, 'Decode loop and array size disagree')
        offset = file_offset + address - vma
        encoded = data[offset:offset + length]
        self.assertEqual(data.count(encoded), 1, 'One recoverable encoded message must be present')
        recovered = bytes(value ^ ((key + i) & 0xFF) for i, value in enumerate(encoded))
        self.assertTrue(recovered == FLAG, 'Static recovery did not match the existing flag')

    def test_main_does_not_call_decoder(self):
        main = self.objdump('-d', '--disassemble=main')
        self.assertIn('<main>:', main)
        self.assertNotRegex(main, r'<decode_message(?:\+[^>]+)?>')

    def test_staged_elf_matches_pinned_rebuild(self):
        build_root = ROOT / 'build/additional'
        build_root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=build_root) as directory:
            result = subprocess.run([sys.executable, str(BUILD), '--output', directory],
                                    text=True, capture_output=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            rebuilt = (Path(directory) / 'relay-diag').read_bytes()
        self.assertTrue((PLAYER / 'relay-diag').read_bytes() == rebuilt,
                        'Staged player executable differs from the pinned rebuild')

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
            self.assertEqual(content, GEN.with_name('relay_diag.c').read_bytes(),
                             'Checked-in C does not match the generator')
            self.assertTrue(FLAG not in content, 'Generated C contains the plaintext flag')
            self.assertIn(b'decode_message', content)
            self.assertIn(b'0x5A', content)
            for value in encoded:
                self.assertIn(('0x%02x' % value).encode(), content)


if __name__ == '__main__':
    unittest.main()
