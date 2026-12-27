#!/usr/bin/env python3
"""Fix Koishi D18: the upstream entrypoint chowns /koishi to root and fails under 1000:1000.

Replace it with an equivalent bootstrap script without the chown, give the
process a writable HOME, and add the published privacy-policy references that
the review asked for (C3/C4/C8).
"""
import json
import pathlib

ROOT = pathlib.Path("apps")
POLICY = "https://github.com/HiLinnea/tos-apps/blob/main/PRIVACY-POLICY.md"
APIS = "https://github.com/HiLinnea/tos-apps/blob/main/THIRD-PARTY-APIS.md"

ZH_ADD = (" 本次修复：上游 entrypoint 的 chown -R root:root /koishi 在 1000:1000 下必然报 Operation not permitted 导致容器重启循环，"
          "本包改用等价的启动脚本（仅去掉该 chown，保留首次解压 boilerplate 与监听 0.0.0.0），并设置 HOME=/koishi。"
          "隐私政策：" + POLICY + " ；第三方接口披露：" + APIS + "。")
EN_ADD = (" Fix: the upstream entrypoint runs chown -R root:root /koishi, which fails with EPERM as 1000:1000 and made the "
          "container restart in a loop. This package uses an equivalent bootstrap that only drops that chown (first-run "
          "unzip of the boilerplate and the 0.0.0.0 listen tweak are kept) and sets HOME=/koishi. "
          "Privacy policy: " + POLICY + " ; third-party endpoints: " + APIS + ".")


def main():
    for name in ("koishi", "koishi-arm"):
        p = ROOT / f"{name}.json"
        spec = json.loads(p.read_text(encoding="utf-8"))
        spec["entrypoint_script_file"] = "scripts/koishi-entrypoint.sh"
        env = spec.get("env") or []
        if "HOME=/koishi" not in env:
            env.append("HOME=/koishi")
        spec["env"] = env
        spec["beta"] = False
        spec["container_user"] = "1000:1000"
        imp = spec.get("important", {})
        for lang, add in (("zh-cn", ZH_ADD), ("en-us", EN_ADD)):
            cur = imp.get(lang, "")
            if POLICY not in cur:
                imp[lang] = cur + add
        spec["important"] = imp
        p.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print("updated", name)


if __name__ == "__main__":
    main()
