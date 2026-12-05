#!/usr/bin/env python3
"""Report lang values containing characters the platform treats as comment starts.

Evidence: every version whose release note contained ';' was stored truncated at
that semicolon (audiobookshelf, n8n, komga, syncthing, filecodebox, lobechat),
while notes without ';' were stored in full (mealie, trilium).
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent / "apps"
FIELDS = ("descript", "release_note", "important")
RISKY = (";", "#")


def main():
    affected = []
    total = 0
    for path in sorted(ROOT.glob("*.json")):
        if path.name.startswith("_"):
            continue
        total += 1
        spec = json.loads(path.read_text(encoding="utf-8"))
        hits = []
        for field in FIELDS:
            value = spec.get(field)
            if isinstance(value, dict):
                for lang, text in value.items():
                    for ch in RISKY:
                        if isinstance(text, str) and ch in text:
                            hits.append(f"{field}[{lang}] '{ch}'")
            elif isinstance(value, str):
                for ch in RISKY:
                    if ch in value:
                        hits.append(f"{field} '{ch}'")
        if hits:
            affected.append((spec.get("id"), hits))

    for app_id, hits in affected:
        print(f"{app_id:26} {', '.join(sorted(set(hits)))}")
    print(f"\n{len(affected)} of {total} specs contain a character that truncates the lang value")


if __name__ == "__main__":
    main()
