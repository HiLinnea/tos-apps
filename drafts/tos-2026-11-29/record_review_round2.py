#!/usr/bin/env python3
"""Record the December 15-18 review outcomes and the second remediation round."""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SUB = HERE / "compliance/SUBMISSIONS.md"
README = HERE / "compliance/README.md"
PKG = HERE / "pkg"

INTRO = """## 2026-12-15 ~ 12-18 第二批审核结果

### 已上架（status=2 published）—— 5 个版本

| 应用 | 架构 | 版本 UUID | 结果依据 |
| --- | --- | --- | --- |
| Audiobookshelf (ARM) | aarch64 | `9b41d1c3-2c24-40a3-a793-45c79f81d1cc` | 12-09 报告判 F1 安装失败；恢复容器默认 80 端口后重提，**已上架** |
| changedetection.io (ARM) | aarch64 | `0a2e33d0-9797-41cd-9277-2dcea30cde8c` | 12-17 Not Passed → 12-18 **Conditionally Approved**，已上架 |
| Komga (ARM) | aarch64 | `5efe0c67-a132-43bb-8291-4a45e4682de4` | 12-17 三轮：Not Passed → Approved，已上架 |
| Linkding (ARM) | aarch64 | `51b621fc-d94b-49f6-8819-a85b58726b36` | **已上架** |
| n8n | x86_64 | `fb268327-852f-4669-8dc1-47acb3ac9d94` | 12-18 **Conditionally Approved**（仅 D16 相对挂载一项待后续改进），已上架 |

### 被暂停/需整改（status=8）—— 4 个版本

| 应用 | 审核结论 | 原因 |
| --- | --- | --- |
| actual-budget x86_64 | Not Passed（12-15） | **P3 显示名重复**：已有 4 个名为 actual-budget 的应用（上限 2） |
| filebrowser x86_64 | Not Passed（12-15） | **P3 显示名重复**：已有 3 个名为 filebrowser 的应用 |
| komga x86_64 | Suspended（12-15） | 安装成功但**打不开网页**；审核方称是应用侧问题，而同一包的 aarch64 版已上架 |
| linnea-mealie x86_64 | Not Passed（12-16） | 未通过"必装前检查"；报告内容存在明显损坏（见下） |

### 报告质量问题（需向审核方反馈）

1. **actual-budget / filebrowser 的报告大量为模板误报**：报告称缺 `relation: ["docker","DockerEngine"]`（C25）和缺 `x-app-meta`（D11），
   但重新构建后核对包内容：`config.ini` 的 `relation` 为 `["docker","DockerEngine"]`，compose 末尾有完整 `x-app-meta` 块。两项均不成立。
2. **linnea-mealie 的报告条目代码是正则碎片**（如 `[C0] [0-9]|F0[0-9]|D1[0-9]|beta|SHA|...`），并且同一份报告里同时出现
   "V1 以 root 运行"、"V4 恶意代码"、"S3 host 网络"等与包内容明显矛盾的条目；判定为审核流水线生成异常。
   报告却据此给出"阻塞"，无法定位具体可改项。
3. **audiobookshelf-arm 12-09 报告**把 Deb 专有项（`F22 缺少 webui.bz2`）套到了 Docker 包上。

### 本轮已执行的整改（第二轮）

| 应用 | 改动 | 新版本 UUID |
| --- | --- | --- |
"""


def main():
    rows = json.loads((HERE / "review-fix2-submissions.json").read_text(encoding="utf-8"))
    change = {
        "actual-budget": "显示名改为 `Actual Budget (Linnea)`，规避 P3",
        "actual-budget-arm": "显示名改为 `Actual Budget ARM (Linnea)`，与上条保持成对",
        "filebrowser": "显示名改为 `File Browser (Linnea)`，规避 P3",
        "filebrowser-arm": "显示名改为 `File Browser ARM (Linnea)`，与上条保持成对",
        "komga": "`start_period` 120s → 300s（同一包的 ARM 版已上架，x86 版打不开页面疑为首启超时）",
        "linnea-mealie": "`start_period` 180s → 240s，重新提交等待复评",
    }
    out = [INTRO]
    for r in rows:
        out.append(f"| {r['app_id']} | {change.get(r['app_id'], '')} | `{r['version_uuid']}` |")
    block = "\n".join(out) + "\n"

    text = SUB.read_text(encoding="utf-8")
    if "第二批审核结果" not in text:
        SUB.write_text(text + "\n" + block, encoding="utf-8", newline="\n")
        print("SUBMISSIONS.md updated")

    readme = README.read_text(encoding="utf-8")
    note = (
        "> **2026-12-18 进展：首批上架成功。** 已有 5 个版本状态为 published："
        "Audiobookshelf (ARM)、changedetection.io (ARM)、Komga (ARM)、Linkding (ARM)、n8n (x86_64)。\n"
        "> 另有 4 个 x86_64 版本被暂停（actual-budget、filebrowser 因显示名重复 P3；komga、mealie 待复核），已整改重提。\n\n"
    )
    marker = "## 2026-12-15 ~ 12-18 第二批审核结果"
    if "首批上架成功" not in readme:
        if marker in readme:
            readme = readme.replace(marker, note + marker)
        else:
            index = readme.find("## TOS 规范复核")
            readme = readme[:index] + note + readme[index:] if index > 0 else note + readme
        README.write_text(readme, encoding="utf-8", newline="\n")
        print("README.md updated")

    removed = []
    for name in ("actual-budget.tar.gz", "actual-budget-arm.tar.gz", "filebrowser.tar.gz",
                 "filebrowser-arm.tar.gz", "komga.tar.gz", "linnea-mealie.tar.gz"):
        path = PKG / name
        if path.is_file():
            path.unlink(); removed.append(name)
    for directory in sorted(p for p in PKG.iterdir() if p.is_dir()):
        if directory.name in ("actual-budget", "actual-budget-arm", "filebrowser", "filebrowser-arm",
                              "komga", "linnea-mealie"):
            for item in directory.iterdir():
                item.unlink()
            directory.rmdir(); removed.append(directory.name + "/")
    print("removed:", removed)


if __name__ == "__main__":
    main()
