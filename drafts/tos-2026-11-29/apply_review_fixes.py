#!/usr/bin/env python3
"""Apply the review findings from the 2026-12-08 reports to four specs.

ntfy (P3/F2/S6/C3):
  * display name collided with four existing "ntfy" listings (limit 2) -> rename
  * NTFY_ATTACHMENT_CACHE_DIR without NTFY_BASE_URL makes ntfy 2.38.3 abort at
    startup with exit 1 -> set NTFY_BASE_URL
  * unauthenticated LAN default -> say so explicitly and give HTTPS guidance
audiobookshelf (F1):
  * the package moved the *container* port with PORT=13378, but the image is
    documented and mapped as container port 80; keep 80 and change the host port
    instead, and probe the same port the health check reports
Both: reference the published privacy policy and third-party API disclosure.
"""
import json
import pathlib

ROOT = pathlib.Path("apps")
POLICY = "https://github.com/HiLinnea/tos-apps/blob/main/PRIVACY-POLICY.md"
APIS = "https://github.com/HiLinnea/tos-apps/blob/main/THIRD-PARTY-APIS.md"

NTFY_ENV = [
    "NTFY_LISTEN_HTTP=:8080",
    "NTFY_BASE_URL=http://${ip}:15853",
    "NTFY_CACHE_FILE=/var/cache/ntfy/cache.db",
    "NTFY_ATTACHMENT_CACHE_DIR=/var/cache/ntfy/attachments",
    "NTFY_CACHE_DURATION=12h",
    "NTFY_BEHIND_PROXY=true",
    "TZ=${TZ:-Asia/Shanghai}",
]

NTFY_IMPORTANT_ZH = (
    "隐私政策：{policy} ；第三方接口披露：{apis} 。"
    "许可证为 Apache-2.0 或 GPL-2.0 双许可,全文随 compose 注释附带。"
    "镜像默认监听 80,本包改用 8080 并以 1000:1000 运行,data 目录(消息缓存与附件)必须允许该用户写入。"
    "NTFY_BASE_URL 已设置为 http://${{ip}}:15853 —— ntfy 在启用附件缓存时缺少该值会直接退出,上一版正是因此启动失败。"
    "本服务默认没有任何访问控制,仅适合可信局域网使用;需要公网访问请自行在前面加反向代理并启用 HTTPS,"
    "并按官方文档开启用户认证(NTFY_AUTH_FILE 与 NTFY_AUTH_DEFAULT_ACCESS=deny-all)。"
    "知道主题名的人即可订阅并发布消息,请勿在不可信网络直接暴露。"
    "消息默认缓存 12 小时,较长内容或附件会占用 data 目录空间。"
    "本包未启用邮件、APNs 或 FCM 转发,推送仅在网页或客户端在线时送达。"
).replace("{policy}", POLICY).replace("{apis}", APIS)

NTFY_IMPORTANT_EN = (
    "Privacy policy: " + POLICY + " ; third-party endpoints: " + APIS + ". "
    "Dual-licensed Apache-2.0 or GPL-2.0, with the full text in the compose comments. "
    "Upstream listens on 80; this package uses 8080 and runs as 1000:1000, so the data folder "
    "(message cache and attachments) must be writable by that user. "
    "NTFY_BASE_URL is set to http://${ip}:15853 because ntfy aborts at startup when an attachment "
    "cache directory is configured without it, which is exactly why the previous version failed to start. "
    "The service has no access control by default and is intended for trusted LAN use only. For exposure "
    "beyond the LAN, put a TLS-terminating reverse proxy in front and enable authentication following the "
    "official documentation (NTFY_AUTH_FILE together with NTFY_AUTH_DEFAULT_ACCESS=deny-all). Anyone who "
    "knows a topic name can subscribe to it and publish to it, so do not expose it to untrusted networks. "
    "Messages are cached for 12 hours here, and larger messages or attachments consume space in the data "
    "folder. Email, APNs and FCM forwarding are not enabled, so notifications only arrive while your page "
    "or client is connected."
)

ABS_IMPORTANT_ZH = (
    "隐私政策：{policy} ；第三方接口披露：{apis} 。"
    "许可证 GPL-3.0,全文随 compose 注释附带。镜像默认监听 80 端口,本包保持容器内 80、把主机端口映射为 18378,"
    "并以 1000:1000 运行(上一个版本尝试用 PORT 改容器端口,导致安装后无法访问,已改回镜像默认端口)。"
    "config 与 metadata 目录必须允许该用户写入。"
    "有声书文件放在应用数据目录的 audiobooks 文件夹,在网页里把资料库指向 /audiobooks。"
    "首次打开 18378 端口创建管理员账号。默认没有 HTTPS,公网使用请加反向代理。"
).replace("{policy}", POLICY).replace("{apis}", APIS)

ABS_IMPORTANT_EN = (
    "Privacy policy: " + POLICY + " ; third-party endpoints: " + APIS + ". "
    "GPL-3.0, with the full text in the compose comments. Upstream listens on container port 80, so this "
    "package keeps 80 inside the container and maps host port 18378 to it, running as 1000:1000. The "
    "previous version tried to move the container port with PORT=13378, which left the service unreachable "
    "after installation; the image default is restored here. Config and metadata must be writable by that "
    "user. Put audio files in the audiobooks folder under the application data directory and point a "
    "library at /audiobooks. Create the admin account on port 18378. There is no HTTPS by default; use a "
    "reverse proxy before exposing it."
)


def update(name, mutate):
    path = ROOT / f"{name}.json"
    spec = json.loads(path.read_text(encoding="utf-8"))
    mutate(spec)
    path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8", newline="\n")
    print("updated", name)


def ntfy(spec, display):
    spec["name"] = display
    spec["env"] = list(NTFY_ENV)
    spec["important"] = {"zh-cn": NTFY_IMPORTANT_ZH, "en-us": NTFY_IMPORTANT_EN}
    spec["descript"] = {
        "zh-cn": "轻量推送通知服务,适合在可信局域网内把告警发到手机或桌面;默认无访问控制,公网使用需自行加 HTTPS 与认证。",
        "en-us": "Lightweight push notifications for a trusted LAN: POST a message and receive it on phones or desktops. No access control by default, so add TLS and authentication before exposing it.",
    }


def abs_spec(spec):
    spec["web_container_port"] = 80
    spec["ports"] = ["18378:80"]
    spec["env"] = ["TZ=${TZ:-Asia/Shanghai}"]
    spec["healthcheck_test"] = ["CMD", "node", "-e",
        "fetch('http://127.0.0.1:80/ping').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"]
    spec["important"] = {"zh-cn": ABS_IMPORTANT_ZH, "en-us": ABS_IMPORTANT_EN}
    spec["release_note"] = {
        "zh-cn": "基于 Audiobookshelf 2.38.0 官方镜像;容器内保持镜像默认的 80 端口,主机映射 18378;以 1000:1000 运行。",
        "en-us": "Official Audiobookshelf 2.38.0 image. The container keeps the image default port 80 and maps host 18378; runs as 1000:1000.",
    }


def main():
    update("ntfy", lambda s: ntfy(s, "ntfy (Linnea)"))
    update("ntfy-arm", lambda s: ntfy(s, "ntfy ARM (Linnea)"))
    update("linnea-audiobookshelf", abs_spec)
    update("audiobookshelf-arm", abs_spec)


if __name__ == "__main__":
    main()
