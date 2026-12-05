#!/usr/bin/env python3
"""Write the ntfy specs (Docker Hub image, Alpine base, env-only configuration)."""
import json
import pathlib

ROOT = pathlib.Path("apps")

BASE = {
    "name": "ntfy",
    "publisher": "Linnea",
    "version": "2.38.3",
    "beta": True,
    "image": "binwiederhier/ntfy:v2.38.3@sha256:874299b207a9815e7a0cf551b3a094241db7604fa2d274bbd86f569154b6ea51",
    "container_user": "1000:1000",
    "web_port": 15853,
    "web_container_port": 8080,
    "ports": ["15853:8080"],
    "volumes": ["./data:/var/cache/ntfy"],
    "env": [
        "NTFY_LISTEN_HTTP=:8080",
        "NTFY_CACHE_FILE=/var/cache/ntfy/cache.db",
        "NTFY_ATTACHMENT_CACHE_DIR=/var/cache/ntfy/attachments",
        "NTFY_CACHE_DURATION=12h",
        "NTFY_BEHIND_PROXY=true",
        "TZ=${TZ:-Asia/Shanghai}",
    ],
    "command": ["serve"],
    "start_period": "60s",
    "category": ["Utilities"],
    "help": "https://docs.ntfy.sh/config/",
    "source_url": "https://github.com/binwiederhier/ntfy",
    "packaging_source_url": "https://github.com/HiLinnea/tos-apps/tree/main/drafts/tos-2026-11-29",
    "license": "Apache-2.0 OR GPL-2.0-only",
    "license_files": ["compliance/evidence/ntfy-LICENSE"],
    "accent": "#0EA5E9",
    "glyph": "n",
    "attribution": (
        "ntfy is by Philipp C. Heckel and contributors, dual-licensed Apache-2.0 / GPL-2.0. "
        "This package references the official image by digest and adds deployment configuration only."
    ),
    "descript": {
        "zh-cn": "轻量推送通知服务：用 HTTP 请求把告警发到手机或桌面，支持主题订阅与网页查看。",
        "en-us": "Lightweight push notification service: POST a message and receive it on phones or desktops, with topic subscriptions and a web UI.",
    },
    "release_note": {
        "zh-cn": "基于 ntfy 2.38.3 官方镜像；镜像默认监听 80，本包用 NTFY_LISTEN_HTTP 改到 8080 以便普通用户运行，配置全部走环境变量、不需要配置文件。",
        "en-us": "Official ntfy 2.38.3 image. Upstream listens on 80, this package sets NTFY_LISTEN_HTTP=:8080 so a non-root user can bind it, and configures everything through environment variables, no config file needed.",
    },
    "important": {
        "zh-cn": (
            "许可证为 Apache-2.0 或 GPL-2.0 双许可，全文随 compose 注释附带。"
            "镜像默认监听 80，本包改用 8080 并以 1000:1000 运行，data 目录（消息缓存与附件）必须允许该用户写入，否则会因无法创建缓存文件而退出。"
            "首次使用无需账号：直接用浏览器打开 15853 端口，或用任意 HTTP 客户端向 http://<NAS地址>:15853/<主题名> POST 消息。"
            "默认没有访问控制，知道主题名的人就能订阅、也能向该主题发消息；正式使用请参照官方文档开启用户认证（NTFY_AUTH_FILE 等）并配合反向代理加 HTTPS。"
            "消息默认缓存 12 小时（本包设置），较长内容或附件会占用 data 目录空间。"
            "本包未启用邮件、APNs 或 FCM 转发，推送仅在你打开的网页或客户端在线时送达。"
        ),
        "en-us": (
            "Dual-licensed Apache-2.0 or GPL-2.0, with the full text in the compose comments. "
            "Upstream listens on 80; this package uses 8080 and runs as 1000:1000, so the data folder "
            "(message cache and attachments) must be writable by that user or startup fails when the cache "
            "file cannot be created. There is no account by default: open port 15853 in a browser, or POST to "
            "http://<nas>:15853/<topic> with any HTTP client. Without access control, anyone who knows a topic "
            "name can subscribe to it and publish to it, so enable authentication (for example NTFY_AUTH_FILE, "
            "see the official docs) and put HTTPS in front before real use. Messages are cached for 12 hours "
            "here, and larger messages or attachments consume space in the data folder. Email, APNs and FCM "
            "forwarding are not enabled, so notifications only arrive while your page or client is connected."
        ),
    },
}


def main():
    for suffix, platform, label in (("", "x86_64", ""), ("-arm", "aarch64", " (ARM)")):
        spec = json.loads(json.dumps(BASE))
        spec["id"] = "ntfy" + suffix
        spec["name"] = BASE["name"] + label
        spec["platforms"] = [platform]
        spec["platform"] = platform
        if suffix:
            spec["release_note"] = {
                "zh-cn": "基于 ntfy 2.38.3 官方镜像的 aarch64 构建，以 1000:1000 运行，监听 8080。",
                "en-us": "aarch64 build of the official ntfy 2.38.3 image, running as 1000:1000 on port 8080.",
            }
        path = ROOT / f"{spec['id']}.json"
        path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8", newline="\n")
        print("wrote", path.name)


if __name__ == "__main__":
    main()
