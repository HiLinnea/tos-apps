"""Shell behavior tests with a mocked API, NOT Homebox/container/TOS tests.

Set TOS_TEST_SH if no POSIX sh is on PATH. Subprocess stdio uses files, not pipes.
"""
import base64
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import unittest
import uuid

ROOT = Path(__file__).resolve().parent
SH = os.environ.get('TOS_TEST_SH') or shutil.which('sh')
SCRIPT = (ROOT / 'scripts/homebox-entrypoint.sh').read_text(encoding='utf-8')


def shell_works():
    if not SH:
        return False
    try:
        probe = subprocess.run([SH, '-c', 'exit 0'], stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return False
    return probe.returncode == 0


SHELL_AVAILABLE = shell_works()
SKIP_REASON = ('No POSIX shell can start here (Windows sandbox blocks the MSYS2 signal pipe); '
               'run this suite on Linux, in the container, or on the NAS')


class StaticScriptTests(unittest.TestCase):
    """Reviewable invariants that need no shell, proving only the source text."""

    def test_fails_closed_before_generating(self):
        self.assertIn('set -eu', SCRIPT)
        self.assertNotIn('set -x', SCRIPT)
        self.assertLess(SCRIPT.index('is shorter than 32 bytes'),
                        SCRIPT.index('dd if=/dev/urandom'))
        self.assertIn('invalid length; restore its backup instead of deleting it', SCRIPT)

    def test_secret_is_never_printed_or_passed_as_argument(self):
        for line in SCRIPT.splitlines():
            stripped = line.strip()
            if stripped.startswith('#'):
                continue
            self.assertNotIn('echo "$HBOX_AUTH_API_KEY_PEPPER"', stripped)
            self.assertNotIn('printf "$HBOX_AUTH_API_KEY_PEPPER"', stripped)
            self.assertNotIn('set -x', stripped)

    def test_hands_over_to_the_image_entrypoint(self):
        self.assertTrue(SCRIPT.rstrip().endswith('exec /app/api "$@"'))

    def test_only_touches_the_data_directory(self):
        absolute = [token for token in SCRIPT.split() if token.startswith('/')
                    and not token.startswith('/dev/urandom') and not token.startswith('/app/api')]
        allowed = {'/data', '$data_dir', '/data/.tos-api-key-pepper'}
        for token in absolute:
            cleaned = token.strip('"\';')
            if cleaned.startswith('$') or cleaned in allowed or cleaned.startswith('/data/'):
                continue
            self.fail(f'unexpected absolute path in entrypoint: {token}')


@unittest.skipUnless(SHELL_AVAILABLE, SKIP_REASON)
class InitializationTests(unittest.TestCase):
    def setUp(self):
        parent = ROOT / '.cache/shell-tests'
        parent.mkdir(parents=True, exist_ok=True)
        self.root = parent / ('run-' + uuid.uuid4().hex)
        self.root.mkdir()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.data = self.root / 'data'
        self.data.mkdir()
        self.pepper = self.data / '.tos-api-key-pepper'
        self.result = self.data / 'test-application-pepper'
        self.script = self.root / 'test-entrypoint.sh'
        mocked = SCRIPT.replace('data_dir=/data', 'data_dir=' + shlex.quote(self.data.as_posix()), 1)
        mocked = mocked.replace('exec /app/api "$@"', 'printf "%s" "$HBOX_AUTH_API_KEY_PEPPER" > "$data_dir/test-application-pepper"')
        self.script.write_text(mocked, encoding='utf-8', newline='\n')

    def run_script(self, extra_env=None):
        env = dict(os.environ)
        env.pop('HBOX_AUTH_API_KEY_PEPPER', None)
        env.update(extra_env or {})
        out = self.root / 'stdout.log'
        err = self.root / 'stderr.log'
        with out.open('wb') as stdout, err.open('wb') as stderr:
            result = subprocess.run([SH, self.script.as_posix()], env=env, stdout=stdout, stderr=stderr, timeout=20)
        self.assertTrue(out.read_bytes() == b'', 'Initialization must not print secrets')
        return result.returncode, err.read_text(encoding='utf-8', errors='replace')

    def test_generates_48_random_bytes_once_and_reuses(self):
        code, error = self.run_script()
        self.assertEqual(code, 0, error)
        pepper = self.pepper.read_bytes()
        self.assertEqual(len(base64.b64decode(pepper, validate=True)), 48)
        self.assertTrue(self.result.read_bytes() == pepper)
        code, error = self.run_script()
        self.assertEqual(code, 0, error)
        self.assertTrue(self.pepper.read_bytes() == pepper)
        self.assertTrue(self.result.read_bytes() == pepper)
        self.assertFalse(list(self.data.glob('.tos-pepper.*')))
        if os.name != 'nt':
            self.assertEqual(self.pepper.stat().st_mode & 0o777, 0o600)

    def test_empty_persisted_file_fails_without_overwrite(self):
        self.pepper.write_bytes(b'')
        code, _ = self.run_script()
        self.assertNotEqual(code, 0)
        self.assertTrue(self.pepper.read_bytes() == b'')
        self.assertFalse(self.result.exists())

    def test_invalid_characters_fail_without_overwrite(self):
        original = b'!' * 64
        self.pepper.write_bytes(original)
        code, _ = self.run_script()
        self.assertNotEqual(code, 0)
        self.assertTrue(self.pepper.read_bytes() == original)
        self.assertFalse(self.result.exists())

    def test_directory_at_secret_path_is_rejected(self):
        self.pepper.mkdir()
        code, _ = self.run_script()
        self.assertNotEqual(code, 0)
        self.assertTrue(self.pepper.is_dir())
        self.assertFalse(self.result.exists())

    def test_external_short_pepper_is_rejected(self):
        code, _ = self.run_script({'HBOX_AUTH_API_KEY_PEPPER': 'x' * 31})
        self.assertNotEqual(code, 0)
        self.assertFalse(self.pepper.exists())
        self.assertFalse(self.result.exists())

    def test_external_pepper_is_not_written_to_data(self):
        external = 'test-only-explicit-secret-not-for-production'
        code, error = self.run_script({'HBOX_AUTH_API_KEY_PEPPER': external})
        self.assertEqual(code, 0, error)
        self.assertFalse(self.pepper.exists())
        self.assertTrue(self.result.read_text(encoding='utf-8') == external)

    def test_distinct_installations_use_distinct_random_values(self):
        code, error = self.run_script()
        self.assertEqual(code, 0, error)
        first = self.pepper.read_bytes()
        other = self.root / 'other'
        other.mkdir()
        script = self.script.read_text(encoding='utf-8').replace(self.data.as_posix(), other.as_posix())
        other_script = self.root / 'other-entrypoint.sh'
        other_script.write_text(script, encoding='utf-8', newline='\n')
        env = dict(os.environ)
        env.pop('HBOX_AUTH_API_KEY_PEPPER', None)
        with (self.root / 'other-output.log').open('wb') as log:
            process = subprocess.run([SH, other_script.as_posix()], env=env, stdout=log, stderr=log, timeout=20)
        self.assertEqual(process.returncode, 0)
        self.assertTrue((other / '.tos-api-key-pepper').read_bytes() != first)

if __name__ == '__main__':
    unittest.main()
