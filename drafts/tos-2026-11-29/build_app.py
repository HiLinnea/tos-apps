#!/usr/bin/env python3
"""按 spec 生成 TOS 7 Docker 应用包并自检。

用法:
  python build_app.py apps/<appid>.json          # 生成 pkg/<appid>/{4 文件} 与 pkg/<appid>.tar.gz
  python build_app.py apps/*.json --all          # 批量

spec 字段见 apps/_template.json。
"""
import argparse
import glob
import gzip
import re
import json
import os
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import preflight  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

LANG_ORDER = preflight.LANG_ORDER
SUPPORTED_PLATFORMS = ("x86_64", "aarch64")


def w(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def pick(d, lang, fallback="en-us"):
    """按语言取文案，缺失回落到 en-us。"""
    if not isinstance(d, dict):
        return d or ""
    return d.get(lang) or d.get(fallback) or ""


def build_config(spec):
    appid = spec["id"]
    cfg = {
        "id": appid,
        "icon": f"/images/icons/{appid}.svg",
        "publisher": spec.get("publisher", "Linnea"),
        "path": f"http://${{ip}}:{spec['web_port']}",
        "exec": True,
        "open_path": True,
        "resize": True,
        "maxmin": True,
        "width": 0,
        "height": 0,
        "help": spec["help"],
        "version": spec["version"],
        "beta": bool(spec.get("beta", False)),
        "low_version": spec.get("low_version", "TOS7.0"),
        "category": spec["category"],
        "depend": ["DockerEngine"] + [d for d in spec.get("extra_depend", [])],
        "relation": ["docker", "DockerEngine"],
        "platform": spec.get("platform", "x86_64"),
        "application_type": "docker",
        "system_id": "",
        "package": "",
        "compose_project": appid,
        "user": appid,
        "allow_open_in_mobile": False,
    }
    return json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"


def lang_value(text):
    """Flatten a value for the TOS .lang format.

    Two hazards are handled here, both confirmed against the platform:

    * JSON-style quoting leaks into the store listing, so values stay plain;
    * the platform's .lang parser treats `;` and `#` as the start of a comment
      and silently truncates the rest of the value. Every release note that
      contained a semicolon was stored cut off at it, so those characters are
      replaced with safe equivalents instead of being escaped.
    """
    flat = " ".join(str(text).replace("\r", "\n").split("\n")).strip()
    flat = flat.replace(";", ",").replace("#", "\uff03")
    return flat


def build_lang(spec):
    appid = spec["id"]
    name = spec.get("name", appid)
    lines = [
        "# TOS 7 multilingual file",
        f"# file name MUST be: {appid}.lang",
        "",
    ]
    for lang in LANG_ORDER:
        descript = pick(spec.get("descript"), lang)
        rel = pick(spec.get("release_note"), lang)
        imp = pick(spec.get("important"), lang)
        lines.append(f"[{lang}]")
        for key, value in (
            ("name", name), ("auth", spec.get("publisher", "Linnea")),
            ("descript", descript), ("release_note", rel), ("important", imp),
        ):
            lines.append(f"{key} = {lang_value(value)}")
        lines.append("")
    return "\n".join(lines)


def build_svg(spec):
    appid = spec["id"]
    accent = spec.get("accent", "#2563EB")
    glyph = spec.get("glyph", appid[:1].upper())
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <rect width="512" height="512" rx="112" fill="#0F1B2D"/>
  <rect x="56" y="56" width="400" height="400" rx="84" fill="{accent}"/>
  <text x="256" y="256" text-anchor="middle" dominant-baseline="central" font-family="Helvetica, Arial, sans-serif" font-size="{spec.get('font_size', 200)}" font-weight="700" fill="#FFFFFF">{glyph}</text>
</svg>
"""


def packaging_text(relative):
    path = os.path.realpath(os.path.join(HERE, relative))
    if os.path.commonpath([os.path.realpath(HERE), path]) != os.path.realpath(HERE):
        raise ValueError("Referenced text files must stay inside the packaging directory")
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def build_compose(spec):
    appid = spec["id"]
    web_container_port = spec["web_container_port"]
    notices = []
    if spec.get("license"):
        notices.extend([
            f"SPDX-License-Identifier (upstream application): {spec['license']}",
            f"Upstream source: {spec['source_url']}",
            f"TOS packaging source: {spec['packaging_source_url']}",
            spec.get("attribution", ""),
            "Deployment wrapper only; upstream application binaries are unmodified.",
            "Upstream license text follows; dependency notices remain in the upstream image/source.",
        ])
        for relative in spec.get("license_files", []):
            notices.extend(packaging_text(relative).splitlines())
    out = ["# " + line for line in notices]
    out += ['version: "3.8"', "", "services:", f"  {appid}:",
           f"    image: {spec['image']}",
           f"    container_name: {appid}",
           "    restart: unless-stopped",
           f'    user: "{spec.get("container_user", "1000:1000")}"']
    if spec.get("entrypoint_script_file"):
        if spec.get("entrypoint"):
            raise ValueError("Use either entrypoint or entrypoint_script_file")
        script = packaging_text(spec['entrypoint_script_file'])
        # Compose $$ becomes a literal $ for the container shell, not host env.
        entrypoint = ["/bin/sh", "-ec", script.replace("$", "$$"), f"tos-{appid}"]
        out.append("    entrypoint: " + json.dumps(entrypoint))
    for key in ("entrypoint", "command", "cap_drop", "security_opt"):
        if spec.get(key):
            out.append(f"    {key}: {json.dumps(spec[key])}")
    out.append("    ports:")
    for p in spec["ports"]:
        out.append(f'      - "{p}"')
    if spec.get("volumes"):
        out.append("    volumes:")
        for v in spec["volumes"]:
            out.append(f"      - {v}")
    env = list(spec.get("env") or [])
    if not any(e.startswith("TZ=") for e in env):
        env.insert(0, "TZ=${TZ:-Asia/Shanghai}")
    out.append("    environment:")
    for e in env:
        out.append(f"      - {e}")
    # healthcheck：容器内探测 WebUI 端口，多种工具兜底
    probe = (f"wget -q -O /dev/null http://127.0.0.1:{web_container_port}/ "
             f"|| nc -z 127.0.0.1 {web_container_port} "
             f"|| timeout 2 bash -c '</dev/tcp/127.0.0.1/{web_container_port}' || exit 1")
    out.append("    healthcheck:")
    test = spec.get("healthcheck_test", ["CMD-SHELL", probe])
    if not isinstance(test, list) or len(test) < 2 or test[0] not in {"CMD", "CMD-SHELL"}:
        raise ValueError("healthcheck_test must be an explicit CMD/CMD-SHELL array")
    out.append("      test: " + json.dumps(test))
    out.append("      interval: 30s")
    out.append("      timeout: 8s")
    out.append("      retries: 3")
    out.append(f"      start_period: {spec.get('start_period', '120s')}")
    out.append("")
    out.append("x-app-meta:")
    out.append("  web:")
    out.append(f"    port: {spec['web_port']}")
    out.append("    protocol: http")
    return "\n".join(out) + "\n"


def build_one(spec_path, platform=None):
    with open(spec_path, "r", encoding="utf-8") as fh:
        spec = json.load(fh)
    appid = spec["id"]
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,49}", appid):
        raise ValueError("Invalid application id; refusing filesystem changes")
    platforms = spec.get("platforms") or [spec.get("platform", "x86_64")]
    if platform is None and len(platforms) == 1:
        platform = platforms[0]
    if platform is not None:
        if platform not in platforms:
            raise ValueError(f"{platform} is not declared in this spec's platforms")
        spec["platform"] = platform
    elif len(platforms) > 1:
        raise ValueError("Multiple platforms require an explicit platform argument")
    suffix = f"-{platform}" if len(platforms) > 1 else ""
    root = os.path.realpath(os.path.join(HERE, "pkg"))
    d = os.path.join(root, appid + suffix)
    if os.path.realpath(d) != d:
        raise ValueError("Refusing a redirected output directory")
    os.makedirs(d, exist_ok=True)
    expected = {"config.ini", f"{appid}.lang", f"{appid}.svg", "docker-compose.yml"}
    if set(os.listdir(d)) - expected:
        raise ValueError("Unexpected output files; refusing to remove user data")
    for name in expected:
        p = os.path.join(d, name)
        if os.path.lexists(p) and (not os.path.isfile(p) or os.path.islink(p)):
            raise ValueError("Refusing redirected or non-file output")

    w(os.path.join(d, "config.ini"), build_config(spec))
    w(os.path.join(d, f"{appid}.lang"), build_lang(spec))
    w(os.path.join(d, f"{appid}.svg"), build_svg(spec))
    w(os.path.join(d, "docker-compose.yml"), build_compose(spec))

    tar_path = os.path.join(root, f"{appid}{suffix}.tar.gz")
    if os.path.islink(tar_path):
        raise ValueError("Refusing a redirected archive path")
    with open(tar_path, "wb") as archive, gzip.GzipFile(filename="", mode="wb", fileobj=archive, mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tf:
            for name in ["config.ini", f"{appid}.lang", f"{appid}.svg", "docker-compose.yml"]:
                p = os.path.join(d, name)
                ti = tf.gettarinfo(p, arcname=name)
                ti.uid = ti.gid = 0
                ti.uname = ti.gname = "root"
                ti.mode = 0o644
                ti.mtime = 0
                with open(p, "rb") as fh:
                    tf.addfile(ti, fh)

    preflight.ERRORS.clear()
    preflight.WARNS.clear()
    preflight.OKS.clear()
    preflight.check_dir(d)
    preflight.check_tar(tar_path, appid)
    status = "PASS" if not preflight.ERRORS else "FAIL"
    print(f"\n=== {appid}: {status}  ({os.path.getsize(tar_path)} bytes) ===")
    for m in preflight.WARNS:
        print("  [warn] " + m)
    for m in preflight.ERRORS:
        print("  [err]  " + m)
    return status == "PASS"


def main():
    parser = argparse.ArgumentParser(description="Build TOS 7 Docker packages from specs")
    parser.add_argument("specs", nargs="*", help="spec json files")
    parser.add_argument("--all", action="store_true", help="build every apps/*.json")
    parser.add_argument("--platform", choices=SUPPORTED_PLATFORMS, help="build one declared architecture")
    options = parser.parse_args()
    specs = list(options.specs)
    if options.all:
        specs = sorted(glob.glob(os.path.join(HERE, "apps", "*.json")))
    if not specs:
        print(__doc__)
        return 1
    results = {}
    for spec_path in specs:
        with open(spec_path, "r", encoding="utf-8") as fh:
            spec = json.load(fh)
        declared = spec.get("platforms") or [spec.get("platform", "x86_64")]
        targets = [options.platform] if options.platform else declared
        for target in targets:
            if target not in declared:
                raise SystemExit(f"{spec_path} does not declare platform {target}")
            label = f"{spec_path} [{target}]"
            results[label] = build_one(spec_path, target)
    bad = [k for k, v in results.items() if not v]
    print(f"\n汇总: {len(results) - len(bad)} 通过 / {len(bad)} 失败")
    for b in bad:
        print("  失败: " + b)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
