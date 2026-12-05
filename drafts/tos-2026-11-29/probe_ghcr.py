#!/usr/bin/env python3
"""Probe ghcr.io repositories: highest version tag, digests, config, arch list."""
import json
import re
import urllib.parse
import urllib.request

ACCEPT = ", ".join([
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
])


def token(repo):
    url = "https://ghcr.io/token?" + urllib.parse.urlencode(
        {"scope": f"repository:{repo}:pull", "service": "ghcr.io"})
    with urllib.request.urlopen(url, timeout=40) as response:
        return json.load(response)["token"]


def get(url, tok, accept=ACCEPT):
    request = urllib.request.Request(url, headers={"Authorization": "Bearer " + tok, "Accept": accept})
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read(), response.headers.get("Docker-Content-Digest")


def vkey(value):
    match = re.fullmatch(r"v?(\d+)(?:\.(\d+))?(?:\.(\d+))?", value)
    return tuple(int(g or 0) for g in match.groups())


def highest_version_tag(repo, tok):
    raw, _ = get(f"https://ghcr.io/v2/{repo}/tags/list?n=1000", tok, "application/json")
    tags = json.loads(raw).get("tags") or []
    versioned = [t for t in tags if re.fullmatch(r"v?\d+(\.\d+){1,2}", t)]
    versioned.sort(key=vkey)
    return (versioned[-1] if versioned else None), tags


def probe(repo):
    tok = token(repo)
    tag, tags = highest_version_tag(repo, tok)
    if not tag:
        print(f"{repo}: no version tag (sample {tags[:5]})")
        return
    raw, digest = get(f"https://ghcr.io/v2/{repo}/manifests/{tag}", tok)
    index = json.loads(raw)
    if "manifests" in index:
        archs = sorted({m.get("platform", {}).get("architecture")
                        for m in index["manifests"] if m.get("platform", {}).get("os") == "linux"})
        target = next(m for m in index["manifests"]
                      if m.get("platform", {}).get("os") == "linux"
                      and m.get("platform", {}).get("architecture") == "amd64")
        raw, _ = get(f"https://ghcr.io/v2/{repo}/manifests/{target['digest']}", tok)
        manifest = json.loads(raw)
    else:
        archs = ["(single-manifest)"]
        manifest = index
    raw, _ = get(f"https://ghcr.io/v2/{repo}/blobs/{manifest['config']['digest']}", tok)
    cfg = json.loads(raw)["config"]
    print(f"ghcr.io/{repo}:{tag}")
    print(f"   digest={digest}")
    print(f"   archs={archs}")
    print(f"   User={cfg.get('User')!r} Ports={list((cfg.get('ExposedPorts') or {}).keys())} "
          f"Vols={list((cfg.get('Volumes') or {}).keys())} WD={cfg.get('WorkingDir')}")
    print(f"   Entry={str(cfg.get('Entrypoint'))[:80]}")
    print(f"   Cmd={str(cfg.get('Cmd'))[:110]}")
    env = [e for e in (cfg.get("Env") or []) if any(k in e for k in ("PORT", "HOME", "DATA", "N8N", "APP"))]
    print(f"   Env={env[:4]}")
    print(f"   sizeMB={round(sum(l['size'] for l in manifest['layers']) / 1e6, 1)} layers={len(manifest['layers'])}")


if __name__ == "__main__":
    import sys
    for repo in sys.argv[1:]:
        try:
            probe(repo)
        except Exception as exc:  # noqa: BLE001
            print(repo, "ERROR", type(exc).__name__, str(exc)[:110])
