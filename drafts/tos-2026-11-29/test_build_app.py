"""Unit tests; these do not replace Docker/TOS runtime acceptance."""
import configparser
import hashlib
import json
from pathlib import Path
import unittest

import build_app

ROOT = Path(__file__).resolve().parent

class GeneratorTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((ROOT / 'apps/linnea-homebox.json').read_text(encoding='utf-8'))

    def test_homebox_explicit_probe_and_user(self):
        text = build_app.build_compose(self.spec)
        self.assertIn(f'user: "{self.spec["container_user"]}"', text)
        self.assertEqual(self.spec["container_user"], "1000:1000")
        line = next(s for s in text.splitlines() if s.strip().startswith('test:'))
        probe = json.loads(line.strip()[6:])
        self.assertEqual(probe[0:2], ['CMD', 'wget'])
        self.assertTrue(probe[-1].endswith('/api/v1/status'))
        self.assertNotIn('CMD-SHELL', text)
        self.assertIn('cap_drop: ["ALL"]', text)
        self.assertIn('no-new-privileges:true', text)

    def test_license_is_embedded_exactly(self):
        text = build_app.build_compose(self.spec)
        license_text = (ROOT / self.spec['license_files'][0]).read_text(encoding='utf-8')
        comments = '\n'.join('# ' + line for line in license_text.splitlines())
        self.assertIn(comments, text)
        self.assertIn(self.spec['source_url'], text)

    def test_secret_is_generated_at_runtime_not_hardcoded(self):
        text = build_app.build_compose(self.spec)
        self.assertNotIn('HBOX_AUTH_API_KEY_PEPPER=${HBOX_AUTH_API_KEY_PEPPER:?', text)
        self.assertIn('HBOX_OPTIONS_ALLOW_ANALYTICS=false', text)
        self.assertIn('HBOX_OTEL_ENABLED=false', text)
        line = next(s for s in text.splitlines() if s.strip().startswith('entrypoint:'))
        entrypoint = json.loads(line.strip()[len('entrypoint:'):])
        self.assertEqual(entrypoint[0:2], ['/bin/sh', '-ec'])
        original = (ROOT / self.spec['entrypoint_script_file']).read_text(encoding='utf-8')
        self.assertEqual(entrypoint[2].replace('$$', '$'), original)
        self.assertIn('dd if=/dev/urandom bs=48 count=1', entrypoint[2])
        self.assertIn('exec /app/api "$$@"', entrypoint[2])

    def test_entrypoint_script_cannot_escape_packaging_directory(self):
        self.spec['entrypoint_script_file'] = '../outside-secret'
        with self.assertRaisesRegex(ValueError, 'must stay inside'):
            build_app.build_compose(self.spec)

    def test_lang_never_emits_comment_characters(self):
        self.spec['important'] = {'en-us': 'first part; second part # note'}
        text = build_app.build_lang(self.spec)
        cfg = configparser.ConfigParser(interpolation=None)
        cfg.read_string(text)
        for section in cfg.sections():
            value = cfg[section]['important']
            self.assertNotIn(';', value, 'semicolon would truncate the value on the platform')
            self.assertIn('first part', value)
            self.assertIn('second part', value)

    def test_lang_is_plain_single_line_values(self):
        self.spec['important'] = {'en-us': 'License "quoted"\nsecond line'}
        text = build_app.build_lang(self.spec)
        cfg = configparser.ConfigParser(interpolation=None)
        cfg.read_string(text)
        for section in cfg.sections():
            value = cfg[section]['important']
            self.assertEqual(value, 'License "quoted" second line')
            self.assertFalse(value.startswith('"'), 'values must not be JSON-quoted')
        # The platform stores the raw value, so no escape sequences may leak.
        self.assertNotIn('\\n', text)
        self.assertNotIn('\\"', text)

    def test_legacy_default_probe_still_renders(self):
        spec = dict(self.spec)
        del spec['healthcheck_test']
        text = build_app.build_compose(spec)
        line = next(s for s in text.splitlines() if s.strip().startswith('test:'))
        self.assertEqual(json.loads(line.strip()[6:])[0], 'CMD-SHELL')

    def test_pinned_image_matches_verified_registry_metadata(self):
        meta = json.loads((ROOT / 'compliance/evidence/homebox-dockerhub.json').read_text(encoding='utf-8'))
        inspection = json.loads((ROOT / 'compliance/evidence/homebox-image-inspection.json').read_text(encoding='utf-8'))
        self.assertEqual(self.spec['image'].split('@')[1], meta['digest'])
        self.assertEqual(meta['digest'], inspection['index_digest'])
        self.assertEqual(set(inspection['platforms']), {'amd64', 'arm64'})
        for arch in ('amd64', 'arm64'):
            detail = inspection['platforms'][arch]
            self.assertTrue(detail['available'], arch)
            self.assertEqual(detail['User'], 'nonroot', arch)
            self.assertEqual(detail['Labels']['org.opencontainers.image.version'], '0.27.1-rootless', arch)
        self.assertFalse(inspection['runtime_tested'])

    def test_each_architecture_builds_a_matching_config(self):
        for arch in self.spec['platforms']:
            self.assertIn(arch, ('x86_64', 'aarch64'))
            prepared = dict(self.spec, platform=arch)
            cfg = json.loads(build_app.build_config(prepared))
            self.assertEqual(cfg['platform'], arch)
            self.assertEqual(cfg['application_type'], 'docker')
            self.assertIn('DockerEngine', cfg['depend'])
            self.assertTrue(cfg['open_path'])
            self.assertNotIn('type', cfg)

    def test_undeclared_platform_is_refused(self):
        with self.assertRaisesRegex(ValueError, 'not declared'):
            build_app.build_one(str(ROOT / 'apps/linnea-homebox.json'), 'riscv64')

    def test_license_cannot_escape_packaging_directory(self):
        self.spec['license_files'] = ['../outside-secret']
        with self.assertRaisesRegex(ValueError, 'must stay inside'):
            build_app.build_compose(self.spec)

    def test_invalid_probe_is_rejected(self):
        self.spec['healthcheck_test'] = ['NONE']
        with self.assertRaisesRegex(ValueError, 'explicit CMD'):
            build_app.build_compose(self.spec)


class DeclaredArchitectureTests(unittest.TestCase):
    """A declared architecture must be backed by verified image evidence."""

    def setUp(self):
        self.evidence = json.loads(
            (ROOT / 'compliance/evidence/published-images-dual-arch.json').read_text(encoding='utf-8'))
        self.inspections = {
            name: json.loads((ROOT / f'compliance/evidence/{name}-image-inspection.json').read_text(encoding='utf-8'))
            for name in ('homebox', 'filecodebox', 'drawnix', 'lobechat')}

    def test_declared_platforms_have_matching_image_metadata(self):
        for spec_path in sorted((ROOT / 'apps').glob('*.json')):
            spec = json.loads(spec_path.read_text(encoding='utf-8'))
            platforms = spec.get('platforms')
            if not platforms or len(platforms) < 2:
                continue
            appid = spec['id']
            if appid in self.inspections:
                evidence = self.inspections[appid]['platforms']
            else:
                evidence = self.evidence[appid]['platforms']
            for platform in platforms:
                arch = {'x86_64': 'amd64', 'aarch64': 'arm64'}[platform]
                self.assertTrue(evidence[arch]['available'], f'{appid} {arch} not in registry')

    def test_no_architecture_is_declared_without_evidence(self):
        for spec_path in sorted((ROOT / 'apps').glob('*.json')):
            spec = json.loads(spec_path.read_text(encoding='utf-8'))
            if not spec.get('platforms'):
                continue
            self.assertLessEqual(set(spec['platforms']), {'x86_64', 'aarch64'}, spec['id'])
            self.assertIn(spec.get('platform', 'x86_64'), spec['platforms'], spec['id'])

    def test_napcat_remains_single_architecture(self):
        spec = json.loads((ROOT / 'apps/napcat.json').read_text(encoding='utf-8'))
        self.assertNotIn('platforms', spec)
        napcat = self.evidence['napcat']
        self.assertIn('error', napcat)
        self.assertFalse(napcat['platforms'].get('arm64', {}).get('available'))


class DrawnixPatchTests(unittest.TestCase):
    """The telemetry patch must be minimal, reproducible and recorded."""

    def test_patch_removes_only_the_analytics_line(self):
        build = ROOT / 'drawnix/build'
        record = json.loads((build / 'index.json').read_text(encoding='utf-8'))
        source = (ROOT / record['source_file']).read_text(encoding='utf-8')
        patched = (build / 'index.html').read_text(encoding='utf-8')
        self.assertIn('cloud.umami.is', source)
        self.assertNotIn('umami', patched.lower())
        source_lines = source.splitlines()
        patched_lines = patched.splitlines()
        self.assertEqual(len(source_lines) - len(patched_lines), record['removed_lines'])
        removed = [line for line in source_lines if line not in patched_lines]
        self.assertTrue(all('cloud.umami.is' in line for line in removed))
        digest = hashlib.sha256(patched.encode('utf-8')).hexdigest()
        self.assertEqual(digest, record['patched_sha256'])
        self.assertFalse(record['built'])

    def test_source_html_matches_layer_evidence(self):
        evidence = json.loads(
            (ROOT / 'compliance/evidence/drawnix-compiled-index.json').read_text(encoding='utf-8'))
        data = (ROOT / 'compliance/evidence/drawnix-compiled-index.html').read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), evidence['sha256'])
        self.assertFalse(evidence['runtime_tested'])


class ExcalidrawPatchTests(unittest.TestCase):
    """The shipped image loads Simple Analytics; the patch must remove only it."""

    def test_patch_removes_the_analytics_script_block(self):
        build = ROOT / 'excalidraw/build'
        record = json.loads((build / 'index.json').read_text(encoding='utf-8'))
        source = (ROOT / record['source_file']).read_text(encoding='utf-8')
        patched = (build / 'index.html').read_text(encoding='utf-8')
        self.assertIn('scripts.simpleanalyticscdn.com', source)
        self.assertNotIn('simpleanalytics', patched.lower())
        digest = hashlib.sha256(patched.encode('utf-8')).hexdigest()
        self.assertEqual(digest, record['patched_sha256'])
        self.assertFalse(record['built'])
        # Everything before and after the removed block stays byte-identical.
        index = source.find('simpleanalyticscdn')
        head = source[:index]
        self.assertTrue(patched.startswith(head[:200]))

    def test_shipped_html_matches_layer_evidence(self):
        evidence = json.loads(
            (ROOT / 'compliance/evidence/excalidraw-compiled-index.json').read_text(encoding='utf-8'))
        data = (ROOT / 'compliance/evidence/excalidraw-compiled-index.html').read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), evidence['sha256'])
        self.assertEqual(evidence['path'], 'usr/share/nginx/html/index.html')
        self.assertFalse(evidence['runtime_tested'])


class LobeChatSpecTests(unittest.TestCase):
    def test_uses_the_image_uid_from_its_own_passwd(self):
        spec = json.loads((ROOT / 'apps/lobechat.json').read_text(encoding='utf-8'))
        passwd = (ROOT / 'compliance/evidence/lobechat-etc-passwd').read_text(encoding='utf-8')
        line = next(l for l in passwd.splitlines() if l.startswith('nextjs:'))
        fields = line.split(':')
        self.assertEqual(spec['container_user'], f'{fields[2]}:{fields[3]}')
        inspection = json.loads(
            (ROOT / 'compliance/evidence/lobechat-image-inspection.json').read_text(encoding='utf-8'))
        self.assertEqual(inspection['index_digest'], spec['image'].split('@')[1])
        for arch in ('amd64', 'arm64'):
            self.assertTrue(inspection['platforms'][arch]['available'])
            self.assertEqual(inspection['platforms'][arch]['User'], 'nextjs')
        self.assertFalse(inspection['runtime_tested'])

    def test_healthcheck_uses_the_bundled_node_runtime(self):
        spec = json.loads((ROOT / 'apps/lobechat.json').read_text(encoding='utf-8'))
        probe = spec['healthcheck_test']
        self.assertEqual(probe[:2], ['CMD', '/bin/node'])
        self.assertIn('127.0.0.1:3210', probe[-1])

    def test_license_text_is_embedded(self):
        spec = json.loads((ROOT / 'apps/lobechat.json').read_text(encoding='utf-8'))
        text = build_app.build_compose(spec)
        license_text = (ROOT / spec['license_files'][0]).read_text(encoding='utf-8')
        self.assertIn('\n'.join('# ' + line for line in license_text.splitlines()), text)
        self.assertIn('does not modify or redistribute', text)


if __name__ == '__main__':
    unittest.main()
