"""Unit tests; these do not replace Docker/TOS runtime acceptance."""
import configparser
import json
from pathlib import Path
import unittest

import build_app

ROOT = Path(__file__).resolve().parent

class GeneratorTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((ROOT / 'apps/homebox.json').read_text(encoding='utf-8'))

    def test_homebox_explicit_probe_and_user(self):
        text = build_app.build_compose(self.spec)
        self.assertIn('user: "65532:65532"', text)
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

    def test_secret_is_required_not_hardcoded(self):
        text = build_app.build_compose(self.spec)
        self.assertIn('HBOX_AUTH_API_KEY_PEPPER=${HBOX_AUTH_API_KEY_PEPPER:?', text)
        self.assertIn('HBOX_OPTIONS_ALLOW_ANALYTICS=false', text)
        self.assertIn('HBOX_OTEL_ENABLED=false', text)

    def test_lang_escapes_quotes_and_newlines(self):
        self.spec['important'] = {'en-us': 'License "quoted"\nsecond line'}
        text = build_app.build_lang(self.spec)
        cfg = configparser.ConfigParser(interpolation=None)
        cfg.read_string(text)
        for section in cfg.sections():
            self.assertEqual(json.loads(cfg[section]['important']), 'License "quoted"\nsecond line')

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
        self.assertEqual(inspection['User'], 'nonroot')
        self.assertEqual(inspection['Labels']['org.opencontainers.image.version'], '0.27.1-rootless')
        self.assertFalse(inspection['runtime_tested'])

    def test_license_cannot_escape_packaging_directory(self):
        self.spec['license_files'] = ['../outside-secret']
        with self.assertRaisesRegex(ValueError, 'must stay inside'):
            build_app.build_compose(self.spec)

    def test_invalid_probe_is_rejected(self):
        self.spec['healthcheck_test'] = ['NONE']
        with self.assertRaisesRegex(ValueError, 'explicit CMD'):
            build_app.build_compose(self.spec)

if __name__ == '__main__':
    unittest.main()
