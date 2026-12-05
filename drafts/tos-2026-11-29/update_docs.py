#!/usr/bin/env python3
"""Insert the newest submissions into the compliance docs (UTF-8 safe)."""
import pathlib

SUB = pathlib.Path("compliance/SUBMISSIONS.md")
README = pathlib.Path("compliance/README.md")

ROWS = [
    "| linnea-syncthing | x86_64 | 2.1.7 | `d9fd997a-dd97-4daa-837c-088a5aaaed34` | "
    "`17792b22-7910-4eda-bed9-b67f3ae3f16e` | `linnea-syncthing.tar.gz` |",
    "| syncthing-arm | aarch64 | 2.1.7 | `cb4976a1-5f30-483b-855e-98c0c07ca714` | "
    "`0a7147a6-97b3-4d40-9813-8578ff4b0566` | `syncthing-arm.tar.gz` |",
    "| komga | x86_64 | 1.30.2 | `0d523574-1063-4449-99af-ea042368fb18` | "
    "`44c5c1be-8ef5-43a0-9aaa-a861d359cdea` | `komga.tar.gz` |",
    "| komga-arm | aarch64 | 1.30.2 | `a2f43155-fa93-4fca-9201-3607c566fd8b` | "
    "`e20132c9-7424-4c3c-8a95-55f492d4148c` | `komga-arm.tar.gz` |",
]

SUMMARY = (
    "\u5408\u8ba1 **36 \u4e2a\u5728\u5ba1\u7248\u672c**\uff08\u5e73\u53f0\u4fa7 status=0 \u5171 36\uff1a"
    "x86_64 18 / aarch64 18\uff1b\u53e6 11 \u4e2a\u5df2\u64a4\u56de\u8bb0\u5f55\uff09\u3002"
    "\u8986\u76d6 18 \u4e2a\u5e94\u7528\uff1aHomebox\u3001FileCodeBox\u3001LobeChat\u3001Navidrome\u3001"
    "Gitea\u3001File Browser\u3001Uptime Kuma\u3001Vaultwarden\u3001Memos\u3001Actual Budget\u3001"
    "changedetection.io\u3001Linkding\u3001TriliumNext\u3001Syncthing\u3001Komga\u3001AstrBot\u3001"
    "\u9752\u9f99\u9762\u677f\u3001Koishi\u3002"
)

README_ROWS = (
    "| Syncthing 2.1.7 | MPL-2.0\uff1bsyncthing/syncthing | "
    "\u5df2\u63d0\u4ea4\u5ba1\u6838\uff1a`linnea-syncthing` + `syncthing-arm`\uff081000:1000\uff09 | "
    "\u5165\u53e3\u5728\u975e root \u65f6\u76f4\u63a5 exec\u3001\u4e0d chown\uff1b\u540c\u6b65\u7aef\u53e3 22000 \u9700\u6620\u5c04 |\n"
    "| Komga 1.30.2 | MIT\uff1bgotson/komga | "
    "\u5df2\u63d0\u4ea4\u5ba1\u6838\uff1a`komga` + `komga-arm`\uff08\u955c\u50cf\u5185\u542b ubuntu uid 1000\uff09 | "
    "config \u4e0e books \u9700 1000 \u53ef\u5199\uff1b\u626b\u63cf\u5927\u5e93\u8017 CPU |\n"
)


def main():
    text = SUB.read_text(encoding="utf-8")
    lines = text.splitlines()
    if "linnea-syncthing" not in text:
        anchor = next(i for i, l in enumerate(lines) if "linnea-trilium" in l and l.startswith("|"))
        lines[anchor + 2:anchor + 2] = ROWS + [""]
    # refresh the summary line (matched by an ASCII marker)
    for i, line in enumerate(lines):
        if "status=0" in line and line.startswith("\u5408\u8ba1"):
            lines[i] = SUMMARY
            break
    SUB.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    readme = README.read_text(encoding="utf-8")
    if "Syncthing 2.1.7" not in readme:
        marker = "| TriliumNext 0.107.0 |"
        if marker in readme:
            readme = readme.replace(marker, README_ROWS + marker)
            README.write_text(readme, encoding="utf-8", newline="\n")
    print("SUBMISSIONS rows:", sum(1 for l in lines if "syncthing" in l or "komga" in l))
    print("README has syncthing:", "Syncthing 2.1.7" in readme)


if __name__ == "__main__":
    main()
