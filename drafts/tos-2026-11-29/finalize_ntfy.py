#!/usr/bin/env python3
"""Record the ntfy submission and remove local build output."""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
PKG = HERE / "pkg"
SUB = HERE / "compliance/SUBMISSIONS.md"
README = HERE / "compliance/README.md"

README_ROW = (
    "| ntfy 2.38.3 | Apache-2.0 OR GPL-2.0\uff1bbinwiederhier/ntfy | "
    "\u5df2\u63d0\u4ea4\u5ba1\u6838\uff1a`ntfy` + `ntfy-arm`\uff081000:1000\uff09 | "
    "\u4e0a\u6e38\u76d1\u542c 80\uff0c\u672c\u5305\u7528 NTFY_LISTEN_HTTP \u6539 8080\uff1b\u9ed8\u8ba4\u65e0\u8ba4\u8bc1 |\n"
)


def main():
    rows = json.loads((HERE / "ntfy-submission.json").read_text(encoding="utf-8"))
    table = [f"| {r['app_id']} | {r['platform']} | {r['version']} | `{r['app_uuid']}` | "
             f"`{r['version_uuid']}` | `{r['app_id']}.tar.gz` |" for r in rows]

    text = SUB.read_text(encoding="utf-8")
    lines = text.splitlines()
    if "linnea-n8n" in text or "ntfy" not in text:
        pass
    if "| ntfy |" not in text:
        anchor = next((i for i, l in enumerate(lines) if l.startswith("|") and "n8n" in l), None)
        if anchor is not None:
            lines[anchor + 1:anchor + 1] = table
            text = "\n".join(lines) + "\n"
    for i, line in enumerate(lines):
        if line.startswith("\u5408\u8ba1") and "status=0" in line:
            lines[i] = (
                "\u5408\u8ba1 **44 \u4e2a\u5728\u5ba1\u7248\u672c**\uff08x86_64 22 / aarch64 22\uff09\uff0c"
                "\u8986\u76d6 22 \u4e2a\u5e94\u7528\uff1aHomebox\u3001FileCodeBox\u3001LobeChat\u3001Navidrome\u3001"
                "Gitea\u3001File Browser\u3001Uptime Kuma\u3001Vaultwarden\u3001Memos\u3001Actual Budget\u3001"
                "changedetection.io\u3001Linkding\u3001TriliumNext\u3001Syncthing\u3001Komga\u3001Mealie\u3001"
                "n8n\u3001Audiobookshelf\u3001ntfy\u3001AstrBot\u3001\u9752\u9f99\u9762\u677f\u3001Koishi\u3002"
            )
            break
    SUB.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    readme = README.read_text(encoding="utf-8")
    marker = "| TriliumNext 0.107.0 |"
    if "ntfy 2.38.3" not in readme and marker in readme:
        readme = readme.replace(marker, README_ROW + marker)
        README.write_text(readme, encoding="utf-8", newline="\n")

    removed = []
    for name in ("ntfy.tar.gz", "ntfy-arm.tar.gz"):
        path = PKG / name
        if path.is_file():
            path.unlink()
            removed.append(name)
    for directory in sorted(p for p in PKG.iterdir() if p.is_dir()):
        if directory.name in ("ntfy", "ntfy-arm"):
            for item in directory.iterdir():
                item.unlink()
            directory.rmdir()
            removed.append(directory.name + "/")
    print("removed:", removed)
    print("pkg left:", sorted(p.name for p in PKG.iterdir()))


if __name__ == "__main__":
    main()
