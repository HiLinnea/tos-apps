#!/usr/bin/env python3
"""Record the delisting of ntfy and the 'do not duplicate existing apps' rule."""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SUB = HERE / "compliance/SUBMISSIONS.md"
README = HERE / "compliance/README.md"

SECTION = """## 2026-12-11 决策：重复应用直接下架（ntfy）

审核报告指出平台上已有 4 个名为 "ntfy" 的应用（同类名字上限 2 个）。产品决策：
**不做改名竞争，直接下架本开发者的 ntfy 版本。**

| 应用 | 处置 | 版本状态 |
| --- | --- | --- |
| ntfy | 撤回在审版本 | status=4（两条记录均为撤回） |
| ntfy-arm | 撤回在审版本 | status=4（两条记录均为撤回） |

应用条目本身保留（未删除），以便将来上游出现独占功能时复用；如需彻底删除可另行执行
`delete-app`，该操作不可撤销。

**由此确立的提交原则：** 平台上已有他人提交的同一应用时，不再重复提交；发现重复即撤回，
不为绕开同名限制而改名竞争。

平台没有公开的应用目录接口（`GET /v1/apps` 只返回本开发者的应用），因此重复只能通过两种
途径发现：审核报告中的 P3 条目，或用户在 App Center 中直接看到的已有条目。
"""


def main():
    text = SUB.read_text(encoding="utf-8")
    if "2026-12-11 \u51b3\u7b56\uff1a\u91cd\u590d\u5e94\u7528\u76f4\u63a5\u4e0b\u67b6" not in text:
        SUB.write_text(text + "\n" + SECTION, encoding="utf-8", newline="\n")
        print("SUBMISSIONS.md updated")

    readme = README.read_text(encoding="utf-8")
    note = (
        "> **2026-12-11\uff1antfy \u5df2\u4e3b\u52a8\u4e0b\u67b6\u3002** \u5e73\u53f0\u4e0a\u5df2\u6709 4 \u4e2a\u540c\u540d "
        "\"ntfy\"\uff08\u4e0a\u9650 2\uff09\uff0c\u6309\u4ea7\u54c1\u51b3\u7b56\u4e0d\u505a\u6539\u540d\u7ade\u4e89\u3002"
        "\u540c\u65f6\u786e\u7acb\u539f\u5219\uff1a**\u4ed6\u4eba\u5df2\u63d0\u4ea4\u7684\u540c\u4e00\u5e94\u7528\u4e0d\u518d\u91cd\u590d\u63d0\u4ea4**\u3002\n\n"
    )
    marker = "## 2026-12-08 \u9996\u6279\u5ba1\u6838\u7ed3\u679c\u4e0e\u6574\u6539"
    if "ntfy \u5df2\u4e3b\u52a8\u4e0b\u67b6" not in readme and marker in readme:
        readme = readme.replace(marker, note + marker)
        README.write_text(readme, encoding="utf-8", newline="\n")
        print("README.md updated")


if __name__ == "__main__":
    main()
