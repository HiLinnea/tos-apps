#!/usr/bin/env python3
"""Record the Mealate withdrawal decision and clean local artefacts."""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SUB = HERE / "compliance/SUBMISSIONS.md"
README = HERE / "compliance/README.md"
PKG = HERE / "pkg"

BLOCK = """## 2026-12-20 决策：撤回 Mealie（止损）

Mealie 两个版本全部撤回，不再重提：

| 应用 | 平台 | 最后版本 UUID | 状态 |
| --- | --- | --- | --- |
| linnea-mealie | x86_64 | `a6bee035-21c5-4ca1-b1ee-10f9929476fb` | withdrawn（status=4） |
| mealie-arm | aarch64 | `8a5ed642-449a-483e-9840-0ea23fed794c` | withdrawn（status=4） |

**撤回理由：** 12-16 与 12-20 两次审核都只返回笼统的
"the submission did not pass the mandatory pre-install checks"，没有给出具体失败项；
包自检 28/29 通过，同类 ghcr.io 应用（n8n、Audiobookshelf）均已上架。
在审核方给出可复现的具体失败点之前，不再做盲目的重提尝试。

撤回原因已写入平台评论：说明自检通过、同类包可上架、审核未给具体项，
并明确"只在拿到具体 finding 后再考虑恢复"。

本地规格与证据保留在仓库中，只是不再提交；将来若审核方给出明确原因，
可直接用现有 spec 重新打包提交。
"""


def main():
    text = SUB.read_text(encoding="utf-8")
    if "撤回 Mealie\uff08\u6b62\u635f\uff09" not in text:
        SUB.write_text(text + "\n" + BLOCK, encoding="utf-8", newline="\n")
        print("SUBMISSIONS.md updated")

    readme = README.read_text(encoding="utf-8")
    note = (
        "> **2026-12-20\uff1aMealie \u5df2\u5168\u90e8\u64a4\u56de\uff08\u6b62\u635f\uff09\u3002** "
        "\u4e24\u6b21\u5ba1\u6838\u90fd\u53ea\u8bf4\u201c\u672a\u901a\u8fc7\u5fc5\u88c5\u524d\u68c0\u67e5\u201d\u800c\u65e0\u5177\u4f53\u5931\u8d25\u9879\uff0c"
        "\u4e0d\u518d\u76f2\u76f8\u91cd\u63d0\u3002\u76ee\u524d **6 \u4e2a\u5df2\u4e0a\u67b6**\u3001"
        "**35 \u4e2a\u5728\u5ba1**\uff1b\u4ec5 actual-budget-arm \u4ecd\u5904\u4e8e\u88ab\u6682\u505c\u72b6\u6001\u3002\n\n"
    )
    marker = "> **2026-12-19\uff1aTriliumNext(x86_64) \u5df2\u4e0a\u67b6**"
    if "Mealie \u5df2\u5168\u90e8\u64a4\u56de" not in readme:
        if marker in readme:
            readme = readme.replace(marker, note + marker)
        else:
            readme = note + readme
        README.write_text(readme, encoding="utf-8", newline="\n")
        print("README.md updated")

    removed = []
    for name in ("linnea-mealie.tar.gz", "mealie-arm.tar.gz"):
        path = PKG / name
        if path.is_file():
            path.unlink(); removed.append(name)
    for directory in sorted(p for p in PKG.iterdir() if p.is_dir()):
        if directory.name in ("linnea-mealie", "mealie-arm"):
            for item in directory.iterdir():
                item.unlink()
            directory.rmdir(); removed.append(directory.name + "/")
    print("removed:", removed)


if __name__ == "__main__":
    main()
