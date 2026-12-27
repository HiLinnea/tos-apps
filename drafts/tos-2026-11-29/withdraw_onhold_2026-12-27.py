#!/usr/bin/env python3
"""Withdraw the 8 on-hold versions plus the two reviewing ARM counterparts of P3-blocked apps."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / ".tdp"))
import tdp  # noqa: E402

TARGETS = [
    ("actual-budget", "73dd7cb2-1e82-4abb-af59-696d599036ec", "P3 duplicate display name; stop-loss withdrawal per owner decision."),
    ("actual-budget-arm", "65ac3c5f-fbbe-4e39-8544-017372e60c33", "Repeated start/install failure without actionable logs; stop-loss withdrawal per owner decision."),
    ("filebrowser", "55f5c4eb-d474-4ece-945f-5590c9a3206c", "P3 duplicate display name; stop-loss withdrawal per owner decision."),
    ("filecodebox", "bc8840ec-5ac7-4da8-bd0c-47e9997a8281", "P3 duplicate display name + 115 high/critical CVEs; stop-loss withdrawal per owner decision."),
    ("ntfy", "c551676f-913a-4a28-9f99-ce5902e7546a", "P3 duplicate display name (5 existing) + container not starting; stop-loss withdrawal per owner decision."),
    ("qinglong", "fa6b57a1-ddd7-4ed9-bc51-3b2fd18e7e27", "Service fails to start (F2) with no actionable logs; stop-loss withdrawal per owner decision."),
    ("qinglong-arm", "04a0a009-cc72-46b8-bd45-4814cf28b8f5", "Service fails to start / compliance findings; stop-loss withdrawal per owner decision."),
    ("trilium-arm", "82188887-0756-4b65-a912-76557a7c3233", "Online installation failure without logs; x86 build already listed; stop-loss withdrawal per owner decision."),
    ("ntfy-arm", "983fbff2-0993-4a00-8bff-9c4f0c2a0b24", "Withdrawn with the P3-blocked ntfy pair; same duplicate-name limitation applies."),
    ("filebrowser-arm", "8f3774b1-5957-48d9-9d16-7bb6df97f6b6", "Withdrawn with the P3-blocked File Browser pair; same duplicate-name limitation applies."),
]


def main():
    base, token = tdp.load_cfg()
    def call(method, path, body=None):
        return tdp.request(method, path, base, token, body=body)
    apps = call("GET", "/v1/apps", query={"kind": "docker"}) if False else None
    # find app uuids by scanning all apps and versions
    all_apps = tdp.request("GET", "/v1/apps", base, token, query={"kind": "docker"}) or []
    app_by_id = {a.get("app_id"): a for a in all_apps}
    done = []
    for app_id, version_uuid, comment in TARGETS:
        app = app_by_id.get(app_id)
        if not app:
            print("MISSING app", app_id); continue
        try:
            r = call("POST", f"/v1/apps/{app['id']}/versions/{version_uuid}/withdraw",
                     {"comments": comment})
            print(f"OK {app_id} -> {r}")
            done.append(app_id)
        except SystemExit:
            print(f"FAIL {app_id}")
    print("withdrawn", len(done), "of", len(TARGETS))
    (pathlib.Path(__file__).resolve().parent / "withdrawal-2026-12-27.json").write_text(
        __import__("json").dumps(done, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
