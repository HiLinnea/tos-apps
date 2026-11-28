#!/usr/bin/env python3
"""Inspect public Docker Hub OCI metadata for amd64 and arm64, not runtime/CVEs.

Uses only anonymous pull authorization. Never reads developer/GitHub credentials.
Downloads index, per-platform manifest, and image configuration; verifies SHA-256.
"""
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent / 'compliance' / 'evidence'
PLATFORMS = ('amd64', 'arm64')
IMAGES = {
    'homebox': 'sysadminsmedia/homebox',
    'filecodebox': 'lanol/filecodebox',
    'drawnix': 'pubuzhixing/drawnix',
}
ACCEPT = ', '.join([
    'application/vnd.oci.image.index.v1+json',
    'application/vnd.docker.distribution.manifest.list.v2+json',
    'application/vnd.oci.image.manifest.v1+json',
    'application/vnd.docker.distribution.manifest.v2+json',
])


def verify(data, digest):
    if 'sha256:' + hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Registry digest verification failed')
    return data


def inspect(name, repo):
    meta = json.loads((ROOT / f'{name}-dockerhub.json').read_text(encoding='utf-8'))
    query = urllib.parse.urlencode({'service': 'registry.docker.io', 'scope': f'repository:{repo}:pull'})
    with urllib.request.urlopen('https://auth.docker.io/token?' + query, timeout=30) as response:
        token = json.load(response)['token']

    def fetch(kind, digest, suffix):
        path = ROOT / f'{name}-oci-{suffix}.json'
        if path.exists():
            return json.loads(verify(path.read_bytes(), digest))
        req = urllib.request.Request(
            f'https://registry-1.docker.io/v2/{repo}/{kind}/{digest}',
            headers={'Authorization': 'Bearer ' + token, 'Accept': ACCEPT},
        )
        with urllib.request.urlopen(req, timeout=30) as response:
            data = verify(response.read(), digest)
        path.write_bytes(data)
        return json.loads(data)

    index = fetch('manifests', meta['digest'], 'index')
    result = {'repository': repo, 'tag': meta['name'], 'index_digest': meta['digest'],
              'platforms': {}, 'runtime_tested': False}
    for platform in PLATFORMS:
        descriptor = next((m for m in index['manifests']
                           if m.get('platform', {}).get('os') == 'linux'
                           and m.get('platform', {}).get('architecture') == platform), None)
        if descriptor is None:
            result['platforms'][platform] = {'available': False}
            continue
        manifest = fetch('manifests', descriptor['digest'], f'{platform}-manifest')
        image = fetch('blobs', manifest['config']['digest'], f'{platform}-config')
        cfg = image['config']
        result['platforms'][platform] = {
            'available': True,
            'manifest_digest': descriptor['digest'],
            'config_digest': manifest['config']['digest'],
            'created': image.get('created'),
            'User': cfg.get('User'),
            'WorkingDir': cfg.get('WorkingDir'),
            'Entrypoint': cfg.get('Entrypoint'),
            'Cmd': cfg.get('Cmd'),
            'Healthcheck': cfg.get('Healthcheck'),
            'Labels': cfg.get('Labels'),
        }
        print(name, platform, 'user=', repr(cfg.get('User')), 'created=', image.get('created'))
    out = ROOT / f'{name}-image-inspection.json'
    out.write_text(json.dumps(result, indent=2, ensure_ascii=True) + '\n', encoding='utf-8')


if __name__ == '__main__':
    for name, repo in IMAGES.items():
        inspect(name, repo)
