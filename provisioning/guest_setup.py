#!/usr/bin/env python3
"""Explicit standalone Debian guest provisioning; default mode never writes."""
import argparse
import json
import ipaddress
import os
from pathlib import Path
import platform
import re
import shutil
import hashlib
import secrets
import stat
import subprocess
import tarfile
import time
import urllib.request
from urllib.parse import urlparse
import zipfile

BASE = Path('/opt/doomsday')
APP = BASE / 'runtime/CTF-RPG'
PRIVATE = Path('/root/doomsday-private')
CTF_REF = '9dd8e4d8b869d0811071bdbeaab6a11184438614'


def select_volatility(data):
    version = data['info']['version']
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('PyPI latest is not a stable version')
    wheels = [x for x in data['urls'] if not x.get('yanked')
              and x['filename'].endswith('-py3-none-any.whl')]
    if len(wheels) != 1:
        raise ValueError('Expected one non-yanked universal Volatility wheel')
    asset = wheels[0]
    digest = asset['digests']['sha256']
    if not re.fullmatch('[0-9a-f]{64}', digest):
        raise ValueError('Missing PyPI SHA256')
    return {'version': version, 'url': asset['url'], 'sha256': digest,
            'filename': asset['filename']}


def required_java(guide):
    matches = set(re.findall(r'Java (\d+) 64-bit Runtime and Development Kit', guide))
    if len(matches) != 1:
        raise ValueError('Cannot resolve JDK requirement from stable release guide; manual review required')
    return int(matches.pop())


def extract_zip(archive, dest):
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            path = Path(item.filename)
            if path.is_absolute() or '..' in path.parts or stat.S_ISLNK(item.external_attr >> 16):
                raise ValueError('Unsafe ZIP entry')
        z.extractall(dest)
        # Python zipfile does not preserve Unix executable permissions.
        for item in z.infolist():
            mode = (item.external_attr >> 16) & 0o777
            if mode and not item.is_dir():
                (dest / item.filename).chmod(mode)


def extract_tar(archive, dest):
    # Vendor tarballs include ordinary relative links; reject escaping links.
    with tarfile.open(archive) as t:
        for item in t.getmembers():
            path = Path(item.name)
            if path.is_absolute() or '..' in path.parts or not (
                    item.isfile() or item.isdir() or item.issym() or item.islnk()):
                raise ValueError('Unsafe TAR entry')
            if item.issym() or item.islnk():
                target = Path(item.linkname)
                resolved = (dest / path.parent / target).resolve() if item.issym() else (dest / target).resolve()
                if target.is_absolute() or dest.resolve() not in resolved.parents:
                    raise ValueError('Unsafe TAR link')
        # Python 3.11 Debian receives the security backport; validate above too.
        if hasattr(tarfile, 'data_filter'):
            t.extractall(dest, filter='data')
        else:
            t.extractall(dest)


def create_credentials(dest):
    dest.mkdir(parents=True, exist_ok=True, mode=0o700)
    dest.chmod(0o700)
    target = dest / 'admin.json'
    if not target.exists():
        with target.open('x') as f:
            os.chmod(target, 0o600)
            json.dump({'username': 'doom-admin', 'password': secrets.token_urlsafe(36)}, f)
            f.write('\n')
    if stat.S_IMODE(target.stat().st_mode) != 0o600:
        raise ValueError('Existing admin credentials must have mode 0600')
    return json.loads(target.read_text())



def fetch(url, as_json=True):
    if urlparse(url).scheme != 'https':
        raise ValueError('Tool metadata requires HTTPS')
    req = urllib.request.Request(url, headers={'User-Agent': 'Doomsday-CTF-setup/1'})
    with urllib.request.urlopen(req, timeout=90) as response:
        body = response.read().decode()
    return json.loads(body) if as_json else body


def resolve_tools():
    vol = select_volatility(fetch('https://pypi.org/pypi/volatility3/json'))
    release = fetch('https://api.github.com/repos/NationalSecurityAgency/ghidra/releases/latest')
    if release['prerelease'] or release['draft']:
        raise ValueError('Ghidra latest is not stable')
    assets = [a for a in release['assets'] if re.fullmatch(r'ghidra_[\d.]+_PUBLIC_\d+\.zip', a['name'])]
    if len(assets) != 1:
        raise ValueError('Cannot identify official Ghidra binary')
    asset = assets[0]
    digest = asset.get('digest', '')
    if not re.fullmatch('sha256:[0-9a-f]{64}', digest or ''):
        raise ValueError('Official Ghidra release has no SHA256 asset digest')
    tag = release['tag_name']
    guide_url = f'https://raw.githubusercontent.com/NationalSecurityAgency/ghidra/{tag}/GhidraDocs/GettingStarted.md'
    java = required_java(fetch(guide_url, False))
    ghidra = {'version': tag, 'filename': asset['name'], 'url': asset['browser_download_url'],
              'sha256': digest.split(':')[1], 'jdk_major': java, 'guide_url': guide_url}
    jdk_data = fetch(f'https://api.adoptium.net/v3/assets/latest/{java}/hotspot?architecture=x64&image_type=jdk&os=linux&vendor=eclipse')
    if not jdk_data:
        raise ValueError('No compatible Temurin JDK available')
    pkg = jdk_data[0]['binary']['package']
    jdk = {'version': jdk_data[0]['version']['semver'], 'filename': pkg['name'],
           'url': pkg['link'], 'sha256': pkg['checksum']}
    nodes = fetch('https://nodejs.org/dist/index.json')
    node = next(n for n in nodes if n['version'].startswith('v24.') and n['lts'])
    filename = f'node-{node["version"]}-linux-x64.tar.xz'
    sums = fetch(f'https://nodejs.org/dist/{node["version"]}/SHASUMS256.txt', False)
    sha = [line.split()[0] for line in sums.splitlines() if line.split()[-1] == filename]
    if len(sha) != 1:
        raise ValueError('Node checksum absent')
    return {'volatility': vol, 'ghidra': ghidra, 'jdk': jdk,
            'node': {'version': node['version'], 'filename': filename, 'sha256': sha[0],
                     'url': f'https://nodejs.org/dist/{node["version"]}/{filename}'}}


def verify_digest(path, expected):
    if not re.fullmatch('[0-9a-f]{64}', expected):
        raise ValueError('Invalid expected SHA256')
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise ValueError(f'SHA256 mismatch: {path.name}')


def download(asset, cache):
    if urlparse(asset['url']).scheme != 'https' or Path(asset['filename']).name != asset['filename']:
        raise ValueError('Unsafe artifact metadata')
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / asset['filename']
    if not target.exists():
        partial = target.with_suffix(target.suffix + '.partial')
        req = urllib.request.Request(asset['url'], headers={'User-Agent': 'Doomsday-CTF-setup/1'})
        with urllib.request.urlopen(req, timeout=120) as source, partial.open('wb') as out:
            shutil.copyfileobj(source, out)
        verify_digest(partial, asset['sha256'])
        partial.rename(target)
    verify_digest(target, asset['sha256'])
    return target


def command(*argv, cwd=None, service_user=False):
    # Do not log environment values: generated passwords never enter argv.
    args = list(map(str, argv))
    if service_user:
        args = ['runuser', '-u', 'doom-rpg', '--', 'env',
                f'PATH={BASE}/node/bin:/usr/local/bin:/usr/bin:/bin'] + args
    subprocess.run(args, cwd=cwd, check=True)


def app_environment(credentials, bind, port):
    return (f'ADMIN_USERNAME={credentials["username"]}\nADMIN_PASSWORD={credentials["password"]}\n'
            f'HOST={bind}\nPORT={port}\nDATABASE_PATH={APP}/data/quest.sqlite\n'
            'SECURE_COOKIES=false\n')


def service_unit():
    return f'''[Unit]
Description=Doomsday standalone CTF-RPG
After=network.target
[Service]
Type=simple
User=doom-rpg
Group=doom-rpg
WorkingDirectory={APP}
Environment=NODE_ENV=production
Environment=HOME={BASE}/service-home
Environment=PATH={BASE}/node/bin:/usr/local/bin:/usr/bin:/bin
ExecStart={BASE}/node/bin/node server/selfhost.mjs
Restart=on-failure
RestartSec=3
NoNewPrivileges=true
PrivateTmp=true
ProtectHome=true
ProtectSystem=strict
ReadWritePaths={APP}/data {BASE}/service-home
UMask=0077
[Install]
WantedBy=multi-user.target
'''


def install_tree(name, asset, zip_format=False):
    target = BASE / name
    if target.exists():
        return
    staging = BASE / (name + '.unpack')
    if staging.exists():
        raise ValueError(f'Retained incomplete extraction at {staging}; inspect before removal and retry')
    staging.mkdir()
    archive = download(asset, BASE / 'downloads')
    (extract_zip if zip_format else extract_tar)(archive, staging)
    children = list(staging.iterdir())
    if len(children) != 1 or not children[0].is_dir():
        raise ValueError('Expected one vendor archive root directory')
    children[0].rename(target)
    staging.rmdir()


def simulator_environment():
    return ('# REHEARSAL SIMULATOR, not a real language model. No silent fallback.\n'
            'export CTF_MODEL_URL=http://127.0.0.1:8080/v1\n'
            'export CTF_MODEL=training-simulator\n')


def simulator_unit():
    return f'''[Unit]
Description=Doomsday REHEARSAL SIMULATOR (not a real language model)
After=network.target
[Service]
Type=simple
User=doom-model
Group=doom-model
WorkingDirectory={BASE}/src
ExecStart={BASE}/venv/bin/python {BASE}/src/lab/simulator.py --host 127.0.0.1 --port 8080
Restart=on-failure
RestartSec=3
NoNewPrivileges=true
PrivateTmp=true
ProtectHome=true
ProtectSystem=strict
UMask=0077
[Install]
WantedBy=multi-user.target
'''


def install_simulator(script):
    target = BASE / 'src/lab/simulator.py'
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.read_bytes() != script.read_bytes():
        raise ValueError('Existing simulator differs; review explicit upgrade, do not overwrite')
    if not target.exists():
        shutil.copyfile(script, target)
        target.chmod(0o644)
    if subprocess.run(['id', '-u', 'doom-model'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        command('useradd', '--system', '--no-create-home', '--shell', '/usr/sbin/nologin', 'doom-model')
    env_path = BASE / 'lab.env'
    if env_path.exists() and env_path.read_text() != simulator_environment():
        raise ValueError('Existing lab.env differs; refusing to switch a configured model silently')
    if not env_path.exists():
        env_path.write_text(simulator_environment())
        env_path.chmod(0o644)  # Endpoint/model ID only; no keys.
    Path('/etc/systemd/system/doomsday-simulator.service').write_text(simulator_unit())
    command('systemctl', 'daemon-reload')
    command('systemctl', 'enable', '--now', 'doomsday-simulator.service')
    payload = json.dumps({'model': 'training-simulator', 'messages': [{'role': 'user', 'content': 'rehearsal readiness'}]}).encode()
    for attempt in range(20):
        try:
            request = urllib.request.Request('http://127.0.0.1:8080/v1/chat/completions', data=payload,
                                             headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(request, timeout=3) as response:
                result = json.load(response)
            if isinstance(result['choices'][0]['message']['content'], str):
                print('REHEARSAL_SIMULATOR_RESPONDED: deterministic simulator, not a live LLM.')
                return
        except (OSError, ValueError, KeyError, TypeError, IndexError):
            pass
        time.sleep(1)
    raise ValueError('Rehearsal simulator did not return a valid completion; no fallback substituted')


def validate_completed(state, args):
    for key in ('ctf_ref', 'bind', 'port'):
        if state.get(key) != getattr(args, key):
            raise ValueError(f'Completed installation differs in {key}; explicit upgrade required')


def verify_service(bind, port):
    command('systemctl', 'is-active', '--quiet', 'doomsday-rpg.service')
    address = '127.0.0.1' if bind == '0.0.0.0' else bind
    with urllib.request.urlopen(f'http://{address}:{port}/', timeout=5) as response:
        if response.status != 200:
            raise ValueError('Existing service did not return HTTP 200')


def provision(args):
    if os.geteuid() != 0:
        raise ValueError('--apply requires root inside the guest')
    if not args.simulator_script.is_file():
        raise ValueError('Missing parent lab/simulator.py; transfer the complete trusted source release before apply')
    os.umask(0o022)
    BASE.mkdir(parents=True, exist_ok=True)
    complete = BASE / 'provisioned.json'
    if complete.exists():
        validate_completed(json.loads(complete.read_text()), args)
        verify_service(args.bind, args.port)
        print('GUEST_TOOLS_UNCHANGED: existing pinned configuration and HTTP listener verified; no rebuild or credential rotation.')
        return
    lock = BASE / 'toolchain-lock.json'
    tools = json.loads(lock.read_text()) if lock.exists() else resolve_tools()
    if not lock.exists():
        lock.write_text(json.dumps(tools, indent=2) + '\n')
    command('apt-get', 'update')
    command('apt-get', 'install', '-y', 'ca-certificates', 'curl', 'git', 'python3', 'python3-venv',
            'python3-pip', 'build-essential', 'cmake', 'pkg-config', 'binutils', 'gdb', 'cpio',
            'qemu-system-x86', 'xz-utils', 'zstd', 'unzip', 'jq', 'openssh-client',
            'open-vm-tools', 'open-vm-tools-desktop', 'libfontconfig1', 'libxrender1', 'libxtst6', 'libxi6')
    install_tree('node', tools['node'])
    install_tree('jdk', tools['jdk'])
    install_tree('ghidra', tools['ghidra'], zip_format=True)
    command(BASE / 'node/bin/node', '--version')
    command(BASE / 'jdk/bin/java', '-version')
    command('python3', '-m', 'venv', BASE / 'venv')
    wheel = download(tools['volatility'], BASE / 'downloads')
    command(BASE / 'venv/bin/python', '-m', 'pip', 'install', '--report', BASE / 'pip-install.json', wheel, 'pytest')
    freeze = subprocess.check_output([str(BASE / 'venv/bin/python'), '-m', 'pip', 'freeze'], text=True)
    (BASE / 'requirements-resolved.txt').write_text(freeze)
    command(BASE / 'venv/bin/vol', '--help')
    actual = subprocess.check_output([str(BASE / 'venv/bin/python'), '-c',
                                     'import importlib.metadata; print(importlib.metadata.version("volatility3"))'], text=True).strip()
    if actual != tools['volatility']['version']:
        raise ValueError('Installed Volatility does not match verified latest stable lock')
    # Global convenience links do not replace Debian node/java alternatives.
    for name, target in [('vol', BASE / 'venv/bin/vol')]:
        link = Path('/usr/local/bin') / name
        if link.exists() and link.resolve() != target.resolve():
            raise ValueError(f'Refuse to replace unrelated command {link}')
        if not link.exists():
            link.symlink_to(target)
    launcher = Path('/usr/local/bin/doomsday-ghidra')
    launcher.write_text(f'#!/bin/sh\nexport JAVA_HOME={BASE}/jdk\nexec {BASE}/ghidra/ghidraRun "$@"\n')
    launcher.chmod(0o755)
    if subprocess.run(['id', '-u', 'doom-rpg'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        command('useradd', '--system', '--home-dir', BASE / 'service-home', '--create-home',
                '--shell', '/usr/sbin/nologin', 'doom-rpg')
    command('install', '-d', '-o', 'doom-rpg', '-g', 'doom-rpg', BASE / 'service-home', APP.parent)
    if not APP.exists():
        command('git', 'clone', 'https://github.com/raistlinJ/CTF-RPG.git', APP, service_user=True)
    command('git', 'checkout', '--detach', args.ctf_ref, cwd=APP, service_user=True)
    actual_ref = subprocess.check_output(['git', '-c', f'safe.directory={APP}', '-C', str(APP), 'rev-parse', 'HEAD'], text=True).strip()
    if actual_ref != args.ctf_ref:
        raise ValueError('CTF-RPG revision mismatch')
    # Use the locked install and supported self-host build in this dedicated checkout only.
    command('npm', 'ci', cwd=APP, service_user=True)
    command('npm', 'run', 'build:selfhost', cwd=APP, service_user=True)
    command('install', '-d', '-m', '0700', '-o', 'doom-rpg', '-g', 'doom-rpg', APP / 'data')
    credentials = create_credentials(PRIVATE)
    env = app_environment(credentials, args.bind, args.port)
    # Root-private import interface; no secret is emitted in stdout or argv.
    admin_env = PRIVATE / 'admin.env'
    admin_env.write_text(env)
    admin_env.chmod(0o600)
    app_env = APP / '.env'
    if app_env.exists():
        raise ValueError('Existing platform .env: inspect manually; refusing replacement')
    # Create with restrictive permissions from the first byte, not chmod-after-write.
    fd = os.open(str(app_env), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'w') as target:
        target.write(env)
    command('chown', 'root:doom-rpg', app_env)
    app_env.chmod(0o640)
    (PRIVATE / 'README.txt').write_text(
        'Organizer only. admin.json contains generated initial CTF-RPG credentials.\n'
        'admin.env is the private input to organizer/seed_platform.mjs --env.\n'
        'Never copy this directory, platform .env, SQLite or admin packs into player materials.\n'
        'Changing .env after first launch does not reset the database password.\n')
    (PRIVATE / 'README.txt').chmod(0o600)
    Path('/etc/systemd/system/doomsday-rpg.service').write_text(service_unit())
    command('systemctl', 'daemon-reload')
    command('systemctl', 'enable', '--now', 'doomsday-rpg.service')
    address = '127.0.0.1' if args.bind == '0.0.0.0' else args.bind
    for attempt in range(45):
        try:
            with urllib.request.urlopen(f'http://{address}:{args.port}/', timeout=3) as response:
                if response.status == 200:
                    break
        except OSError:
            pass
        time.sleep(2)
    else:
        raise ValueError('Service did not return HTTP 200; inspect journalctl -u doomsday-rpg')
    command('systemctl', 'is-active', '--quiet', 'doomsday-rpg.service')
    install_simulator(args.simulator_script)
    complete.write_text(json.dumps({'ctf_ref': actual_ref, 'bind': args.bind, 'port': args.port,
                                   'status': 'tools-and-platform-installed; adventure import and student rehearsal pending'}, indent=2) + '\n')
    print('GUEST_TOOLS_INSTALLED: HTTP readback passed. Adventure content/model/student validation still required.')
    print('Private administrator instructions: /root/doomsday-private/README.txt (do not publish).')


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--check', action='store_true', help='read-only guest prerequisites (default)')
    modes.add_argument('--dry-run', action='store_true', help='print plan without network or writes')
    modes.add_argument('--resolve', action='store_true', help='query official release metadata only; no writes')
    modes.add_argument('--apply', action='store_true', help='provision this Debian guest; requires root')
    p.add_argument('--bind', default='127.0.0.1')
    p.add_argument('--port', type=int, default=3000)
    p.add_argument('--allow-host-access', action='store_true', help='explicitly permit nonloopback binding')
    p.add_argument('--ctf-ref', default=CTF_REF, help='reviewed full 40-character CTF-RPG commit (pinned default)')
    p.add_argument('--simulator-script', type=Path,
                   default=Path(__file__).resolve().parents[1] / 'lab/simulator.py',
                   help='trusted release lab/simulator.py; default deterministic rehearsal mode')
    return p


def prerequisites():
    release = {}
    if Path('/etc/os-release').is_file():
        for line in Path('/etc/os-release').read_text().splitlines():
            if '=' in line:
                k, v = line.split('=', 1)
                release[k] = v.strip('"')
    guest = (platform.system() == 'Linux' and platform.machine() == 'x86_64'
             and release.get('ID') == 'debian' and release.get('VERSION_ID') == '12')
    desktop = any(Path(p).exists() for p in ('/usr/share/xsessions', '/usr/share/wayland-sessions'))
    return {'Debian 12 amd64': guest, 'desktop session installed': desktop,
            'systemd running': Path('/run/systemd/system').is_dir(),
            'python3 available': shutil.which('python3') is not None}


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    if not 1024 <= args.port <= 65535:
        p.error('--port must be 1024..65535 for the unprivileged scoreboard service')
    try:
        address = ipaddress.IPv4Address(args.bind)
    except ValueError:
        p.error('--bind must be a literal IPv4 address')
    if not address.is_loopback and not args.allow_host_access:
        p.error('nonloopback binding requires --allow-host-access')
    if args.ctf_ref and not re.fullmatch(r'[0-9a-f]{40}', args.ctf_ref):
        p.error('--ctf-ref must be a full lowercase 40-character commit hash')
    if args.ctf_ref and set(args.ctf_ref) == {'f'}:
        p.error('placeholder commit is not accepted')
    if args.apply and not args.ctf_ref:
        p.error('--apply requires a reviewed --ctf-ref commit')
    if args.dry_run:
        print(json.dumps({'mutates': False, 'requires': 'Debian 12 amd64 desktop VM; root for apply',
                          'bind': args.bind, 'port': args.port,
                          'steps': ['apt guest prerequisites', 'verified tool downloads',
                                    'isolated Python venv', 'CTF-RPG pinned checkout and build',
                                    'private random admin credentials', 'loopback systemd service',
                                    'explicit default rehearsal simulator (not an LLM)']}))
        return 0
    if args.resolve:
        print(json.dumps(resolve_tools(), indent=2))
        return 0
    checks = prerequisites()
    for name, ok in checks.items():
        print(('OK ' if ok else 'MISSING ') + name)
    if not all(checks.values()):
        return 1
    if not args.apply:
        return 0
    provision(args)
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f'SETUP_FAILED: {exc}', file=__import__('sys').stderr)
        raise SystemExit(1)
