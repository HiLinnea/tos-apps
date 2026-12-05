#!/usr/bin/env python3
"""Sync local spec ids with the app ids the platform actually granted."""
import json
import pathlib

ROOT = pathlib.Path("apps")
RENAMES = {"n8n": "linnea-n8n", "audiobookshelf": "linnea-audiobookshelf"}


def main():
    for old_id, new_id in RENAMES.items():
        src = ROOT / f"{old_id}.json"
        dst = ROOT / f"{new_id}.json"
        if not src.exists():
            print("skip (already renamed):", old_id)
            continue
        spec = json.loads(src.read_text(encoding="utf-8"))
        spec["id"] = new_id
        dst.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n",
                       encoding="utf-8", newline="\n")
        src.unlink()
        print(f"{old_id} -> {new_id}")


if __name__ == "__main__":
    main()
