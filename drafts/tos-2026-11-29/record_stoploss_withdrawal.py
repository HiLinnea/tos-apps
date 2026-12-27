#!/usr/bin/env python3
"""Record the 2026-12-27 stop-loss withdrawals."""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SUB = HERE / "compliance/SUBMISSIONS.md"
README = HERE / "compliance/README.md"

BLOCK = """## 2026-12-27 决策：暂停项全部撤回止损

按负责人决定，把 8 个 on-hold 版本全部撤回，同时撤回 ntfy / File Browser 仍在审的 ARM 对应版本
（同一重名应用，预计也会被 P3 卡住），共 10 个版本：

| 应用 | 架构 | 版本 UUID | 撤回原因 |
| --- | --- | --- | --- |
| actual-budget | x86_64 | `73dd7cb2-1e82-4abb-af59-696d599036ec` | P3 重名 |
| actual-budget-arm | aarch64 | `65ac3c5f-fbbe-4e39-8544-017372e60c33` | 安装/启动失败无具体日志 |
| filebrowser | x86_64 | `55f5c4eb-d474-4ece-945f-5590c9a3206c` | P3 重名 |
| filebrowser-arm | aarch64 | `8f3774b1-5957-48d9-9d16-7bb6df97f6b6` | 随 P3 重名配对撤回 |
| filecodebox | x86_64 | `bc8840ec-5ac7-4da8-bd0c-47e9997a8281` | P3 重名 + 115 个高危 CVE |
| ntfy | x86_64 | `c551676f-913a-4a28-9f99-ce5902e7546a` | P3 重名 + 容器未启动 |
| ntfy-arm | aarch64 | `983fbff2-0993-4a00-8bff-9c4f0c2a0b24` | 随 P3 重名配对撤回 |
| qinglong | x86_64 | `fa6b57a1-ddd7-4ed9-bc51-3b2fd18e7e27` | F2 服务启动失败，无具体日志 |
| qinglong-arm | aarch64 | `04a0a009-cc72-46b8-bd45-4814cf28b8f5` | 启动/合规问题，止损 |
| trilium-arm | aarch64 | `82188887-0756-4b65-a912-76557a7c3233` | 测试环境在线安装失败；x86 已上架 |

撤回后状态（2026-12-27）：

| 状态 | 数量 |
| --- | --- |
| published | 15 |
| reviewing | 17 |
| on hold / not passed | **0** |
| withdrawn（历史） | 87 |

仍在审的 17 个：AstrBot x86；changedetection x86；Koishi x86 + ARM；Komga x86；Audiobookshelf x86；
Gitea x86；Homebox x86；Linkding x86；Memos x86 + ARM；Syncthing x86 + ARM；Vaultwarden x86；
LobeChat x86；n8n ARM；Navidrome ARM。
"""


def main():
    text = SUB.read_text(encoding="utf-8")
    if "2026-12-27 决策：暂停项全部撤回止损" not in text:
        SUB.write_text(text + "\n" + BLOCK, encoding="utf-8", newline="\n")
        print("SUBMISSIONS.md updated")

    readme = README.read_text(encoding="utf-8")
    note = (
        "> **2026-12-27 止损完成：** 8 个 on-hold 版本及 ntfy / File Browser 的 ARM 在审版共 10 个版本已撤回。"
        "当前 **15 已上架、17 在审、0 暂停**（累计撤回 87 条记录）。\n\n"
    )
    if "2026-12-27 止损完成" not in readme:
        README.write_text(note + readme, encoding="utf-8", newline="\n")
        print("README.md updated")


if __name__ == "__main__":
    main()
