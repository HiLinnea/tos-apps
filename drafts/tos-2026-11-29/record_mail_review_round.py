#!/usr/bin/env python3
"""Record the 2026-12-27 mail review round: results, root causes, and resubmissions."""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SUB = HERE / "compliance/SUBMISSIONS.md"
README = HERE / "compliance/README.md"
PKG = HERE / "pkg"

BLOCK = """## 2026-12-21 ~ 12-25 审核结果（QQ 邮箱 + 平台 API）

本轮通过 QQ 邮箱 IMAP 读取到 127 封评审邮件（12-05 ~ 12-25），与平台状态一致。

### 状态总览（2026-12-27）

| 状态 | 数量 |
| --- | --- |
| published（已上架） | 15 |
| reviewing（在审） | 19 |
| not-passed / on hold | 8 |
| withdrawn（历史撤回） | 77 |

### 新上架的 9 个（累计 15）

Homebox (ARM)、FileCodeBox (ARM)、AstrBot (ARM)、Gitea (ARM)、LobeChat (ARM)、
Uptime Kuma (ARM)、Vaultwarden (ARM)、Navidrome (x86_64)、Uptime Kuma (x86_64)
（此前已有 Audiobookshelf ARM、changedetection ARM、Komga ARM、Linkding ARM、n8n x86、Trilium x86）。
LobeChat x86_64 与 Homebox x86_64 收到 "Approval Notice (Listing Pending)"，尚未变为 published。

### On-Hold 的 8 个（状态 8）及原因

| 应用 | 阻塞项（关键） |
| --- | --- |
| actual-budget x86_64 | P3 显示名重复（4 个同名）、D16、C10、C9、F11、G8、S11、T1 |
| actual-budget-arm aarch64 | D16、C8、F7（App Center 在线安装失败） |
| filebrowser x86_64 | P3 显示名重复（3 个同名）、C10、F10、F11、G8、T1、V11 |
| filecodebox x86_64 | P3（3 个同名）、D16、C10、C2、C3、C4、C5、C8、C9、G7、T1（115 个高危 CVE）、V11 |
| ntfy (Linnea) x86_64 | P3（5 个同名，改名为 "(Linnea)" 后仍被判重名）、D18 容器退出（state=created） |
| qinglong x86_64 | D16、C10、F2 启动失败、F6、F7、F9、G7、S11、T1 |
| qinglong-arm aarch64 | D16、C3 隐私政策、C5、C8、F4 |
| trilium-arm aarch64 | 测试环境在线安装失败 |

### 本轮修复并重提的 2 组（4 个版本）

**Syncthing x86_64 + ARM —— P2 help 链接 404**

- 报告：`P2 The help link ... missing, unusable, or points to a private address`
- 实测：`https://docs.syncthing.net/users/docker.html` 返回 **404**（Syncthing 文档改版后删除了该页）
- 修复：help 改为 `https://docs.syncthing.net/users/index.html`（实测 200），并去掉 beta 标记
- 重提：x86 `bb33dfee-c156-40c7-8903-1e14f7753514`、ARM `6f1c29d1-8299-4bb8-a3ba-dfd05921a482`

**Koishi x86_64 + ARM —— D18 容器重启循环**

- 报告：`state=restarting, restarts=14, exitCode=1, last log: chown: /koishi: Operation not permitted`
- 根因：上游 `/entrypoint.sh` 第一行 `chown -R root:root /koishi`；compose 以 `1000:1000` 运行时该 chown 必 EPERM
- 修复：新增 `scripts/koishi-entrypoint.sh`，等价复制上游引导（首次解压 boilerplate + 监听 0.0.0.0），**只去掉 chown**；
  `entrypoint_script_file` 引用该脚本，`env` 增加 `HOME=/koishi`；并补充隐私政策/第三方 API 链接（C3/C4/C8）
- 重提：x86 `9f16ddb7-0b20-4c53-a127-a8c57e6252db`、ARM `a996cf54-4a07-4781-8e59-2d91f78a0af0`

### 待决策

- P3 重名：ntfy、actual-budget、filebrowser、filecodebox 的 x86 版。改名 "(Linnea)" 未被认可，仍被判重名。
  按之前"有人做过了就不用了"的原则，建议撤回；或再做完全不同的显示名尝试。
- qinglong x86_64 F2 启动失败、trilium-arm 在线安装失败、actual-budget-arm App Center 安装失败：均未给出具体日志，
  与 Mealie 一样的"无细节阻塞"，建议止损或向审核方索取具体日志。
"""


def main():
    rows = json.loads((HERE / "resubmissions-2026-12-27.json").read_text(encoding="utf-8"))
    # this file holds the last run (koishi pair); add known Syncthing results from the earlier run
    extra = [
        {"app_id": "linnea-syncthing", "version_uuid": "bb33dfee-c156-40c7-8903-1e14f7753514", "hash": "7fb631bb4003ee9e"},
        {"app_id": "syncthing-arm", "version_uuid": "6f1c29d1-8299-4bb8-a3ba-dfd05921a482", "hash": "f692eaab45d9c437"},
    ]
    seen = {r["app_id"] for r in rows}
    for e in extra:
        if e["app_id"] not in seen:
            rows.append(e)

    text = SUB.read_text(encoding="utf-8")
    if "2026-12-21 ~ 12-25" not in text:
        SUB.write_text(text + "\n" + BLOCK, encoding="utf-8", newline="\n")
        print("SUBMISSIONS.md updated")

    readme = README.read_text(encoding="utf-8")
    note = (
        "> **2026-12-27 邮箱反馈已核对：** 已通过 QQ 邮箱 IMAP 读取 127 封评审邮件。**15 个已上架**（新增 9 个），"
        "19 个在审，8 个被暂停。已修复并重提：Syncthing 两个版本（help 链接 404 → 换可用地址）、"
        "Koishi 两个版本（上游 entrypoint 的 chown 在 1000:1000 下 EPERM → 改用不带 chown 的等价引导脚本）。\n\n"
    )
    if "2026-12-27 邮箱反馈已核对" not in readme:
        README.write_text(note + readme, encoding="utf-8", newline="\n")
        print("README.md updated")

    removed = []
    for name in ("linnea-syncthing.tar.gz", "syncthing-arm.tar.gz", "koishi.tar.gz", "koishi-arm.tar.gz",
                 "linnea-syncthing", "syncthing-arm", "koishi", "koishi-arm"):
        p = PKG / name
        try:
            if p.is_dir():
                for item in p.iterdir(): item.unlink()
                p.rmdir(); removed.append(name + "/")
            elif p.is_file():
                p.unlink(); removed.append(name)
        except Exception as e:
            print("cleanup skip", name, e)
    print("removed:", removed)


if __name__ == "__main__":
    main()
