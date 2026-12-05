#!/usr/bin/env python3
"""Stream one file (or list members) out of a pinned ghcr.io image.

No blob is written to disk: the registry response is fed straight into a
streaming tar reader, so a 1 GB layer costs no space. Anonymous token only.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "compliance" / "evidence"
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
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read(), response.headers.get("Docker-Content-Digest")


def manifest_for(repo, digest, arch, tok):
    raw, _ = get(f"https://ghcr.io/v2/{repo}/manifests/{digest}", tok)
    index = json.loads(raw)
    if "manifests" in index:
        target = next(m for m in index["manifests"]
                      if m.get("platform", {}).get("os") == "linux"
                      and m.get("platform", {}).get("architecture") == arch)
        raw, _ = get(f"https://ghcr.io/v2/{repo}/manifests/{target['digest']}", tok)
        return json.loads(raw), target["digest"]
    return index, digest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--digest", required=True)
    parser.add_argument("--arch", default="amd64")
    parser.add_argument("--path")
    parser.add_argument("--list", help="comma separated substrings to list instead of extracting")
    options = parser.parse_args()

    tok = token(options.repo)
    manifest, _ = manifest_for(options.repo, options.digest, options.arch, tok)
    for layer in reversed(manifest["layers"]):
        request = urllib.request.Request(
            f"https://ghcr.io/v2/{options.repo}/blobs/{layer['digest']}",
            headers={"Authorization": "Bearer " + tok})
        try:
            with urllib.request.urlopen(request, timeout=600) as response:
                with tarfile.open(fileobj=response, mode="r|*") as archive:
                    for member in archive:
                        name = member.name.lstrip("./")
                        if options.list:
                            patterns = [x for x in options.list.split(",") if x]
                            if any(pat in name for pat in patterns):
                                print(name)
                            continue
                        if name != options.path or not member.isfile():
                            continue
                        if member.size > 4 * 1024 * 1024:
                            raise SystemExit("unexpectedly large file")
                        data = archive.extractfile(member).read()
                        out = EVIDENCE / f"{options.name}-{options.path.replace('/', '-')}"
                        out.write_bytes(data)
                        record = {
                            "image": options.repo, "index_digest": options.digest,
                            "platform": f"linux/{options.arch}", "layer_digest": layer["digest"],
                            "path": options.path, "sha256": hashlib.sha256(data).hexdigest(),
                            "size": len(data), "runtime_tested": False,
                        }
                        (EVIDENCE / f"{out.name}.json").write_text(
                            json.dumps(record, indent=2) + "\n", encoding="utf-8")
                        print(json.dumps(record, indent=2))
                        return
        except (tarfile.TarError, OSError) as exc:
            print("skip layer", layer["digest"][:19], str(exc)[:70])
    if options.path:
        raise SystemExit(f"{options.path} not found")


if __name__ == "__main__":
    main()
