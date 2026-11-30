import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'organizer'))
from make_transfer import verify_student_archive


def student_zip(path, members):
    import hashlib

    with ZipFile(path, 'w') as archive:
        for name, data in members.items():
            archive.writestr(name, data)
        archive.writestr('SHA256SUMS', ''.join(
            f'{hashlib.sha256(data).hexdigest()}  {name}\n'
            for name, data in members.items()
        ))


def test_rejects_a_scoring_flag_in_raw_evidence_across_reads(tmp_path):
    path = tmp_path / 'student-lab.zip'
    flag = 'FLAG{regression_token}'
    student_zip(path, {'tool-said-so/case-memory.raw': b'x' * ((1 << 20) - 4) + flag.encode()})

    with pytest.raises(ValueError, match='plaintext scoring flag'):
        verify_student_archive(path, [flag])


def test_accepts_hashed_files_without_private_answers(tmp_path):
    path = tmp_path / 'student-lab.zip'
    student_zip(path, {'borrowed-tools/README.md': b'Analyze the synthetic records.'})
    verify_student_archive(path, ['FLAG{not_in_the_archive}'])


def test_rejects_private_material_even_without_a_plaintext_flag(tmp_path):
    path = tmp_path / 'student-lab.zip'
    student_zip(path, {'borrowed-tools/organizer/solution.md': b'Private notes'})
    with pytest.raises(ValueError, match='private student archive member'):
        verify_student_archive(path, ['FLAG{not_in_the_archive}'])


def test_rejects_a_bundled_ghidra_archive(tmp_path):
    path = tmp_path / 'student-lab.zip'
    student_zip(path, {'tools/ghidra.zip': b'not a permitted tool artifact'})
    with pytest.raises(ValueError, match='unexpected bundled tool'):
        verify_student_archive(path, ['FLAG{not_in_the_archive}'])
