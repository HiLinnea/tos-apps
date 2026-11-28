#!/usr/bin/env python3
"""Check dual-architecture availability of already published app images.

Anonymous Docker Hub access only. Writes evidence for each repository/tag.
A missing arm64 descriptor is reported, never guessed.
"""
import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent / 'compliance' / 'evidence'
ACCEPT = ', '.join([
    'application/vnd.oci.image.index.v1+json',
    'application/vnd.docker.distribution.manifest.list.v2+json',
    'application/vnd.oci.image.manifest.v1+json',
    'application/vnd.docker.distribution.manifest.v2+json',
])
APPS = {
    'napcat': ('mlikiowa/napcat-docker', 'v4.18.42'),
    'astrbot': ('soulter/astrbot', 'v4.29.4'),
    'qinglong': ('whyour/qinglong', '2.24.0-debian'),
    'jellyfin': ('jellyfin/jellyfin', '12.4'),
    'koishi': ('koishijs/koishi', 'sha256:5f8b1ea86b0af2b92a56fd3be032074fb98716fe09a4bdfa93d74e14fc130612'),
}


def get_json(url, headers=None):
    request = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response), response.read()


def probe(name, repo, ref):
    """Return evidence for one repository reference (tag or digest); errors are recorded."""
    record = {'repository': repo, 'ref': ref, 'runtime_tested': False, 'platforms': {}}
    is_digest = ref.startswith('sha256:')
    if is_digest:
        record['index_digest'] = ref
    else:
        record['tag'] = ref
        try:
            data, _ = get_json(f'https://hub.docker.com/v2/repositories/{repo}/tags/{ref}')
            record['index_digest'] = data['digest']
            record['tag_last_pushed'] = data.get('tag_last_pushed')
            record['tag_status'] = data.get('tag_status')
        except urllib.error.HTTPError as exc:
            record['error'] = f'tag lookup HTTP {exc.code}'
            return record
    query = urllib.parse.urlencode({'service': 'registry.docker.io', 'scope': f'repository:{repo}:pull'})
    try:
        token, _ = get_json('https://auth.docker.io/token?' + query)
        bearer = {'Authorization': 'Bearer ' + token['token'], 'Accept': ACCEPT}
        index, _ = get_json(
            f"https://registry-1.docker.io/v2/{repo}/manifests/{record['index_digest']}", bearer)
        for platform in ('amd64', 'arm64'):
            descriptor = next((m for m in index.get('manifests', [])
                               if m.get('platform', {}).get('os') == 'linux'
                               and m.get('platform', {}).get('architecture') == platform), None)
            if descriptor is None:
                record['platforms'][platform] = {'available': False}
                continue
            manifest, _ = get_json(
                f"https://registry-1.docker.io/v2/{repo}/manifests/{descriptor['digest']}", bearer)
            config, _ = get_json(
                f"https://registry-1.docker.io/v2/{repo}/blobs/{manifest['config']['digest']}", bearer)
            cfg = config.get('config', {})
            record['platforms'][platform] = {
                'available': True,
                'manifest_digest': descriptor['digest'],
                'User': cfg.get('User'),
                'Entrypoint': cfg.get('Entrypoint'),
                'Cmd': cfg.get('Cmd'),
            }
    except urllib.error.HTTPError as exc:
        record['error'] = f'registry HTTP {exc.code}'
    return record


def main():
    results = {}
    for name, (repo, tag) in APPS.items():
        record = probe(name, repo, tag)
        results[name] = record
        print(name, record.get('error') or record['index_digest'],
              'amd64=' + str(record['platforms'].get('amd64', {}).get('available')),
              'arm64=' + str(record['platforms'].get('arm64', {}).get('available')))
    (ROOT / 'published-images-dual-arch.json').write_text(
        json.dumps(results, indent=2, ensure_ascii=True) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
