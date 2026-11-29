#!/usr/bin/env python3
"""Fetch public evidence only; no credentials or authenticated requests."""
import hashlib
from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent / 'compliance' / 'evidence'
URLS = {
    'tos-docker.md': 'https://raw.githubusercontent.com/terramaster-tos/tos-app-pkg-tools/main/TOS%207%20Application%20Development%20Guide/09_Docker_Development.md',
    'tos-review.md': 'https://raw.githubusercontent.com/terramaster-tos/tos-app-pkg-tools/main/TOS%207%20Application%20Development%20Guide/16_Review_Standards.md',
    'homebox-LICENSE': 'https://raw.githubusercontent.com/sysadminsmedia/homebox/v0.27.1/LICENSE',
    'homebox-Dockerfile.rootless': 'https://raw.githubusercontent.com/sysadminsmedia/homebox/v0.27.1/Dockerfile.rootless',
    'homebox-README.md': 'https://raw.githubusercontent.com/sysadminsmedia/homebox/v0.27.1/README.md',
    'filecodebox-LICENSE': 'https://raw.githubusercontent.com/vastsa/FileCodeBox/v2.9.0/LICENSE',
    'filecodebox-Dockerfile': 'https://raw.githubusercontent.com/vastsa/FileCodeBox/v2.9.0/Dockerfile',
    'filecodebox-README.md': 'https://raw.githubusercontent.com/vastsa/FileCodeBox/v2.9.0/readme.md',
    'drawnix-LICENSE': 'https://raw.githubusercontent.com/plait-board/drawnix/v0.4.1/LICENSE',
    'drawnix-Dockerfile': 'https://raw.githubusercontent.com/plait-board/drawnix/v0.4.1/Dockerfile',
    'drawnix-index.html': 'https://raw.githubusercontent.com/plait-board/drawnix/v0.4.1/apps/web/index.html',
    'excalidraw-LICENSE': 'https://raw.githubusercontent.com/excalidraw/excalidraw/release/LICENSE',
    'homebox-main.go': 'https://raw.githubusercontent.com/sysadminsmedia/homebox/v0.27.1/backend/app/api/main.go',
    'homebox-conf_otel.go': 'https://raw.githubusercontent.com/sysadminsmedia/homebox/v0.27.1/backend/internal/sys/config/conf_otel.go',
    'homebox-dockerhub.json': 'https://hub.docker.com/v2/repositories/sysadminsmedia/homebox/tags/0.27.1-rootless',
    'filecodebox-dockerhub.json': 'https://hub.docker.com/v2/repositories/lanol/filecodebox/tags/2.9.0',
    'drawnix-dockerhub.json': 'https://hub.docker.com/v2/repositories/pubuzhixing/drawnix/tags/v0.4.1',
    'lobechat-LICENSE': 'https://raw.githubusercontent.com/lobehub/lobe-chat/v1.143.3/LICENSE',
    'navidrome-LICENSE': 'https://raw.githubusercontent.com/navidrome/navidrome/v0.60.3/LICENSE',
    'gitea-LICENSE': 'https://raw.githubusercontent.com/go-gitea/gitea/v28.4.0/LICENSE',
    'kuma-LICENSE': 'https://raw.githubusercontent.com/louislam/uptime-kuma/2.5.12/LICENSE',
    'vaultwarden-LICENSE': 'https://raw.githubusercontent.com/dani-garcia/vaultwarden/1.37.5/LICENSE.txt',
    'memos-LICENSE': 'https://raw.githubusercontent.com/usememos/memos/main/LICENSE',
    'filebrowser-LICENSE': 'https://raw.githubusercontent.com/filebrowser/filebrowser/v2.63.23/LICENSE',
}

def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    records = []
    for name, url in URLS.items():
        cached = (ROOT / name).is_file()
        if cached:
            data = (ROOT / name).read_bytes()
        else:
            req = urllib.request.Request(url, headers={'User-Agent': 'tos-compliance-audit/1.0'})
            with urllib.request.urlopen(req, timeout=45) as response:
                data = response.read()
            (ROOT / name).write_bytes(data)
        records.append({'file': name, 'url': url, 'sha256': hashlib.sha256(data).hexdigest(),
                        'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
                        'from_local_cache': cached})
        print(name, len(data), 'cached' if cached else 'downloaded')
    (ROOT / 'sources.json').write_text(json.dumps(records, indent=2) + '\n', encoding='utf-8')

if __name__ == '__main__':
    main()
