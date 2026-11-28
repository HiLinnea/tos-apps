#!/usr/bin/env python3
"""Read one digest-verified public OCI layer without extracting archive paths."""
import hashlib
import io
import json
from pathlib import Path
import tarfile
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / 'compliance/evidence'
CACHE = ROOT / '.cache'


def read_app_index():
    manifest = json.loads((EVIDENCE / 'drawnix-oci-amd64-manifest.json').read_text(encoding='utf-8'))
    layer = manifest['layers'][-1]
    digest = layer['digest']
    CACHE.mkdir(exist_ok=True)
    cache = CACHE / ('drawnix-' + digest.split(':')[1] + '.tar.gz')
    if cache.is_file():
        raw = cache.read_bytes()
    else:
        query = urllib.parse.urlencode({'service': 'registry.docker.io', 'scope': 'repository:pubuzhixing/drawnix:pull'})
        with urllib.request.urlopen('https://auth.docker.io/token?' + query, timeout=30) as response:
            token = json.load(response)['token']
        request = urllib.request.Request('https://registry-1.docker.io/v2/pubuzhixing/drawnix/blobs/' + digest,
                                         headers={'Authorization': 'Bearer ' + token})
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read()
        if len(raw) != layer['size']:
            raise ValueError('Unexpected layer size')
        if 'sha256:' + hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError('Layer digest mismatch')
        cache.write_bytes(raw)
    if 'sha256:' + hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('Cached layer digest mismatch')
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:gz') as archive:
        target = archive.getmember('home/static/index.html')
        if not target.isfile() or target.size > 1024 * 1024:
            raise ValueError('Unexpected index.html entry')
        with archive.extractfile(target) as source:
            html = source.read()
    (EVIDENCE / 'drawnix-compiled-index.html').write_bytes(html)
    record = {'image': 'pubuzhixing/drawnix', 'platform': 'linux/amd64', 'layer_digest': digest,
              'archive_entry': 'home/static/index.html', 'sha256': hashlib.sha256(html).hexdigest(),
              'size': len(html), 'runtime_tested': False}
    (EVIDENCE / 'drawnix-compiled-index.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(record, indent=2))

if __name__ == '__main__':
    read_app_index()
