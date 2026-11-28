#!/usr/bin/env python3
"""Remove the Simple Analytics loader from the pinned Excalidraw index.html.

Evidence: the shipped image (excalidraw/excalidraw@sha256:f7ee194a…) contains a
script that dynamically appends https://scripts.simpleanalyticscdn.com/latest.js
even though the self-hosting docs claim analytics are disabled. The block is
removed as a whole <script> element; no other byte is touched.
"""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / 'compliance/evidence'
OUT = ROOT / 'excalidraw/build'
MARKER = 'scripts.simpleanalyticscdn.com'
SCRIPT_RE = re.compile(r'<script\b[^>]*>.*?</script>', re.DOTALL)


def main():
    source = EVIDENCE / 'excalidraw-compiled-index.html'
    record = json.loads((EVIDENCE / 'excalidraw-compiled-index.json').read_text(encoding='utf-8'))
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != record['sha256']:
        raise SystemExit('Extracted HTML does not match its recorded digest')
    text = data.decode('utf-8')
    blocks = [m for m in SCRIPT_RE.finditer(text) if MARKER in m.group(0)]
    if len(blocks) != 1:
        raise SystemExit(f'Expected exactly one analytics script block, found {len(blocks)}')
    block = blocks[0]
    patched = text[:block.start()] + text[block.end():]
    if MARKER in patched or 'simpleanalytics' in patched.lower():
        raise SystemExit('Analytics reference still present after removal')
    if len(SCRIPT_RE.findall(text)) - len(SCRIPT_RE.findall(patched)) != 1:
        raise SystemExit('Removal changed the script count by more than one')

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'index.html').write_bytes(patched.encode('utf-8'))
    result = {
        'source_file': 'compliance/evidence/excalidraw-compiled-index.html',
        'source_sha256': record['sha256'],
        'patched_file': 'excalidraw/build/index.html',
        'patched_sha256': hashlib.sha256(patched.encode('utf-8')).hexdigest(),
        'removed_bytes': len(text.encode('utf-8')) - len(patched.encode('utf-8')),
        'removed_marker': MARKER,
        'kept_cdn_asset_path': 'https://excalidraw.nyc3.cdn.digitaloceanspaces.com/oss/',
        'built': False,
        'runtime_tested': False,
    }
    (OUT / 'index.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
