#!/usr/bin/env python3
"""Record the Dec-19 review round and clean local builds."""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SUB = HERE / "compliance/SUBMISSIONS.md"
README = HERE / "compliance/README.md"
PKG = HERE / "pkg"

BLOCK = """## 2026-12-19 第三批审核结果

| 应用 | 审核结论 | 说明 |
| --- | --- | --- |
| linnea-trilium x86_64 | **Conditionally Approved，已上架** | 安装并启动成功；15 项为后续改进项，其中 S9 明确注明"审核方记录，无需开发者处理"，不影响上架 |
| actual-budget-arm aarch64 | **Not Passed** | 安装成功但**服务启动失败**；阻塞原因未在审核评论中给出具体日志，仅列 D16/T1/V11 三项非阻塞项 |

### Actual Budget 启动失败的修复

从上游 `Dockerfile` 实读确认（本轮抓取）：

```
ARG USERNAME=actual
ARG USER_UID=1001
RUN groupadd --gid $USER_GID $USERNAME && useradd --uid $USER_UID ...
RUN mkdir /data && chown -R ${USERNAME}:${USERNAME} /data
```

即镜像内 `/data` 属主是 **1001:1001**，而此前打包用了 `1000:1000`（平台通用默认值），二者不一致。
本轮把 x86_64 与 aarch64 两个规格都改为 `user: "1001:1001"`，并：

- 去掉 `beta: true`（V11）；
- `start_period` 120s → 300s；
- 在应用说明里写明"安装后若无法启动，请确认平台把挂载目录 chown 为 1001:1001"。

| 应用 | 新版本 UUID | 新 hash（前 16） |
| --- | --- | --- |
"""


def main():
    rows = json.loads((HERE / "actual-budget-uid-fix.json").read_text(encoding="utf-8"))
    lines = [BLOCK]
    for r in rows:
        lines.append(f"| {r['app_id']} | `{r['version_uuid']}` | `{str(r['hash'])[:16]}` |")
    block = "\n".join(lines) + "\n"

    text = SUB.read_text(encoding="utf-8")
    if "第三批审核结果" not in text:
        SUB.write_text(text + "\n" + block, encoding="utf-8", newline="\n")
        print("SUBMISSIONS.md updated")

    readme = README.read_text(encoding="utf-8")
    note = (
        "> **2026-12-19：TriliumNext(x86_64) 已上架**，累计 6 个版本 published。"
        "actual-budget-arm 因启动失败被暂停，已从镜像 Dockerfile 定位到 UID 冲突（镜像 /data 属主 1001:1001，"
        "此前用 1000:1000），两个架构均已改 1001:1001 重提。\n\n"
    )
    marker = "> **2026-12-18 进展：首批上架成功。**"
    if "TriliumNext(x86_64) 已上架" not in readme:
        if marker in readme:
            readme = readme.replace(marker, note + marker)
        else:
            readme = note + readme
        README.write_text(readme, encoding="utf-8", newline="\n")
        print("README.md updated")

    removed = []
    for name in ("actual-budget.tar.gz", "actual-budget-arm.tar.gz"):
        path = PKG / name
        if path.is_file():
            path.unlink(); removed.append(name)
    for directory in sorted(p for p in PKG.iterdir() if p.is_dir()):
        if directory.name in ("actual-budget", "actual-budget-arm"):
            for item in directory.iterdir():
                item.unlink()
            directory.rmdir(); removed.append(directory.name + "/")
    print("removed:", removed)


if __name__ == "__main__":
    main()
