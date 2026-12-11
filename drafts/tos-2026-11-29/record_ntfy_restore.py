#!/usr/bin/env python3
"""Record that ntfy is back in review instead of delisted, then clean up."""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SUB = HERE / "compliance/SUBMISSIONS.md"
PKG = HERE / "pkg"

SECTION = """## 2026-12-11 更正：ntfy 恢复提交（不撤回）

先前按下架处理，随后改为**保留并恢复**。撤回只是状态流转，重新提交同一份修复后的包即可
回到审核队列，无需改动 App ID。

| 应用 | 显示名 | 在审版本 UUID | hash（前 16） |
| --- | --- | --- | --- |
| ntfy | `ntfy (Linnea)` | `c551676f-913a-4a28-9f99-ce5902e7546a` | `0e1bb8c0c7738146` |
| ntfy-arm | `ntfy ARM (Linnea)` | `983fbff2-0993-4a00-8bff-9c4f0c2a0b24` | `1417626a453d8628` |

恢复后的版本已包含 2026-12-08 报告要求的全部整改：

- `NTFY_BASE_URL=http://${ip}:15853`（修复 F2 启动失败）；
- 显示名与平台上 4 个 "ntfy" 区分开，规避 P3 同名上限；
- 描述与说明明确仅限可信局域网，并给出反向代理 + `NTFY_AUTH_FILE` / `deny-all` 指引（S6）；
- 应用说明附隐私政策与第三方接口披露链接（C3/C4/C7/C8）。

历史记录保留：两个应用各有两条 status=4 的撤回记录，属于状态流转，不计入"连续拒绝"。
"""


def main():
    text = SUB.read_text(encoding="utf-8")
    marker = "## 2026-12-11 \u51b3\u7b56\uff1a\u91cd\u590d\u5e94\u7528\u76f4\u63a5\u4e0b\u67b6\uff08ntfy\uff09"
    if "ntfy \u6062\u590d\u63d0\u4ea4" not in text:
        if marker in text:
            text = text.replace(marker, SECTION + "\n" + marker)
        else:
            text = text + "\n" + SECTION
        SUB.write_text(text, encoding="utf-8", newline="\n")
        print("SUBMISSIONS.md updated")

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


if __name__ == "__main__":
    main()
