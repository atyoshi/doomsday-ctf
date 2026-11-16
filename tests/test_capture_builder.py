import sys
from pathlib import Path
import unittest

ORG = Path(__file__).resolve().parents[1] / 'missions/tool-said-so/organizer'
sys.path.insert(0, str(ORG))
import make_capture as capture

class CaptureBuilderTests(unittest.TestCase):
    def test_cli_checks_inputs_before_tools(self):
        import subprocess
        result = subprocess.run([sys.executable, str(ORG / 'make_capture.py'),
                                 '--kernel', '/missing-kernel', '--isf', '/missing-isf',
                                 '--work-dir', '/missing-work'], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Input file is not readable', result.stderr)

    def test_compiler_command_accepts_wrapper_arguments(self):
        self.assertEqual(capture.compiler_command('wrapper --platform linux/amd64 cc'),
                         ['wrapper', '--platform', 'linux/amd64', 'cc'])

    def test_raw_ram_limit_excludes_high_firmware(self):
        import struct
        import tempfile
        ident = b'\x7fELF\x02\x01' + b'\0' * 10
        header = struct.pack('<16sHHIQQQIHHHHHH', ident, 4, 62, 1, 0, 64, 0, 0, 64, 56, 2, 0, 0, 0)
        segments = struct.pack('<IIQQQQQQ', 1, 0, 176, 0, 0, 4, 4, 0)
        segments += struct.pack('<IIQQQQQQ', 1, 0, 180, 0, 0xffff0000, 4, 4, 0)
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            (work / 'elf').write_bytes(header + segments + b'RAM!ROM!')
            capture.elf_to_raw(work / 'elf', work / 'raw', physical_limit=4)
            self.assertEqual((work / 'raw').read_bytes(), b'RAM!')

    def test_pid_from_offset_first_table(self):
        text = 'Volatility 3 Framework 2.28.2\nOFFSET (V) PID TID PPID COMM UID\n0xffff 73 73 1 ssh_ingest 0\n'
        self.assertEqual(capture.process_pid(text, 'ssh_ingest'), '73')
        with self.assertRaises(RuntimeError):
            capture.process_pid(text, 'missing')
        with self.assertRaises(RuntimeError):
            capture.process_pid(text + '0xfffe 74 74 1 ssh_ingest 0\n', 'ssh_ingest')
