#!/usr/bin/env python3
"""Verify built dual-architecture archives: config platform and file parity.

This checks packaging metadata only. It does not prove the image runs on
aarch64 hardware, and it never claims runtime acceptance.
"""
import hashlib
import json
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parent
PKG = ROOT / 'pkg'


def read_members(path):
    with tarfile.open(path, 'r:gz') as archive:
        return {m.name: archive.extractfile(m).read() for m in archive.getmembers() if m.isfile()}


def main():
    rows = []
    failures = []
    for spec_path in sorted((ROOT / 'apps').glob('*.json')):
        spec = json.loads(spec_path.read_text(encoding='utf-8'))
        platforms = spec.get('platforms')
        appid = spec.get('id', '')
        if not platforms or len(platforms) < 2:
            continue
        outputs = {}
        for platform in platforms:
            archive = PKG / f'{appid}-{platform}.tar.gz'
            if not archive.is_file():
                failures.append(f'missing {archive.name}')
                continue
            members = read_members(archive)
            cfg = json.loads(members['config.ini'].decode('utf-8'))
            if cfg.get('platform') != platform:
                failures.append(f'{archive.name}: config platform {cfg.get("platform")} != {platform}')
            if sorted(members) != sorted(['config.ini', f'{appid}.lang', f'{appid}.svg', 'docker-compose.yml']):
                failures.append(f'{archive.name}: unexpected members {sorted(members)}')
            outputs[platform] = (members, cfg)
            rows.append((appid, platform, hashlib.sha256(archive.read_bytes()).hexdigest(),
                         archive.stat().st_size, cfg['version'], cfg['platform']))
        if len(outputs) == len(platforms):
            reference = next(iter(outputs.values()))[0]
            for platform, (members, _) in outputs.items():
                for name, data in members.items():
                    if name == 'config.ini':
                        continue
                    if data != reference[name]:
                        failures.append(f'{appid} {platform}: {name} differs between architectures')
    for row in rows:
        print('{0:9} {1:8} v{2:8} platform={3:8} {4:7} bytes sha256={5}'.format(
            row[0], row[1], row[4], row[5], row[3], row[2]))
    print(f'\n{len(rows)} archives checked')
    if failures:
        print('FAILURES:')
        for failure in failures:
            print('  ' + failure)
        return 1
    print('OK: every declared architecture has a matching archive; shared files are identical')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
