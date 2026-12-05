#!/usr/bin/env python3
"""Rebuild every in-review package with the fixed lang sanitiser and resubmit.

Needed because the platform truncated any lang value at an ASCII ';', so the
long `important` warning text of almost every submitted package is cut short.
Steps per version: rebuild -> upload (hash-compared) -> withdraw -> submit ->
confirm. Results are printed and written to resubmit-report.json.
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
REPO = "HiLinnea/tos-apps"
TAG = "tos-2026-11-29"
BASE_URL = f"https://github.com/{REPO}/releases/download/{TAG}"


def in_review(call):
    rows = []
    for app in call("GET", "/v1/apps", query={"kind": "docker"}) or []:
        for version in call("GET", f"/v1/apps/{app['id']}/versions") or []:
            if version.get("status") != 0:
                continue
            rows.append({
                "app_id": app["app_id"],
                "app_uuid": app["id"],
                "version": version["version"],
                "version_uuid": version["id"],
                "hash": (version.get("hash") or "").lower(),
            })
    return rows


def github():
    token = (Path.home() / ".workbuddy/gh_token").read_text(encoding="utf-8").strip()

    def api(method, path, raw=None, ctype="application/json"):
        import urllib.request
        url = path if path.startswith("https://") else "https://api.github.com" + path
        request = urllib.request.Request(url, data=raw, method=method, headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": ctype,
        })
        with urllib.request.urlopen(request, timeout=120) as response:
            payload = response.read()
        return json.loads(payload) if payload else None

    return api


def main():
    base, token = tdp.load_cfg()

    def call(method, path, query=None, body=None):
        return tdp.request(method, path, base, token, body=body, query=query)

    api = github()
    release = api("GET", f"/repos/{REPO}/releases/tags/{TAG}")
    assets = {a["name"]: a for a in release.get("assets", [])}

    rows = in_review(call)
    print(f"{len(rows)} versions to refresh\n")
    report = []
    for row in rows:
        app_id = row["app_id"]
        spec_path = HERE / "apps" / f"{app_id}.json"
        if not spec_path.is_file():
            print(f"{app_id:26} SKIP (no spec)")
            report.append({**row, "result": "no-spec"})
            continue
        if not build_app.build_one(str(spec_path)):
            print(f"{app_id:26} SKIP (build failed)")
            report.append({**row, "result": "build-failed"})
            continue
        archive = PKG / f"{app_id}.tar.gz"
        data = archive.read_bytes()
        local_sha = hashlib.sha256(data).hexdigest()

        asset = assets.get(archive.name)
        if asset is None:
            asset = api("POST", f"https://uploads.github.com/repos/{REPO}/releases/{release['id']}"
                                f"/assets?name={archive.name}", raw=data, ctype="application/gzip")
            print(f"{app_id:26} asset created")
        else:
            remote = (asset.get("digest") or "").replace("sha256:", "")
            if remote != local_sha:
                api("DELETE", f"/repos/{REPO}/releases/assets/{asset['id']}")
                asset = api("POST", f"https://uploads.github.com/repos/{REPO}/releases/{release['id']}"
                                    f"/assets?name={archive.name}", raw=data, ctype="application/gzip")
                print(f"{app_id:26} asset replaced")

        try:
            call("POST", f"/v1/apps/{row['app_uuid']}/versions/{row['version_uuid']}/withdraw",
                 body={"comments": "Lang values were truncated at ';' by the platform parser; "
                                   "re-submitting rebuilt package with sanitised text."})
        except SystemExit:
            print(f"{app_id:26} withdraw failed")

        start = call("POST", f"/v1/apps/{row['app_uuid']}/versions",
                     body={"tag": row["version"],
                           "browser_download_url": f"{BASE_URL}/{archive.name}"})
        task_id = start.get("task_id")
        status = tdp.watch(row["app_uuid"], task_id, call, 2.0)
        if status.get("all_status") != 2:
            print(f"{app_id:26} validation failed")
            report.append({**row, "result": "validation-failed"})
            continue
        confirmed = call("POST", f"/v1/apps/{row['app_uuid']}/versions/tasks/{task_id}/confirm")
        print(f"{app_id:26} OK -> {confirmed.get('id')} hash={str(confirmed.get('hash'))[:16]}")
        report.append({**row, "result": "resubmitted",
                       "new_version_uuid": confirmed.get("id"),
                       "new_hash": confirmed.get("hash")})

        for item in list(PKG.glob(f"{app_id}*")):
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                for f in item.iterdir():
                    f.unlink()
                item.rmdir()

    (HERE / "resubmit-report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    done = sum(1 for r in report if r.get("result") == "resubmitted")
    print(f"\nresubmitted {done}/{len(rows)}")


if __name__ == "__main__":
    main()
