"""Portable provisioning contracts; these do not simulate a Debian install."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PROV = ROOT / "provisioning"


def run(*args):
    return subprocess.run(["bash", str(PROV / "bootstrap-guest.sh"), *args], capture_output=True, text=True)


class BootstrapContracts(unittest.TestCase):
    def test_entrypoint_and_safe_plan(self):
        self.assertTrue((PROV / "bootstrap-guest.sh").is_file(), "guest entrypoint is missing")
        result = run("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertFalse(plan["mutates"])
        self.assertEqual(plan["bind"], "127.0.0.1")
        self.assertEqual(plan["port"], 3000)
        self.assertIn("Debian 12 amd64", plan["requires"])

    def test_rejects_bad_arguments_before_work(self):
        for args in [("--dry-run", "--port", "0"), ("--dry-run", "--port", "80"),
                     ("--dry-run", "--port", "65536"),
                     ("--dry-run", "--bind", "0.0.0.0"),
                     ("--dry-run", "--bind", "bad;value"),
                     ("--dry-run", "--ctf-ref", "main"),
                     ("--dry-run", "--ctf-ref", "f" * 40),
                     ("--apply", "--dry-run")]:
            with self.subTest(args=args):
                self.assertEqual(run(*args).returncode, 2)

    def test_deliberate_host_access(self):
        result = run("--dry-run", "--bind", "0.0.0.0", "--allow-host-access")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["bind"], "0.0.0.0")

    def test_check_is_read_only_and_rejects_non_guest(self):
        result = run("--check")
        if sys.platform != "linux":
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Debian 12 amd64", result.stdout)
        self.assertNotIn("apt-get install", result.stdout)


def load_setup():
    spec = importlib.util.spec_from_file_location("guest_setup", PROV / "guest_setup.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ArtifactContracts(unittest.TestCase):
    def test_release_resolution_and_hashes(self):
        setup = load_setup()
        self.assertTrue(hasattr(setup, 'select_volatility'), 'latest stable selector missing')
        fixture = {'info': {'version': '2.28.2'}, 'urls': [
            {'filename': 'volatility3-2.28.2-py3-none-any.whl', 'yanked': False,
             'url': 'https://files.pythonhosted.org/packages/x.whl',
             'digests': {'sha256': 'a' * 64}}]}
        release = setup.select_volatility(fixture)
        self.assertEqual(release['version'], '2.28.2')
        fixture['urls'][0]['yanked'] = True
        with self.assertRaises(ValueError):
            setup.select_volatility(fixture)
        fixture['urls'][0]['yanked'] = False
        fixture['info']['version'] = '3.0.0rc1'
        with self.assertRaises(ValueError):
            setup.select_volatility(fixture)

    def test_ghidra_requires_release_specific_java(self):
        setup = load_setup()
        self.assertTrue(hasattr(setup, 'required_java'), 'release-specific JDK parser missing')
        self.assertEqual(setup.required_java('* Java 25 64-bit Runtime and Development Kit (JDK)'), 25)
        with self.assertRaises(ValueError):
            setup.required_java('Install a recent JDK')

    def test_archive_rejects_traversal_and_symlinks(self):
        import zipfile
        setup = load_setup()
        self.assertTrue(hasattr(setup, 'extract_zip'), 'safe artifact extraction missing')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / 'bad.zip'
            with zipfile.ZipFile(archive, 'w') as z:
                z.writestr('../escape', 'bad')
            with self.assertRaises(ValueError):
                setup.extract_zip(archive, root / 'out')
            self.assertFalse((root / 'escape').exists())
            import stat
            with zipfile.ZipFile(archive, 'w') as z:
                link = zipfile.ZipInfo('public-link')
                link.create_system = 3
                link.external_attr = (stat.S_IFLNK | 0o777) << 16
                z.writestr(link, '../escape')
            with self.assertRaises(ValueError):
                setup.extract_zip(archive, root / 'out')
            self.assertFalse((root / 'out/public-link').exists())

    def test_credentials_created_privately_and_not_overwritten(self):
        import stat
        setup = load_setup()
        self.assertTrue(hasattr(setup, 'create_credentials'), 'secure credential generator missing')
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'private'
            setup.create_credentials(dest)
            value = (dest / 'admin.json').read_text()
            data = json.loads(value)
            self.assertGreaterEqual(len(data['password']), 32)
            self.assertEqual(stat.S_IMODE((dest / 'admin.json').stat().st_mode), 0o600)
            setup.create_credentials(dest)
            self.assertEqual(value, (dest / 'admin.json').read_text())


    def test_network_resolution_and_apply_contract_exist(self):
        setup = load_setup()
        self.assertTrue(hasattr(setup, 'resolve_tools'), 'official metadata resolver missing')
        self.assertTrue(hasattr(setup, 'provision'), 'guest provisioning implementation missing')
        result = run('--help')
        self.assertIn('--resolve', result.stdout)
        self.assertIn('--apply', result.stdout)

    def test_service_restricts_credentials_and_loopback(self):
        setup = load_setup()
        self.assertTrue(hasattr(setup, 'service_unit'), 'unprivileged service missing')
        unit = setup.service_unit()
        self.assertIn('User=doom-rpg', unit)
        self.assertIn('NoNewPrivileges=true', unit)
        self.assertIn('ProtectSystem=strict', unit)
        env = setup.app_environment({'username': 'doom-admin', 'password': 'x' * 48}, '127.0.0.1', 3000)
        self.assertIn('HOST=127.0.0.1\n', env)
        self.assertIn('ADMIN_PASSWORD=', env)

    def test_digest_validation(self):
        setup = load_setup()
        self.assertTrue(hasattr(setup, 'verify_digest'), 'download verification missing')
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'artifact'
            path.write_bytes(b'actual fixture')
            setup.verify_digest(path, hashlib.sha256(b'actual fixture').hexdigest())
            with self.assertRaises(ValueError):
                setup.verify_digest(path, '0' * 64)


class ModelContracts(unittest.TestCase):
    def test_model_configuration_is_explicit_and_private(self):
        target_script = PROV / 'configure-model.py'
        self.assertTrue(target_script.exists(), 'model configuration script missing')
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'model.env'
            base = [sys.executable, str(target_script), '--url', 'http://127.0.0.1:8080/v1',
                    '--model', 'ssh-triage-lab', '--output', str(dest)]
            result = subprocess.run(base, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(dest.exists(), 'default configuration must not write')
            result = subprocess.run(base + ['--apply'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(dest.stat().st_mode & 0o777, 0o600)
            self.assertIn('CTF_MODEL_URL=', dest.read_text())
            for url in ['https://user:secret@example.test/v1', 'http://192.0.2.1/v1',
                        'https://example.test/v1?api_key=secret']:
                result = subprocess.run([sys.executable, str(target_script), '--url', url,
                                         '--model', 'lab'], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn('secret', result.stdout + result.stderr)

    def test_local_model_never_starts_implicitly(self):
        script = PROV / 'serve-local-model.py'
        self.assertTrue(script.exists(), 'CPU fallback launcher missing')
        with tempfile.TemporaryDirectory() as tmp:
            import hashlib
            model = Path(tmp) / 'fixture.gguf'
            model.write_bytes(b'GGUFfixture')
            args = [sys.executable, str(script), '--server', '/bin/echo', '--gguf', str(model),
                    '--sha256', hashlib.sha256(model.read_bytes()).hexdigest()]
            result = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('not started', result.stdout)
            self.assertIn('127.0.0.1', result.stdout)
            result = subprocess.run(args[:-1] + ['0' * 64], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)


class RevisedContracts(unittest.TestCase):
    def test_completed_install_is_idempotent_but_rejects_config_drift(self):
        setup = load_setup()
        self.assertTrue(hasattr(setup, 'validate_completed'), 'idempotent completion validation missing')
        state = {'ctf_ref': setup.CTF_REF, 'bind': '127.0.0.1', 'port': 3000}
        args = setup.parser().parse_args(['--apply'])
        setup.validate_completed(state, args)
        state['port'] = 3001
        with self.assertRaises(ValueError):
            setup.validate_completed(state, args)

    def test_completed_apply_does_not_rebuild_or_rotate_credentials(self):
        from unittest.mock import patch
        setup = load_setup()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / 'simulator.py'
            script.write_text('# trusted fixture; not executed')
            state = {'ctf_ref': setup.CTF_REF, 'bind': '127.0.0.1', 'port': 3000}
            (root / 'provisioned.json').write_text(json.dumps(state))
            before = (root / 'provisioned.json').read_bytes()
            args = setup.parser().parse_args(['--apply', '--simulator-script', str(script)])
            with patch.object(setup, 'BASE', root), patch.object(setup.os, 'geteuid', return_value=0), \
                    patch.object(setup, 'verify_service') as verify, patch.object(setup, 'command') as command:
                setup.provision(args)
                verify.assert_called_once_with('127.0.0.1', 3000)
                command.assert_not_called()
            self.assertEqual((root / 'provisioned.json').read_bytes(), before)
            self.assertFalse((root / 'toolchain-lock.json').exists())

    def test_student_staging_is_verified_preserves_work_and_rejects_admin(self):
        import hashlib
        import zipfile
        script = PROV / 'stage-student.py'
        self.assertTrue(script.exists(), 'verified student stager missing')
        spec = importlib.util.spec_from_file_location('stage_student', script)
        stage = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(PROV))
        try:
            spec.loader.exec_module(stage)
        finally:
            sys.path.pop(0)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / 'student.zip'
            with zipfile.ZipFile(archive, 'w') as z:
                z.writestr('STUDENT_GUIDE.md', 'public guide')
                z.writestr('tool-said-so/agent.py', '# unsolved')
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            sources, workspace = root / 'sources', root / 'workspace'
            stage.stage(archive, digest, sources, workspace)
            (workspace / 'tool-said-so/agent.py').write_text('# player edits')
            stage.stage(archive, digest, sources, workspace)
            self.assertEqual((workspace / 'tool-said-so/agent.py').read_text(), '# player edits')
            self.assertEqual((sources / digest / 'tool-said-so/agent.py').read_text(), '# unsolved')
            with self.assertRaises(ValueError):
                stage.stage(archive, '0' * 64, sources, workspace)
            with zipfile.ZipFile(archive, 'w') as z:
                z.writestr('admin/content.zip', 'private')
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            with self.assertRaises(ValueError):
                stage.stage(archive, digest, sources, workspace)

    def test_rehearsal_service_is_explicit_and_uses_parent_simulator(self):
        setup = load_setup()
        self.assertTrue(hasattr(setup, 'simulator_unit'), 'parent simulator service integration missing')
        unit = setup.simulator_unit()
        self.assertIn('SIMULATOR', unit)
        self.assertIn('/opt/doomsday/src/lab/simulator.py --host 127.0.0.1 --port 8080', unit)
        self.assertIn('User=doom-model', unit)
        self.assertEqual(setup.simulator_environment(),
                         '# REHEARSAL SIMULATOR, not a real language model. No silent fallback.\n'
                         'export CTF_MODEL_URL=http://127.0.0.1:8080/v1\n'
                         'export CTF_MODEL=training-simulator\n')


if __name__ == "__main__":
    unittest.main()
