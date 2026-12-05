#!/usr/bin/env python3
"""Write the Mealie specs (ghcr.io image, allowed by the 2026-12-01 rule change)."""
import json
import pathlib

ROOT = pathlib.Path("apps")

BASE = {
    "name": "Mealie",
    "publisher": "Linnea",
    "version": "3.32.0",
    "beta": True,
    "image": "ghcr.io/mealie-recipes/mealie:v3.32.0@sha256:fcf6e2da559d9cc5f8409218c735a5d95d41ba3dfb1796013807acea8258a112",
    "container_user": "1000:1000",
    "web_port": 19000,
    "web_container_port": 9000,
    "ports": ["19000:9000"],
    "volumes": ["./data:/app/data"],
    "env": [
        "PUID=1000",
        "PGID=1000",
        "HOME=/tmp",
        "TZ=${TZ:-Asia/Shanghai}",
    ],
    "start_period": "180s",
    "category": ["Utilities"],
    "help": "https://docs.mealie.io/documentation/getting-started/installation/",
    "source_url": "https://github.com/mealie-recipes/mealie",
    "packaging_source_url": "https://github.com/HiLinnea/tos-apps/tree/main/drafts/tos-2026-11-29",
    "license": "AGPL-3.0",
    "license_files": ["compliance/evidence/mealie-LICENSE"],
    "attribution": (
        "Mealie is by the Mealie contributors, licensed AGPL-3.0. This package references the "
        "upstream image from ghcr.io by digest and adds deployment configuration only."
    ),
    "accent": "#EA580C",
    "glyph": "M",
    "descript": {
        "zh-cn": "食谱管理器：保存菜谱、生成购物清单、按周排餐，支持网页导入。",
        "en-us": "Recipe manager with shopping lists, weekly meal planning and web import.",
    },
    "release_note": {
        "zh-cn": "基于 Mealie 3.32.0 镜像（ghcr.io，按 digest 固定）；以 1000:1000 运行，数据在 /app/data。",
        "en-us": "Pinned Mealie 3.32.0 image from ghcr.io, running as 1000:1000 with data in /app/data.",
    },
    "important": {
        "zh-cn": (
            "许可证 AGPL-3.0，全文随 compose 注释附带。镜像来自 GitHub 容器仓库 ghcr.io（官方 2026-12-01 起支持该来源）。"
            "镜像原本以 root 启动并用 PUID/PGID（默认 911）切换用户；本包直接以 1000:1000 运行并设 PUID=PGID=1000，"
            "因此 data 目录必须允许 UID:GID 1000:1000 写入，否则初始化数据库时退出。"
            "首次打开 19000 端口创建管理员账号。网页导入菜谱会访问你粘贴的网址。默认没有 HTTPS，公网使用请加反向代理。"
            "非 root 运行属未实测配置，若启动失败请回退并保留容器日志。"
        ),
        "en-us": (
            "AGPL-3.0; the full text ships as compose comments. The image is hosted on ghcr.io, which the "
            "official guide started accepting on 2026-12-01. Upstream starts as root and switches to "
            "PUID/PGID (default 911); this package runs as 1000:1000 with PUID=PGID=1000, so the data folder "
            "must be writable by UID:GID 1000:1000 or database initialisation exits. Create the admin account "
            "on port 19000. Importing a recipe by URL makes the server fetch that URL. There is no HTTPS by "
            "default; use a reverse proxy before exposing it. Running unprivileged is untested here; if it "
            "fails to start, roll back and keep the container log."
        ),
    },
}


def main():
    for suffix, platform, label in (("", "x86_64", ""), ("-arm", "aarch64", " (ARM)")):
        spec = json.loads(json.dumps(BASE))
        spec["id"] = "mealie" + suffix
        spec["name"] = BASE["name"] + label
        spec["platforms"] = [platform]
        spec["platform"] = platform
        if suffix:
            spec["release_note"] = {
                "zh-cn": "基于 Mealie 3.32.0 镜像（ghcr.io）的 aarch64 构建，以 1000:1000 运行。",
                "en-us": "aarch64 build of the pinned Mealie 3.32.0 ghcr.io image, running as 1000:1000.",
            }
        path = ROOT / f"{spec['id']}.json"
        path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8", newline="\n")
        print("wrote", path.name)


if __name__ == "__main__":
    main()
