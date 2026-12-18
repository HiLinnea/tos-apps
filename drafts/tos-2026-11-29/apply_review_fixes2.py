#!/usr/bin/env python3
"""Apply the 2026-12-15..18 review findings to the affected specs."""
import json
import pathlib

ROOT = pathlib.Path("apps")

RENAMES = {
    "actual-budget": "Actual Budget (Linnea)",
    "actual-budget-arm": "Actual Budget ARM (Linnea)",
    "filebrowser": "File Browser (Linnea)",
    "filebrowser-arm": "File Browser ARM (Linnea)",
}


def main():
    for app_id, display in RENAMES.items():
        path = ROOT / f"{app_id}.json"
        spec = json.loads(path.read_text(encoding="utf-8"))
        print(f"{app_id}: {spec['name']!r} -> {display!r}")
        spec["name"] = display
        path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8", newline="\n")

    # Komga x86_64 was suspended because the console could not be opened after install,
    # while the identical aarch64 package passed. Give the JVM a longer grace period.
    komga_path = ROOT / "komga.json"
    komga = json.loads(komga_path.read_text(encoding="utf-8"))
    komga["start_period"] = "300s"
    komga_path.write_text(json.dumps(komga, indent=2, ensure_ascii=False) + "\n",
                          encoding="utf-8", newline="\n")
    print("komga start_period -> 300s")

    mealie_path = ROOT / "linnea-mealie.json"
    mealie = json.loads(mealie_path.read_text(encoding="utf-8"))
    mealie["start_period"] = "240s"
    mealie_path.write_text(json.dumps(mealie, indent=2, ensure_ascii=False) + "\n",
                           encoding="utf-8", newline="\n")
    print("linnea-mealie start_period -> 240s")


if __name__ == "__main__":
    main()
