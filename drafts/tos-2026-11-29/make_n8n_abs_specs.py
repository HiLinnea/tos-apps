#!/usr/bin/env python3
"""Write specs for n8n and Audiobookshelf (ghcr.io images)."""
import json
import pathlib

ROOT = pathlib.Path("apps")

NODE_PROBE = ("node", "-e",
              "fetch('http://127.0.0.1:{port}/').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))")

SPECS = [
    {
        "id": "n8n",
        "name": "n8n",
        "version": "1.111.0",
        "image": "ghcr.io/n8n-io/n8n:1.111.0@sha256:8c99deed73dbb7f7b32c49f328015fe8322129a9dcf0459a10c4398af255083f",
        "web_port": 15678,
        "web_container_port": 5678,
        "volumes": ["./data:/home/node/.n8n"],
        "env": ["GENERIC_TIMEZONE=Asia/Shanghai", "N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true"],
        "health": ["CMD", "node", "-e",
                   "fetch('http://127.0.0.1:5678/healthz').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"],
        "start_period": "120s",
        "category": ["Development_Tools", "Utilities"],
        "help": "https://docs.n8n.io/hosting/installation/docker/",
        "source_url": "https://github.com/n8n-io/n8n",
        "license": "Sustainable Use License 1.0",
        "license_files": ["compliance/evidence/n8n-LICENSE.md"],
        "accent": "#EA4B71",
        "glyph": "n",
        "attribution": (
            "n8n is by n8n GmbH and contributors, distributed under the Sustainable Use License 1.0 "
            "(plus separately licensed enterprise files). This package references the official image "
            "from ghcr.io by digest and adds deployment configuration only."
        ),
        "descript": {
            "zh-cn": "可视化工作流自动化工具，用节点连接 API、数据库与应用，定时或事件触发。",
            "en-us": "Visual workflow automation: connect APIs, databases and apps with nodes, triggered on a schedule or by events.",
        },
        "release_note": {
            "zh-cn": "基于 n8n 1.111.0 官方镜像（ghcr.io，按 digest 固定）；镜像本身即以 node（1000）用户运行；数据在 data 目录。",
            "en-us": "Official n8n 1.111.0 image from ghcr.io, pinned by digest; the image already runs as node (1000), with state under data/.",
        },
        "important": {
            "zh-cn": (
                "许可证为 Sustainable Use License 1.0（非 OSI 开源许可）：允许自用、内部业务与非商业分发，"
                "禁止收费分发；企业级 .ee 文件另有商业许可。完整文本随 compose 注释附带。"
                "镜像本身以 node 用户（1000）运行，本包显式声明 1000:1000，data 目录必须允许该用户写入。"
                "首次打开 15678 端口创建管理员账号；该账号即工作流的最高权限，请立即设置强密码。"
                "工作流可以调用任意 HTTP API 并执行代码节点，等同于在你的 NAS 上运行脚本，只应导入可信工作流。"
                "默认使用 SQLite，数据与加密密钥都在 data 目录，备份时必须整目录备份，否则已保存的凭据无法解密。"
                "默认没有 HTTPS，公网使用请加反向代理。"
            ),
            "en-us": (
                "Licensed under the Sustainable Use License 1.0 (not an OSI open-source licence): internal, "
                "personal and free non-commercial distribution are allowed, paid distribution is not, and "
                ".ee enterprise files need a separate commercial licence. The full text ships as compose "
                "comments. The image already runs as the node user (1000); this package states 1000:1000 "
                "explicitly, so the data folder must be writable by that user. Create the admin account on "
                "port 15678; it has full control over every workflow, so set a strong password immediately. "
                "Workflows can call arbitrary HTTP APIs and run code nodes, which is equivalent to running "
                "scripts on your NAS — only import workflows you trust. State and the encryption key live in "
                "data/ (SQLite); back the whole folder up or saved credentials cannot be decrypted. No HTTPS "
                "by default; use a reverse proxy before exposing it."
            ),
        },
    },
    {
        "id": "audiobookshelf",
        "name": "Audiobookshelf",
        "version": "2.38.0",
        "image": "ghcr.io/advplyr/audiobookshelf:2.38.0@sha256:60064c23f32fd9099fd39e82c5132c51701d1221135bbca04cd099b589e1edc3",
        "web_port": 18378,
        "web_container_port": 13378,
        "volumes": ["./config:/config", "./metadata:/metadata", "./audiobooks:/audiobooks"],
        "env": ["PORT=13378", "TZ=${TZ:-Asia/Shanghai}"],
        "health": ["CMD", "node", "-e",
                   "fetch('http://127.0.0.1:13378/ping').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"],
        "start_period": "120s",
        "category": ["Audio_Video_Entertainment"],
        "help": "https://www.audiobookshelf.org/docs",
        "source_url": "https://github.com/advplyr/audiobookshelf",
        "license": "GPL-3.0",
        "license_files": ["compliance/evidence/audiobookshelf-LICENSE"],
        "accent": "#F59E0B",
        "glyph": "A",
        "attribution": (
            "Audiobookshelf is by advplyr and contributors, licensed GPL-3.0. This package references the "
            "official image from ghcr.io by digest and adds deployment configuration only."
        ),
        "descript": {
            "zh-cn": "有声书与播客服务器，带章节、进度同步、多用户与移动客户端支持。",
            "en-us": "Audiobook and podcast server with chapters, progress sync, multiple users and mobile clients.",
        },
        "release_note": {
            "zh-cn": "基于 Audiobookshelf 2.38.0 官方镜像（ghcr.io）；镜像默认监听 80，本包用 PORT=13378 改到高端口以便普通用户运行。",
            "en-us": "Official Audiobookshelf 2.38.0 image from ghcr.io; upstream listens on 80, this package sets PORT=13378 so a non-root user can bind it.",
        },
        "important": {
            "zh-cn": (
                "许可证 GPL-3.0，全文随 compose 注释附带。镜像默认以 root 监听 80 端口，本包通过 PORT=13378 改到高端口，"
                "并以 1000:1000 运行；config 与 metadata 目录必须允许该用户写入，否则启动失败。"
                "有声书文件放在应用数据目录的 audiobooks 文件夹（/Volume1/DockerAppData/audiobookshelf/audiobooks），"
                "在网页里把资料库指向 /audiobooks。首次打开 18378 端口创建管理员账号。"
                "默认没有 HTTPS，公网使用请加反向代理；移动客户端连接时也需要可访问的地址。"
            ),
            "en-us": (
                "GPL-3.0; the full text ships as compose comments. Upstream listens on port 80 as root; this "
                "package moves it to a high port with PORT=13378 and runs as 1000:1000, so config and metadata "
                "must be writable by that user or startup fails. Put audio files in the audiobooks folder under "
                "the application data directory (/Volume1/DockerAppData/audiobookshelf/audiobooks) and point a "
                "library at /audiobooks. Create the admin account on port 18378. There is no HTTPS by default; "
                "use a reverse proxy before exposing it, and make sure mobile clients can reach the same address."
            ),
        },
    },
]


def main():
    for base in SPECS:
        for suffix, platform, label in (("", "x86_64", ""), ("-arm", "aarch64", " (ARM)")):
            spec = {
                "id": base["id"] + suffix,
                "name": base["name"] + label,
                "publisher": "Linnea",
                "version": base["version"],
                "beta": True,
                "image": base["image"],
                "container_user": "1000:1000",
                "platforms": [platform],
                "platform": platform,
                "web_port": base["web_port"],
                "web_container_port": base["web_container_port"],
                "ports": [f"{base['web_port']}:{base['web_container_port']}"],
                "volumes": base["volumes"],
                "env": base["env"],
                "healthcheck_test": base["health"],
                "start_period": base["start_period"],
                "category": base["category"],
                "help": base["help"],
                "source_url": base["source_url"],
                "packaging_source_url": "https://github.com/HiLinnea/tos-apps/tree/main/drafts/tos-2026-11-29",
                "license": base["license"],
                "license_files": base["license_files"],
                "attribution": base["attribution"],
                "accent": base["accent"],
                "glyph": base["glyph"],
                "descript": base["descript"],
                "release_note": base["release_note"] if not suffix else {
                    "zh-cn": base["release_note"]["zh-cn"] + "（aarch64 构建）",
                    "en-us": base["release_note"]["en-us"] + " (aarch64 build)",
                },
                "important": base["important"],
            }
            path = ROOT / f"{spec['id']}.json"
            path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n",
                            encoding="utf-8", newline="\n")
            print("wrote", path.name)


if __name__ == "__main__":
    main()
