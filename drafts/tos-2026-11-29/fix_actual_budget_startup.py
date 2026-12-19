#!/usr/bin/env python3
"""Low-risk remediation for actual-budget-arm's startup failure.

Evidence from the upstream Dockerfile (fetched this round):
  FROM node:18-bookworm-slim
  ARG USER_UID=1001
  RUN groupadd --gid $USER_GID $USERNAME && useradd --uid $USER_UID ...
  RUN mkdir /data && chown -R ${USERNAME}:${USERNAME} /data

So the image's own data directory belongs to 1001:1001. Running it as
1000:1000 is upstream-incompatible. Switch to 1001:1001, drop the beta flag
(V11), and add a clear note that the platform must chown the bind mount to
1001:1001.
"""
import json
import pathlib

ROOT = pathlib.Path("apps")
POLICY = "https://github.com/HiLinnea/tos-apps/blob/main/PRIVACY-POLICY.md"
APIS = "https://github.com/HiLinnea/tos-apps/blob/main/THIRD-PARTY-APIS.md"


def main():
    for name in ("actual-budget", "actual-budget-arm"):
        path = ROOT / f"{name}.json"
        spec = json.loads(path.read_text(encoding="utf-8"))
        spec["container_user"] = "1001:1001"
        spec["beta"] = False
        spec["start_period"] = "300s"
        old = spec.get("important", {})
        for lang, tail in (
            ("zh-cn",
             "隐私政策：" + POLICY + "；第三方接口：" + APIS + "。"
             "重要：上游镜像的 /data 目录属主是 1001:1001（官方 Dockerfile 建 actual 用户 UID/GID 1001 并 chown /data），"
             "本包据此以 1001:1001 运行。若安装后容器无法启动，请确认平台已把挂载目录属主设为 1001:1001；"
             "先前用 1000:1000 时 aarch64 审核环境出现启动失败。"),
            ("en-us",
             "Privacy policy: " + POLICY + " ; third-party endpoints: " + APIS + ". "
             "Important: the upstream image's /data directory is owned by 1001:1001 (its Dockerfile creates "
             "the actual user with UID/GID 1001 and chowns /data), so this package runs as 1001:1001 to match. "
             "If the container fails to start after installation, verify that the platform chowned the bind "
             "mount to 1001:1001; the previous 1000:1000 build failed to start in the aarch64 review lab."),
        ):
            base = old.get(lang, "")
            # Replace once, idempotently
            marker = POLICY
            if marker not in base:
                old[lang] = tail + " " + base
        spec["important"] = old
        path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8", newline="\n")
        print(name, "-> user 1001:1001, beta=false, start_period=300s")


if __name__ == "__main__":
    main()
