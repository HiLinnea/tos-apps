#!/usr/bin/env python3
"""Locate a file inside a pinned public image without running it.

Downloads amd64 layers (largest last) until the target path is found, verifies
each layer digest, and records the extracted file hash. Never extracts unsafe
paths: only the single requested regular file is read.
"""
import hashlib
import http.client
import io
import json
from pathlib import Path
import tarfile
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / 'compliance/evidence'
CACHE = ROOT / '.cache'
TARGETS = {
    # name: (repository, tag, image index digest, file path inside image)
    'excalidraw': ('excalidraw/excalidraw', 'latest',
                   'sha256:f7ee194addd607bf831d2af0f0a34463dd4225e426cf35199ef0b12a803398e9',
                   'usr/share/nginx/html/index.html'),
}
ACCEPT = ', '.join([
    'application/vnd.oci.image.index.v1+json',
    'application/vnd.docker.distribution.manifest.list.v2+json',
    'application/vnd.oci.image.manifest.v1+json',
    'application/vnd.docker.distribution.manifest.v2+json',
])
MAX_LAYER = 80 * 1024 * 1024


def jget(url, headers=None):
    request = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def fetch_layer(repo, token, digest, size):
    CACHE.mkdir(exist_ok=True)
    cache = CACHE / f'{repo.replace("/", "-")}-{digest.split(":")[1]}.tar.gz'
    if cache.is_file():
        raw = cache.read_bytes()
    else:
        if size > MAX_LAYER:
            raise ValueError(f'layer {digest} is {size} bytes; refusing to download')
        raw = None
        for attempt in range(4):
            request = urllib.request.Request(
                f'https://registry-1.docker.io/v2/{repo}/blobs/{digest}',
                headers={'Authorization': 'Bearer ' + token})
            try:
                with urllib.request.urlopen(request, timeout=180) as response:
                    chunks = []
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        chunks.append(chunk)
                raw = b''.join(chunks)
            except (http.client.IncompleteRead, OSError) as exc:
                print(f'retry layer {digest[:19]} attempt {attempt + 1}: {exc}')
                continue
            if len(raw) == size:
                break
            print(f'retry layer {digest[:19]} attempt {attempt + 1}: got {len(raw)} of {size}')
            raw = None
        if raw is None:
            raise ValueError(f'could not download layer {digest}')
        cache.write_bytes(raw)
    if 'sha256:' + hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('Layer digest mismatch')
    return raw


def find_in_image(name, repo, tag, index_digest, target_path):
    query = urllib.parse.urlencode({'service': 'registry.docker.io', 'scope': f'repository:{repo}:pull'})
    token = jget('https://auth.docker.io/token?' + query)['token']
    bearer = {'Authorization': 'Bearer ' + token, 'Accept': ACCEPT}
    index = jget(f'https://registry-1.docker.io/v2/{repo}/manifests/{index_digest}', bearer)
    descriptor = next(m for m in index['manifests']
                      if m.get('platform', {}).get('os') == 'linux'
                      and m.get('platform', {}).get('architecture') == 'amd64')
    manifest = jget(f"https://registry-1.docker.io/v2/{repo}/manifests/{descriptor['digest']}", bearer)
    for layer in reversed(manifest['layers']):
        try:
            raw = fetch_layer(repo, token, layer['digest'], layer['size'])
        except ValueError as exc:
            print('skip', layer['digest'], exc)
            continue
        try:
            with tarfile.open(fileobj=io.BytesIO(raw), mode='r:*') as archive:
                matches = [m for m in archive.getmembers()
                           if m.name.lstrip('./') == target_path and m.isfile()]
                if not matches:
                    continue
                member = matches[0]
                if member.size > 2 * 1024 * 1024:
                    raise ValueError('unexpectedly large file')
                with archive.extractfile(member) as source:
                    data = source.read()
        except (tarfile.TarError, OSError):
            continue
        out = EVIDENCE / f'{name}-compiled-index.html'
        out.write_bytes(data)
        record = {'image': f'{repo}:{tag}', 'index_digest': index_digest, 'platform': 'linux/amd64',
                  'layer_digest': layer['digest'], 'path': target_path,
                  'sha256': hashlib.sha256(data).hexdigest(), 'size': len(data),
                  'runtime_tested': False}
        (EVIDENCE / f'{name}-compiled-index.json').write_text(
            json.dumps(record, indent=2) + '\n', encoding='utf-8')
        print(json.dumps(record, indent=2))
        return record
    raise SystemExit(f'{target_path} not found in {repo}:{tag}')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Extract one file from a pinned public image')
    parser.add_argument('--name', required=True)
    parser.add_argument('--repo', required=True)
    parser.add_argument('--tag', required=True)
    parser.add_argument('--digest', required=True, help='image index digest')
    parser.add_argument('--path', required=True, help='file path inside the image')
    parser.add_argument('--max-mb', type=int, default=80, help='largest layer to download')
    options = parser.parse_args()
    MAX_LAYER = options.max_mb * 1024 * 1024
    find_in_image(options.name, options.repo, options.tag, options.digest, options.path)
