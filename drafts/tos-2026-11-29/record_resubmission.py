#!/usr/bin/env python3
"""Record the 2026-12-05 full resubmission and refresh the docs."""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SUB = HERE / "compliance/SUBMISSIONS.md"
README = HERE / "compliance/README.md"

SECTION_TITLE = "## 2026-12-05 \u5168\u91cf\u91cd\u63d0\uff1a\u4fee\u590d\u8bed\u8a00\u6587\u4ef6\u88ab\u622a\u65ad"


def main():
    report = json.loads((HERE / "resubmit-report.json").read_text(encoding="utf-8"))
    rows = [r for r in report if r.get("result") == "resubmitted"]
    lines = [
        SECTION_TITLE,
        "",
        "\u5ba1\u8ba1\u65b9\u6cd5\uff1a\u9010\u4e2a\u7528\u5f53\u524d\u89c4\u683c\u91cd\u5efa\u5305\uff0c\u4e0e\u5e73\u53f0\u5728\u786e\u8ba4\u65f6\u8bb0\u5f55\u7684 `hash` \u5bf9\u6bd4\u3002",
        "\u9996\u8f6e 42 \u4e2a\u7248\u672c\u4e2d 35 \u4e2a\u5b8c\u5168\u4e00\u81f4\u30017 \u4e2a\u4e0d\u4e00\u81f4\uff0c\u8fdb\u4e00\u6b65\u6392\u67e5\u53d1\u73b0\u6839\u56e0\uff1a",
        "",
        "**\u5e73\u53f0\u7684 `.lang` \u89e3\u6790\u5668\u628a ASCII `;` \u5f53\u4f5c\u6ce8\u91ca\u8d77\u70b9\uff0c\u4f1a\u9759\u9ed8\u622a\u65ad\u540e\u9762\u7684\u5185\u5bb9\u3002**",
        "",
        "\u8bc1\u636e\uff08\u622a\u65ad\u524d\u540e\u5bf9\u6bd4\uff09\uff1a",
        "",
        "| \u5e94\u7528 | \u4fee\u590d\u524d\u5b58\u50a8\u7684 release_notes | \u4fee\u590d\u540e |",
        "| --- | --- | --- |",
        "| n8n | `Official n8n 1.111.0 image from ghcr.io, pinned by digest`\uff0857 \u5b57\u7b26\uff0c\u5728 `;` \u5904\u65ad\uff09 | 121 \u5b57\u7b26\u5b8c\u6574 |",
        "| Audiobookshelf | `Official Audiobookshelf 2.38.0 image from ghcr.io`\uff0849\uff09 | 135 \u5b57\u7b26\u5b8c\u6574 |",
        "| Komga | `Pinned Komga 1.30.2 image`\uff0825\uff09 | 97 \u5b57\u7b26\u5b8c\u6574 |",
        "| Syncthing | `Official Syncthing 2.1.7 image`\uff0830\uff09 | 112 \u5b57\u7b26\u5b8c\u6574 |",
        "",
        "\u540c\u6837\u7684\u89e3\u6790\u5668\u4e5f\u4f1a\u622a\u65ad `important` \u5b57\u6bb5\u2014\u2014\u90a3\u6b63\u662f\u643a\u5e26\u8bb8\u53ef\u8bc1\u3001\u975e root\u3001\u5907\u4efd\u4e0e\u5b89\u5168\u63d0\u9192\u7684\u5b57\u6bb5\u3002\u5168\u90e8 44 \u4e2a\u89c4\u683c\u91cc\u6709 43 \u4e2a\u542b `;`\uff0c\u610f\u5473\u7740\u6b64\u524d\u63d0\u4ea4\u7684\u5305\u666e\u904d\u53ea\u663e\u793a\u63d0\u9192\u7684\u7b2c\u4e00\u53e5\u3002",
        "",
        "**\u5904\u7406\uff1a**",
        "",
        "1. `build_app.lang_value()` \u73b0\u5728\u628a `;` \u6362\u6210 `,`\u3001`#` \u6362\u6210\u5168\u89d2 `\uff03`\uff0c\u5e76\u65b0\u589e\u4e86\u56de\u5f52\u6d4b\u8bd5\u65ad\u8a00\u3002",
        "2. \u5b9a\u4f4d\u5230\u53e6\u4e00\u4e2a\u771f\u5b9e bug\uff1a`create_release.py` \u539f\u6765\u6309**\u6587\u4ef6\u5927\u5c0f**\u5224\u65ad\u662f\u5426\u8986\u76d6\u8d44\u6e90\uff0c\u6587\u6848\u6539\u52a8\u540e\u5b57\u8282\u6570\u76f8\u540c\u5c31\u4f1a\u8df3\u8fc7\u4e0a\u4f20\uff0c\u5bfc\u81f4\u5e73\u53f0\u62ff\u5230\u65e7\u5185\u5bb9\u3002\u5df2\u6539\u4e3a\u5bf9\u6bd4 SHA-256\u3002",
        "3. \u6309\u4fee\u590d\u540e\u7684\u751f\u6210\u5668\u91cd\u5efa\u5e76\u91cd\u63d0\u5168\u90e8 42 \u4e2a\u5728\u5ba1\u7248\u672c\uff0c\u65e7\u7248\u672c\u4fdd\u7559\u4e3a status=4 \u64a4\u56de\u8bb0\u5f55\u3002",
        "4. \u91cd\u8dd1\u5ba1\u8ba1\uff1a**42/42 \u91cd\u5efa\u5b57\u8282\u4e00\u81f4**\uff08\u4e4b\u524d\u4e3a 35/42\uff09\u3002",
        "",
        "**\u65b0\u7248\u672c\u6620\u5c04\uff1a**",
        "",
        "| \u5e94\u7528 | \u65b0\u7248\u672c UUID | \u65b0 hash\uff08\u524d 16\uff09 |",
        "| --- | --- | --- |",
    ]
    for r in rows:
        lines.append(f"| {r['app_id']} | `{r['new_version_uuid']}` | `{str(r['new_hash'])[:16]}` |")
    lines += [
        "",
        f"\u5171 **{len(rows)} \u4e2a\u7248\u672c**\u5df2\u91cd\u63d0\u5e76\u5904\u4e8e status=0\u3002",
        "",
    ]
    text = SUB.read_text(encoding="utf-8")
    if SECTION_TITLE not in text:
        text = text + "\n" + "\n".join(lines)
        SUB.write_text(text, encoding="utf-8", newline="\n")
        print("SUBMISSIONS.md updated with the resubmission section")

    readme = README.read_text(encoding="utf-8")
    note = (
        "> **2026-12-05 \u5b9e\u6d4b\u89c4\u5219\uff1a** \u5e73\u53f0\u7684 `.lang` \u89e3\u6790\u5668\u628a ASCII `;` \u5f53\u4f5c\u6ce8\u91ca\u8d77\u70b9\uff0c"
        "\u4f1a\u9759\u9ed8\u622a\u65ad\u6574\u4e2a\u503c\u3002\u5305\u62ec `important`\u3002\u751f\u6210\u5668\u5df2\u81ea\u52a8\u66ff\u6362\u8fd9\u4e24\u4e2a\u5b57\u7b26\uff0c"
        "\u5e76\u6709\u56de\u5f52\u6d4b\u8bd5\u4e0e [check_lang_chars.py](../check_lang_chars.py) \u5b88\u95e8\u3002\u8be6\u60c5\u89c1 "
        "[SUBMISSIONS.md](SUBMISSIONS.md)\u3002\n\n"
    )
    marker = "## \u5b98\u65b9\u89c4\u5219\u53d8\u66f4\uff082026-12-05 \u590d\u6838\uff09"
    if "2026-12-05 \u5b9e\u6d4b\u89c4\u5219" not in readme and marker in readme:
        readme = readme.replace(marker, note + marker)
        README.write_text(readme, encoding="utf-8", newline="\n")
        print("README.md updated with the lang-parser finding")


if __name__ == "__main__":
    main()
