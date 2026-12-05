#!/usr/bin/env python3
"""Register and submit the ntfy app pair, then record and clean up."""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / ".tdp"))

import tdp  # noqa: E402

REPO = "https://github.com/HiLinnea/tos-apps"
BASE_URL = f"{REPO}/releases/download/tos-2026-11-29"
WANTED = [
    ("ntfy", "x86_64", ["ntfy", "linnea-ntfy"], "2.38.3", "ntfy.tar.gz"),
    ("ntfy-arm", "aarch64", ["ntfy-arm", "linnea-ntfy-arm"], "2.38.3", "ntfy-arm.tar.gz"),
]


def main():
    base, token = tdp.load_cfg()

    def call(method, path, query=None, body=None):
        return tdp.request(method, path, base, token, body=body, query=query)

    existing = {(a.get("app_id"), a.get("platform")): a
                for a in (call("GET", "/v1/apps", query={"kind": "docker"}) or [])}
    results = []
    for logical, platform, candidates, version, asset in WANTED:
        found = next((existing[(c, platform)] for c in candidates if (c, platform) in existing), None)
        if found:
            app = found
            print(f"{logical}: exists as {app['app_id']}")
        else:
            app = None
            for candidate in candidates:
                try:
                    app = call("POST", "/v1/apps", body={"app_id": candidate, "kind": "docker",
                                                         "platform": platform, "repo": REPO})
                    print(f"{logical}: created {app['app_id']}")
                    break
                except SystemExit:
                    print(f"{logical}: {candidate} occupied")
            if app is None:
                print(f"{logical}: FAILED to register")
                continue
        versions = call("GET", f"/v1/apps/{app['id']}/versions") or []
        if any(str(v.get("version")) == version and v.get("status") in (0, 1, 2) for v in versions):
            print(f"{logical}: v{version} already in review, skipping")
            continue
        start = call("POST", f"/v1/apps/{app['id']}/versions",
                     body={"tag": version, "browser_download_url": f"{BASE_URL}/{asset}"})
        task_id = start.get("task_id")
        status = tdp.watch(app["id"], task_id, call, 2.0)
        if status.get("all_status") != 2:
            print(f"{logical}: validation failed")
            continue
        confirmed = call("POST", f"/v1/apps/{app['id']}/versions/tasks/{task_id}/confirm")
        print(f"{logical}: OK version={confirmed.get('version')} uuid={confirmed.get('id')} "
              f"hash={str(confirmed.get('hash'))[:16]}")
        results.append({"app_id": app["app_id"], "app_uuid": app["id"], "platform": platform,
                        "version": version, "version_uuid": confirmed.get("id"),
                        "hash": confirmed.get("hash")})
    (HERE / "ntfy-submission.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"submitted {len(results)}")


if __name__ == "__main__":
    main()
