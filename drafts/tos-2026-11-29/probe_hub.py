#!/usr/bin/env python3
"""Probe Docker Hub repositories: highest version tag, digests, config, archs."""
import json
import re
import sys
import urllib.parse
import urllib.request

ACCEPT = ", ".join([
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
])


def get_json(url, headers=None):
    request = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def token(repo):
    query = urllib.parse.urlencode({"service": "registry.docker.io", "scope": f"repository:{repo}:pull"})
    return get_json("https://auth.docker.io/token?" + query)["token"]


def vkey(value):
    match = re.fullmatch(r"v?(\d+)(?:\.(\d+))?(?:\.(\d+))?", value)
    return tuple(int(g or 0) for g in match.groups())


def probe(repo):
    tags = get_json(f"https://hub.docker.com/v2/repositories/{repo}/tags?page_size=100&ordering=last_updated")
    names = [t["name"] for t in tags.get("results", [])]
    versioned = [n for n in names if re.fullmatch(r"v?\d+(\.\d+){0,2}", n)]
    versioned.sort(key=vkey)
    tag = versioned[-1] if versioned else None
    if tag is None:
        print(f"{repo}: no simple version tag (sample {names[:5]})")
        return
    meta = get_json(f"https://hub.docker.com/v2/repositories/{repo}/tags/{tag}")
    tok = token(repo)
    bearer = {"Authorization": "Bearer " + tok, "Accept": ACCEPT}
    index = get_json(f"https://registry-1.docker.io/v2/{repo}/manifests/{meta['digest']}", bearer)
    if "manifests" in index:
        archs = sorted({m.get("platform", {}).get("architecture")
                        for m in index["manifests"] if m.get("platform", {}).get("os") == "linux"})
        target = next(m for m in index["manifests"]
                      if m.get("platform", {}).get("os") == "linux"
                      and m.get("platform", {}).get("architecture") == "amd64")
        manifest = get_json(f"https://registry-1.docker.io/v2/{repo}/manifests/{target['digest']}", bearer)
    else:
        archs = ["(single-manifest)"]
        manifest = index
    cfg = get_json(
        f"https://registry-1.docker.io/v2/{repo}/blobs/{manifest['config']['digest']}", bearer)["config"]
    print(f"{repo}:{tag}  pushed={str(meta.get('tag_last_pushed'))[:10]}")
    print(f"   digest={meta['digest']}")
    print(f"   archs={archs}")
    print(f"   User={cfg.get('User')!r} Ports={list((cfg.get('ExposedPorts') or {}).keys())} "
          f"Vols={list((cfg.get('Volumes') or {}).keys())}")
    print(f"   Entry={str(cfg.get('Entrypoint'))[:80]}")
    print(f"   Cmd={str(cfg.get('Cmd'))[:110]}")
    env = [e for e in (cfg.get("Env") or []) if any(k in e for k in ("PORT", "HOME", "DATA", "CONFIG"))]
    print(f"   Env={env[:4]}")
    print(f"   sizeMB={round(sum(l['size'] for l in manifest['layers']) / 1e6, 1)}")


if __name__ == "__main__":
    for name in sys.argv[1:]:
        try:
            probe(name)
        except Exception as exc:  # noqa: BLE001
            print(name, "ERROR", type(exc).__name__, str(exc)[:110])
