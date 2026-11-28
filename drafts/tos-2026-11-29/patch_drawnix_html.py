#!/usr/bin/env python3
"""Remove the unconditional Umami analytics tag from the verified Drawnix HTML.

Input is the exact index.html extracted from the pinned image layer
(compliance/evidence/drawnix-compiled-index.html, digest recorded in JSON).
The output keeps byte-identical content apart from the removed <script> line,
so the change is reviewable as a one-line diff.
Never replace a compiled page with the TypeScript source index.html.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / 'compliance/evidence'
OUT = ROOT / 'drawnix/build'


def main():
    source = EVIDENCE / 'drawnix-compiled-index.html'
    record = json.loads((EVIDENCE / 'drawnix-compiled-index.json').read_text(encoding='utf-8'))
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != record['sha256']:
        raise SystemExit('Extracted HTML does not match its recorded digest')
    text = data.decode('utf-8')
    marker = 'https://cloud.umami.is/script.js'
    lines = text.splitlines(keepends=True)
    kept = [line for line in lines if marker not in line]
    if len(kept) != len(lines) - 1:
        raise SystemExit(f'Expected exactly one analytics line, removed {len(lines) - len(kept)}')
    patched = ''.join(kept)
    if marker in patched or 'umami' in patched.lower():
        raise SystemExit('Analytics reference still present after removal')
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / 'index.html'
    target.write_bytes(patched.encode('utf-8'))
    result = {
        'source_file': 'compliance/evidence/drawnix-compiled-index.html',
        'source_sha256': record['sha256'],
        'patched_file': 'drawnix/build/index.html',
        'patched_sha256': hashlib.sha256(patched.encode('utf-8')).hexdigest(),
        'removed_lines': len(lines) - len(kept),
        'removed_marker': marker,
        'built': False,
        'runtime_tested': False,
    }
    (OUT / 'index.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
