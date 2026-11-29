#!/usr/bin/env python3
"""Stream a single file out of a pinned image layer without caching the blob.

The registry response is wrapped in a streaming tar reader (mode "r|*"), so a
600 MB layer costs no disk space: we stop as soon as the wanted member is read.
Only that member is materialised, and only if it is small.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / 'compliance' / 'evidence'
ACCEPT = ', '.join([
    'application/vnd.oci.image.index.v1+json',
    'application/vnd.docker.distribution.manifest.list.v2+json',
    'application/vnd.oci.image.manifest.v1+json',
    'application/vnd.docker.distribution.manifest.v2+json',
])


def jget(url, headers=None):
    request = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.load(response)


def list_members(options, pattern):
    """List member names matching a regex without keeping any blob on disk."""
    query = urllib.parse.urlencode({'service': 'registry.docker.io',
                                    'scope': f'repository:{options.repo}:pull'})
    token = jget('https://auth.docker.io/token?' + query)['token']
    bearer = {'Authorization': 'Bearer ' + token, 'Accept': ACCEPT}
    index = jget(f'https://registry-1.docker.io/v2/{options.repo}/manifests/{options.digest}', bearer)
    descriptor = next(m for m in index['manifests']
                      if m.get('platform', {}).get('os') == 'linux'
                      and m.get('platform', {}).get('architecture') == options.arch)
    manifest = jget(
        f"https://registry-1.docker.io/v2/{options.repo}/manifests/{descriptor['digest']}", bearer)
    matches = set()
    for layer in reversed(manifest['layers']):
        request = urllib.request.Request(
            f"https://registry-1.docker.io/v2/{options.repo}/blobs/{layer['digest']}",
            headers={'Authorization': 'Bearer ' + token})
        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                with tarfile.open(fileobj=response, mode='r|*') as archive:
                    for member in archive:
                        name = member.name.lstrip('./')
                        if pattern in name:
                            matches.add(name)
        except (tarfile.TarError, OSError) as exc:
            print('skip layer', layer['digest'][:19], str(exc)[:80])
    for name in sorted(matches):
        print(name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', required=True)
    parser.add_argument('--repo', required=True)
    parser.add_argument('--arch', default='amd64')
    parser.add_argument('--digest', required=True)
    parser.add_argument('--path')
    parser.add_argument('--list', help='substring to list instead of extracting')
    options = parser.parse_args()
    if options.list:
        list_members(options, options.list)
        return
    if not options.path:
        parser.error('--path is required unless --list is used')

    query = urllib.parse.urlencode({'service': 'registry.docker.io',
                                    'scope': f'repository:{options.repo}:pull'})
    token = jget('https://auth.docker.io/token?' + query)['token']
    bearer = {'Authorization': 'Bearer ' + token, 'Accept': ACCEPT}
    index = jget(f'https://registry-1.docker.io/v2/{options.repo}/manifests/{options.digest}', bearer)
    descriptor = next(m for m in index['manifests']
                      if m.get('platform', {}).get('os') == 'linux'
                      and m.get('platform', {}).get('architecture') == options.arch)
    manifest = jget(
        f"https://registry-1.docker.io/v2/{options.repo}/manifests/{descriptor['digest']}", bearer)
    for layer in reversed(manifest['layers']):
        url = f"https://registry-1.docker.io/v2/{options.repo}/blobs/{layer['digest']}"
        request = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + token})
        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                with tarfile.open(fileobj=response, mode='r|*') as archive:
                    for member in archive:
                        if member.name.lstrip('./') != options.path or not member.isfile():
                            continue
                        if member.size > 4 * 1024 * 1024:
                            raise SystemExit('unexpectedly large file')
                        data = archive.extractfile(member).read()
                        out = EVIDENCE / f'{options.name}-{options.path.replace("/", "-")}'
                        out.write_bytes(data)
                        record = {'image': f"{options.repo}", 'index_digest': options.digest,
                                  'platform': f"linux/{options.arch}", 'layer_digest': layer['digest'],
                                  'path': options.path, 'sha256': hashlib.sha256(data).hexdigest(),
                                  'size': len(data), 'runtime_tested': False}
                        (EVIDENCE / f'{options.name}-{options.path.replace("/", "-")}.json').write_text(
                            json.dumps(record, indent=2) + '\n', encoding='utf-8')
                        print(json.dumps(record, indent=2))
                        return
        except (tarfile.TarError, OSError) as exc:
            print('skip layer', layer['digest'][:19], str(exc)[:80])
    raise SystemExit(f'{options.path} not found')


if __name__ == '__main__':
    main()
