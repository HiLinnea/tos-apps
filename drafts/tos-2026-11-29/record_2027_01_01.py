#!/usr/bin/env python3
"""Record 2027-01-01 mail check: Gitea x86 on-hold and resubmission."""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SUB = HERE / "compliance/SUBMISSIONS.md"
README = HERE / "compliance/README.md"
PKG = HERE / "pkg"

BLOCK = """## 2027-01-01 邮箱检查：Gitea x86_64 被暂停

新增 2 封邮件：

- 2026-12-31 10:49 提交确认：Syncthing (ARM) 2.1.7（12-31 重提）
- 2027-01-01 03:09 [Gitea] 28.4.0 (x86_64) On-Hold Notice

Gitea x86_64 的阻塞原因：App Center 测试在线安装失败 —— **cannot be opened**（安装后打不开界面）。
包自检完成、8 项均为 "This version has been listed normally" 的后续改进项
（C10、C6、C8、C9、F11、S11、T1、V11），不构成阻塞。

处理：与之前 Komga x86_64 的情形相同（Komga 提高启动宽限后通过并上架），
Gitea x86_64 的 `start_period` 120s → 300s、去掉 beta 标记后重提：
版本 UUID `57ae79da-b99b-44fb-b2ed-0f61a4e9657e`，hash `cf2b63a3bc12cfff`。
Gitea 的 aarch64 版已上架。

当前状态：**19 已上架、11 在审、0 暂停**（撤回记录 91 条）。
在审：AstrBot x86、changedetection.io x86、Audiobookshelf x86、Gitea x86、Homebox x86、
Linkding x86、Vaultwarden x86、LobeChat x86、Memos ARM、n8n ARM、Syncthing ARM。
"""


def main():
    text = SUB.read_text(encoding="utf-8")
    if "2027-01-01 邮箱检查：Gitea x86_64 被暂停" not in text:
        SUB.write_text(text + "\n" + BLOCK, encoding="utf-8", newline="\n")
        print("SUBMISSIONS updated")
    readme = README.read_text(encoding="utf-8")
    note = (
        "> **2027-01-01：** Gitea x86_64 被暂停（App Center 打不开界面），已把 start_period 120s→300s 并去掉 beta 后重提。"
        "当前 19 已上架、11 在审、0 暂停。\n\n"
    )
    if "2027-01-01：" not in readme:
        README.write_text(note + readme, encoding="utf-8", newline="\n")
        print("README updated")
    for name in ("linnea-gitea.tar.gz", "linnea-gitea"):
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
