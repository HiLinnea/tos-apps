#!/usr/bin/env python3
"""Record the Mealie submission and clean the local build artefacts."""
import json
import pathlib

PKG = pathlib.Path("pkg")
SUB = pathlib.Path("compliance/SUBMISSIONS.md")
README = pathlib.Path("compliance/README.md")

ROWS = [
    "| linnea-mealie | x86_64 | 3.32.0 | `87144257-8c13-4d4f-b9f9-328f9d4a65ee` | "
    "`19c91da0-9721-4829-8866-ab412327f498` | `linnea-mealie.tar.gz` |",
    "| mealie-arm | aarch64 | 3.32.0 | `9ba2bf0e-ceda-4b96-ae6b-68c88de5fceb` | "
    "`e507bd20-6b57-478a-bafb-37b8e60fa8aa` | `mealie-arm.tar.gz` |",
]

README_ROW = (
    "| Mealie 3.32.0 | AGPL-3.0\uff1bmealie-recipes/mealie\uff08ghcr.io\uff09 | "
    "\u5df2\u63d0\u4ea4\u5ba1\u6838\uff1a`linnea-mealie` + `mealie-arm`\uff081000:1000\uff09 | "
    "\u955c\u50cf\u539f\u672c root+911\uff0c\u672c\u5305\u76f4\u63a5\u4ee5 1000 \u8fd0\u884c\uff1b`/app/data` \u9700 1000 \u53ef\u5199\uff1b"
    "\u5c5e\u672a\u5b9e\u6d4b\u914d\u7f6e |\n"
)


def main():
    text = SUB.read_text(encoding="utf-8")
    lines = text.splitlines()
    if "linnea-mealie" not in text:
        anchor = next(i for i, l in enumerate(lines) if "komga-arm" in l and l.startswith("|"))
        lines[anchor + 1:anchor + 1] = ROWS
        text = "\n".join(lines) + "\n"
        SUB.write_text(text, encoding="utf-8", newline="\n")
    for i, line in enumerate(lines):
        if line.startswith("\u5408\u8ba1") and "status=0" in line:
            lines[i] = (
                "\u5408\u8ba1 **38 \u4e2a\u5728\u5ba1\u7248\u672c**\uff08x86_64 19 / aarch64 19\uff09\uff0c"
                "\u8986\u76d6 19 \u4e2a\u5e94\u7528\uff1aHomebox\u3001FileCodeBox\u3001LobeChat\u3001Navidrome\u3001"
                "Gitea\u3001File Browser\u3001Uptime Kuma\u3001Vaultwarden\u3001Memos\u3001Actual Budget\u3001"
                "changedetection.io\u3001Linkding\u3001TriliumNext\u3001Syncthing\u3001Komga\u3001Mealie\u3001"
                "AstrBot\u3001\u9752\u9f99\u9762\u677f\u3001Koishi\u3002"
            )
            break
    SUB.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    readme = README.read_text(encoding="utf-8")
    marker = "| TriliumNext 0.107.0 |"
    if "Mealie 3.32.0" not in readme and marker in readme:
        readme = readme.replace(marker, README_ROW + marker)
        README.write_text(readme, encoding="utf-8", newline="\n")

    removed = []
    for name in ("mealie.tar.gz", "mealie-arm.tar.gz", "linnea-mealie.tar.gz"):
        p = PKG / name
        if p.is_file():
            p.unlink()
            removed.append(name)
    for d in sorted(x for x in PKG.iterdir() if x.is_dir()):
        if d.name in ("mealie", "mealie-arm", "linnea-mealie"):
            for f in d.iterdir():
                f.unlink()
            d.rmdir()
            removed.append(d.name + "/")
    print("removed:", removed)
    print("pkg left:", sorted(x.name for x in PKG.iterdir()))


if __name__ == "__main__":
    main()
