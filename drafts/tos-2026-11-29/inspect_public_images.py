#!/usr/bin/env python3
"""Inspect public Docker Hub OCI metadata, not application runtime or CVEs.

Uses only anonymous pull authorization. Never reads developer/GitHub credentials.
Downloads index, amd64 manifest, and image configuration; verifies their digests.
"""
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent / 'compliance' / 'evidence'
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
            data = verify(path.read_bytes(), digest)
        else:
            req = urllib.request.Request(
                f'https://registry-1.docker.io/v2/{repo}/{kind}/{digest}',
                headers={'Authorization': 'Bearer ' + token, 'Accept': ACCEPT},
            )
            with urllib.request.urlopen(req, timeout=30) as response:
                data = verify(response.read(), digest)
            path.write_bytes(data)
        return json.loads(data)

    index = fetch('manifests', meta['digest'], 'index')
    manifest_desc = next(m for m in index['manifests']
                         if m.get('platform', {}).get('os') == 'linux'
                         and m.get('platform', {}).get('architecture') == 'amd64')
    manifest = fetch('manifests', manifest_desc['digest'], 'amd64-manifest')
    image = fetch('blobs', manifest['config']['digest'], 'amd64-config')
    cfg = image['config']
    result = {'repository': repo, 'tag': meta['name'], 'index_digest': meta['digest'],
              'platform': 'linux/amd64', 'manifest_digest': manifest_desc['digest'],
              'config_digest': manifest['config']['digest'], 'created': image.get('created'),
              'User': cfg.get('User'), 'WorkingDir': cfg.get('WorkingDir'),
              'Entrypoint': cfg.get('Entrypoint'), 'Cmd': cfg.get('Cmd'),
              'Healthcheck': cfg.get('Healthcheck'), 'Labels': cfg.get('Labels'),
              'runtime_tested': False}
    (ROOT / f'{name}-image-inspection.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(name, 'verified amd64 OCI metadata; user=', repr(cfg.get('User')), 'created=', image.get('created'))

if __name__ == '__main__':
    for name, repo in IMAGES.items():
        inspect(name, repo)
