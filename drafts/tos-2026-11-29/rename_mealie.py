#!/usr/bin/env python3
"""Rename the Mealie x86_64 spec to the app id the platform actually granted."""
import json
import pathlib

ROOT = pathlib.Path("apps")
src = ROOT / "mealie.json"
dst = ROOT / "linnea-mealie.json"

spec = json.loads(src.read_text(encoding="utf-8"))
spec["id"] = "linnea-mealie"
dst.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
src.unlink()

for name, old, new in (
    ("../.tdp/submit.py", "('mealie', 'x86_64', '3.32.0', 'mealie.tar.gz')",
     "('linnea-mealie', 'x86_64', '3.32.0', 'mealie.tar.gz')"),
):
    path = pathlib.Path(name)
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")
print("renamed to", dst.name)
