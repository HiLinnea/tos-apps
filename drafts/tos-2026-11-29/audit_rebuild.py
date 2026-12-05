#!/usr/bin/env python3
"""Audit that every version under review can be rebuilt byte-identically.

For each app/version the platform reports (status 0 = in review), rebuild the
package from its spec and compare SHA-256 with the hash the platform recorded at
confirmation time. A match proves three things at once:

  * the build is reproducible (same inputs -> same archive),
  * the submitted artifact corresponds to the spec currently in this repo,
  * the file the reviewers hold equals what `build_app.py` produces today.

Local artefacts are removed afterwards. Read-only against the platform.
"""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / ".tdp"))

import build_app  # noqa: E402
import tdp  # noqa: E402

PKG = HERE / "pkg"


def platform_versions():
    base, token = tdp.load_cfg()

    def call(method, path, query=None):
        return tdp.request(method, path, base, token, query=query)

    apps = call("GET", "/v1/apps", query={"kind": "docker"}) or []
    rows = []
    for app in apps:
        for version in call("GET", f"/v1/apps/{app['id']}/versions") or []:
            if version.get("status") != 0:
                continue
            rows.append({
                "app_id": app.get("app_id"),
                "platform": app.get("platform"),
                "version": version.get("version"),
                "hash": (version.get("hash") or "").lower(),
            })
    return rows


def rebuild_hash(app_id: str):
    spec_path = HERE / "apps" / f"{app_id}.json"
    if not spec_path.is_file():
        return None, "spec file missing"
    if not build_app.build_one(str(spec_path)):
        return None, "builder reported FAIL"
    archive = PKG / f"{app_id}.tar.gz"
    if not archive.is_file():
        return None, "archive not produced"
    return hashlib.sha256(archive.read_bytes()).hexdigest(), None


def cleanup(app_id: str):
    archive = PKG / f"{app_id}.tar.gz"
    if archive.is_file():
        archive.unlink()
    directory = PKG / app_id
    if directory.is_dir():
        for item in directory.iterdir():
            item.unlink()
        directory.rmdir()


def main():
    rows = platform_versions()
    print(f"{len(rows)} versions under review\n")
    ok = mismatch = skipped = 0
    problems = []
    for row in rows:
        app_id = row["app_id"]
        digest, error = rebuild_hash(app_id)
        cleanup(app_id)
        if digest is None:
            skipped += 1
            problems.append((app_id, error))
            continue
        if digest == row["hash"]:
            ok += 1
        else:
            mismatch += 1
            problems.append((app_id, f"platform {row['hash'][:16]} != rebuild {digest[:16]}"))
    print(f"identical rebuilds : {ok}")
    print(f"different          : {mismatch}")
    print(f"skipped            : {skipped}")
    if problems:
        print("\nneeds attention:")
        for app_id, reason in problems:
            print(f"  {app_id:26} {reason}")
    return 0 if mismatch == 0 and skipped == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
