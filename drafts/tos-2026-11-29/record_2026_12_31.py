#!/usr/bin/env python3
"""Record 2026-12-31: new approvals from mail, Koishi withdrawal, Syncthing ARM retry."""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SUB = HERE / "compliance/SUBMISSIONS.md"
README = HERE / "compliance/README.md"
PKG = HERE / "pkg"

BLOCK = """## 2026-12-28 ~ 12-30 新一批上架与处理（2026-12-31 记录）

再次查 QQ 邮箱（137 封，新增 10 封）：

- 4 封提交确认（12-27 我们重提的 Syncthing x86/ARM、Koishi x86/ARM）
- 4 封 Approval Notice：Navidrome (ARM) 12-28、Komga x86_64 12-28、Syncthing x86_64 12-30、Memos x86_64 12-30
- Navidrome(ARM) 与 Komga(x86_64) 的 Conditionally Approved 结果邮件

**已上架累计 19 个版本**。

### 12-30 新出现 3 个 not-passed

| 应用 | 原因 |
| --- | --- |
| Syncthing (ARM) | 再次报 P2 help 链接不可用（同一链接的 x86 版已上架） |
| Koishi x86_64 | 安装后打不开网页（web UI unreachable） |
| Koishi (ARM) | 测试环境在线安装失败 |

### 处理（2026-12-31）

- **Koishi x86_64 + ARM**：撤回止损（entrypoint 修复后仍失败且无具体日志）。
- **Syncthing (ARM)**：再试一次。help 从 `https://docs.syncthing.net/users/index.html` 换成
  `https://syncthing.net/`（两者都实测 200，官网首页响应更快）；重提新版本
  `3e9d35a7-17cb-4fe4-88bf-4fdf43682059`（hash `e30279c954a12835`）。
  若仍报 P2，则按止损处理不再重提。

当前状态：**19 已上架、11 在审、0 暂停、90 条撤回记录**。

在审 11 个：AstrBot x86、changedetection.io x86、Audiobookshelf x86、Gitea x86、Homebox x86、
Linkding x86、Vaultwarden x86、LobeChat x86、Memos ARM、n8n ARM、Syncthing ARM。
"""


def main():
    text = SUB.read_text(encoding="utf-8")
    if "2026-12-28 ~ 12-30 新一批上架" not in text:
        SUB.write_text(text + "\n" + BLOCK, encoding="utf-8", newline="\n")
        print("SUBMISSIONS.md updated")
    readme = README.read_text(encoding="utf-8")
    note = (
        "> **2026-12-31：** 已上架 19 个。新增 4 个（Navidrome ARM、Komga x86_64、Syncthing x86_64、Memos x86_64）。"
        "Koishi x86+ARM 已撤回止损；Syncthing ARM 换 help 链接后再试一次。当前 11 在审。\n\n"
    )
    if "2026-12-31：" not in readme:
        README.write_text(note + readme, encoding="utf-8", newline="\n")
        print("README.md updated")

    for name in ("syncthing-arm.tar.gz", "syncthing-arm"):
        p = PKG / name
        try:
            if p.is_dir():
                for item in p.iterdir(): item.unlink()
                p.rmdir()
            elif p.is_file():
                p.unlink()
        except Exception as e:
            print("cleanup skip", name, e)


if __name__ == "__main__":
    main()
