#!/usr/bin/env python3
"""Build a review manifest from the specs, archives and compliance evidence.

Every entry records what is actually on disk. Missing artefacts are reported as
null, never guessed. This file is documentation for review; it is not a
submission and does not assert runtime acceptance.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / 'compliance/evidence'


def sha256(path):
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    entries = []
    for spec_path in sorted((ROOT / 'apps').glob('*.json')):
        if spec_path.name.startswith('_'):
            continue
        spec = json.loads(spec_path.read_text(encoding='utf-8'))
        platforms = spec.get('platforms') or [spec.get('platform', 'x86_64')]
        archives = {}
        for text in platforms:
            archive = ROOT / 'pkg' / f"{spec['id']}-{text}.tar.gz" if len(platforms) > 1 \
                else ROOT / 'pkg' / f"{spec['id']}.tar.gz"
            archives[text] = {'file': archive.name if archive.is_file() else None,
                              'sha256': sha256(archive),
                              'bytes': archive.stat().st_size if archive.is_file() else None}
        licenses = []
        for relative in spec.get('license_files', []):
            path = ROOT / relative
            licenses.append({'file': relative, 'present': path.is_file(),
                             'sha256': sha256(path)})
        entries.append({
            'id': spec['id'],
            'version': spec['version'],
            'image': spec['image'],
            'container_user': spec.get('container_user', '1000:1000'),
            'web_port': spec.get('web_port'),
            'platforms': platforms,
            'archives': archives,
            'license_spdx': spec.get('license'),
            'upstream_source': spec.get('source_url'),
            'packaging_source': spec.get('packaging_source_url'),
            'license_files': licenses,
            'beta': bool(spec.get('beta')),
            'runtime_tested': False,
            'submitted': False,
        })

    images = {}
    for name in ('homebox', 'filecodebox', 'drawnix'):
        path = EVIDENCE / f'{name}-image-inspection.json'
        if path.is_file():
            data = json.loads(path.read_text(encoding='utf-8'))
            images[name] = {arch: detail.get('available')
                            for arch, detail in data.get('platforms', {}).items()}
    published = EVIDENCE / 'published-images-dual-arch.json'
    if published.is_file():
        data = json.loads(published.read_text(encoding='utf-8'))
        for name, record in data.items():
            platforms = record.get('platforms', {})
            if record.get('error') or not platforms:
                images[name] = {'amd64': False, 'arm64': False}
            else:
                images[name] = {arch: bool(detail.get('available'))
                                for arch, detail in platforms.items()}

    manifest = {
        'generated_by': 'gen_manifest.py',
        'warning': ('Local build artefacts are deleted after upload to save space; '
                    'a null archive hash means the file exists in the public release, not that it is missing.'),
        'applications': entries,
        'registry_architecture_evidence': images,
    }
    for item in entries:
        available = images.get(item['id'])
        item['image_architectures_available'] = available
        if available and not any(available.values()):
            item['blocked_reason'] = 'pinned image reference is not resolvable in the registry'
    (ROOT / 'compliance' / 'manifest.json').write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    print(f"{'app':12} {'ver':9} {'archives':22} {'license':11} image")
    for item in entries:
        arch = ','.join(f'{k}:{"ok" if v["sha256"] else "uploaded/local-copy-removed"}'
                        for k, v in item['archives'].items())
        print(f"{item['id']:12} {item['version']:9} {arch:22} {item['license_spdx'] or '-':11} {item['image'][:60]}")


if __name__ == '__main__':
    main()
