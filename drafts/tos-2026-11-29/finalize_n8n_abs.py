#!/usr/bin/env python3
"""Record n8n / Audiobookshelf submissions, refresh counts, clean local builds."""
import pathlib

PKG = pathlib.Path("pkg")
SUB = pathlib.Path("compliance/SUBMISSIONS.md")
README = pathlib.Path("compliance/README.md")

ROWS = [
    "| linnea-n8n | x86_64 | 1.111.0 | `b917975b-18e2-486d-8d88-69253eb9f859` | "
    "`c74c5bcc-8fe8-4e2e-9836-181fc8547aa2` | `linnea-n8n.tar.gz` |",
    "| n8n-arm | aarch64 | 1.111.0 | `b1bb5c08-e734-4319-b3ba-47334db94938` | `c0879a93-745c-4fc6-a663-080d2426e903` | `n8n-arm.tar.gz` |",
    "| linnea-audiobookshelf | x86_64 | 2.38.0 | `e77db020-dbbd-41d3-a03c-c179947af00e` | "
    "`4418b61b-f60e-468c-a0b5-da6ca0c1536e` | `linnea-audiobookshelf.tar.gz` |",
    "| audiobookshelf-arm | aarch64 | 2.38.0 | `a1f4efeb-4802-45f3-a4f5-83e5895c5733` | "
    "`1da9123a-994b-46a7-aef3-06913be50d60` | `audiobookshelf-arm.tar.gz` |",
]

README_ROWS = (
    "| n8n 1.111.0 | Sustainable Use License 1.0\uff1bn8n-io/n8n\uff08ghcr.io\uff09 | "
    "\u5df2\u63d0\u4ea4\u5ba1\u6838\uff1a`linnea-n8n` + `n8n-arm`\uff08\u955c\u50cf\u672c\u8eab\u5373 node/1000\uff09 | "
    "\u975e OSI \u8bb8\u53ef\uff0c\u5df2\u5982\u5b9e\u62ab\u9732\uff1b\u5de5\u4f5c\u6d41\u53ef\u6267\u884c\u4ee3\u7801\uff0c\u9700\u4fe1\u4efb\u6765\u6e90 |\n"
    "| Audiobookshelf 2.38.0 | GPL-3.0\uff1badvplyr/audiobookshelf\uff08ghcr.io\uff09 | "
    "\u5df2\u63d0\u4ea4\u5ba1\u6838\uff1a`linnea-audiobookshelf` + `audiobookshelf-arm`\uff081000:1000\uff09 | "
    "\u4e0a\u6e38\u9ed8\u8ba4\u76d1\u542c 80\uff0c\u672c\u5305\u7528 PORT=13378 \u6539\u9ad8\u7aef\u53e3 |\n"
)


def main():
    text = SUB.read_text(encoding="utf-8")
    lines = text.splitlines()
    if "linnea-n8n" not in text:
        anchor = next(i for i, l in enumerate(lines) if "mealie-arm" in l and l.startswith("|"))
        lines[anchor + 1:anchor + 1] = ROWS
    for i, line in enumerate(lines):
        if line.startswith("\u5408\u8ba1") and "status=0" in line:
            lines[i] = (
                "\u5408\u8ba1 **42 \u4e2a\u5728\u5ba1\u7248\u672c**\uff08x86_64 21 / aarch64 21\uff09\uff0c"
                "\u8986\u76d6 21 \u4e2a\u5e94\u7528\uff1aHomebox\u3001FileCodeBox\u3001LobeChat\u3001Navidrome\u3001"
                "Gitea\u3001File Browser\u3001Uptime Kuma\u3001Vaultwarden\u3001Memos\u3001Actual Budget\u3001"
                "changedetection.io\u3001Linkding\u3001TriliumNext\u3001Syncthing\u3001Komga\u3001Mealie\u3001"
                "n8n\u3001Audiobookshelf\u3001AstrBot\u3001\u9752\u9f99\u9762\u677f\u3001Koishi\u3002"
            )
            break
    SUB.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    readme = README.read_text(encoding="utf-8")
    marker = "| TriliumNext 0.107.0 |"
    if "n8n 1.111.0" not in readme and marker in readme:
        readme = readme.replace(marker, README_ROWS + marker)
        README.write_text(readme, encoding="utf-8", newline="\n")

    removed = []
    for name in ("n8n.tar.gz", "n8n-arm.tar.gz", "linnea-n8n.tar.gz",
                 "audiobookshelf.tar.gz", "audiobookshelf-arm.tar.gz", "linnea-audiobookshelf.tar.gz"):
        p = PKG / name
        if p.is_file():
            p.unlink()
            removed.append(name)
    for d in sorted(x for x in PKG.iterdir() if x.is_dir()):
        if d.name in ("n8n", "n8n-arm", "linnea-n8n", "audiobookshelf", "audiobookshelf-arm",
                      "linnea-audiobookshelf"):
            for f in d.iterdir():
                f.unlink()
            d.rmdir()
            removed.append(d.name + "/")
    print("removed:", removed)
    print("pkg left:", sorted(x.name for x in PKG.iterdir()))


if __name__ == "__main__":
    main()
