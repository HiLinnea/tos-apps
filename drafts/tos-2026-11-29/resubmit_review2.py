#!/usr/bin/env python3
"""Upload rebuilt packages and resubmit the six versions flagged in December 15-18 reviews."""
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / ".tdp"))

import build_app  # noqa: E402
import tdp  # noqa: E402

REPO = "HiLinnea/tos-apps"
BASE_URL = f"https://github.com/{REPO}/releases/download/tos-2026-11-29"
TARGETS = ["actual-budget", "actual-budget-arm", "filebrowser", "filebrowser-arm",
           "komga", "linnea-mealie"]

COMMENTS = {
    "actual-budget": "Display name changed to 'Actual Budget (Linnea)' to resolve P3 duplicate-name block.",
    "actual-budget-arm": "Display name changed to 'Actual Budget ARM (Linnea)' to avoid the same P3 block.",
    "filebrowser": "Display name changed to 'File Browser (Linnea)' to resolve P3 duplicate-name block.",
    "filebrowser-arm": "Display name changed to 'File Browser ARM (Linnea)' to avoid the same P3 block.",
    "komga": "Longer start grace period (300s) after the x86_64 console was reported unreachable; the aarch64 build of the same package passed.",
    "linnea-mealie": "Resubmitted with a longer start grace period (240s) after the pre-install check suspension.",
}


def gh():
    token = (Path.home() / ".workbuddy/gh_token").read_text(encoding="utf-8").strip()

    def api(method, path, raw=None, ctype="application/json"):
        url = path if path.startswith("https://") else "https://api.github.com" + path
        request = urllib.request.Request(url, data=raw, method=method, headers={
            "Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "Content-Type": ctype})
        with urllib.request.urlopen(request, timeout=180) as response:
            payload = response.read()
        return json.loads(payload) if payload else None
    return api


def main():
    base, token = tdp.load_cfg()

    def call(method, path, query=None, body=None):
        return tdp.request(method, path, base, token, body=body, query=query)

    api = gh()
    release = api("GET", f"/repos/{REPO}/releases/tags/tos-2026-11-29")
    assets = {a["name"]: a for a in release.get("assets", [])}
    apps = {(a.get("app_id"), a.get("platform")): a
            for a in (call("GET", "/v1/apps", query={"kind": "docker"}) or [])}

    results = []
    for app_id in TARGETS:
        spec_path = HERE / "apps" / f"{app_id}.json"
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        if not build_app.build_one(str(spec_path)):
            print(app_id, "build failed"); continue
        archive = HERE / "pkg" / f"{app_id}.tar.gz"
        data = archive.read_bytes()
        local = hashlib.sha256(data).hexdigest()
        asset = assets.get(archive.name)
        if asset is None or (asset.get("digest") or "").replace("sha256:", "") != local:
            if asset:
                api("DELETE", f"/repos/{REPO}/releases/assets/{asset['id']}")
            api("POST", f"https://uploads.github.com/repos/{REPO}/releases/{release['id']}"
                        f"/assets?name={archive.name}", raw=data, ctype="application/gzip")
            print(app_id, "asset uploaded")

        app = apps.get((app_id, spec["platform"]))
        if app is None:
            print(app_id, "no registered app"); continue
        # withdraw any version of the same number still active/suspended
        for version in call("GET", f"/v1/apps/{app['id']}/versions") or []:
            if str(version.get("version")) == str(spec["version"]) and version.get("status") in (0, 1, 2, 5, 8):
                try:
                    call("POST", f"/v1/apps/{app['id']}/versions/{version['id']}/withdraw",
                         body={"comments": COMMENTS.get(app_id, "Resubmitting corrected package.")})
                    print(app_id, "withdrew status", version.get("status"))
                except SystemExit:
                    print(app_id, "withdraw failed status", version.get("status"))
        start = call("POST", f"/v1/apps/{app['id']}/versions",
                     body={"tag": spec["version"], "browser_download_url": f"{BASE_URL}/{archive.name}"})
        task = start.get("task_id")
        status = tdp.watch(app["id"], task, call, 2.0)
        if status.get("all_status") != 2:
            print(app_id, "validation failed"); continue
        confirmed = call("POST", f"/v1/apps/{app['id']}/versions/tasks/{task}/confirm")
        print(app_id, "resubmitted uuid=", confirmed.get("id"), "hash=", str(confirmed.get("hash"))[:16])
        results.append({"app_id": app_id, "version_uuid": confirmed.get("id"), "hash": confirmed.get("hash")})
    (HERE / "review-fix2-submissions.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print("done:", len(results))


if __name__ == "__main__":
    main()
