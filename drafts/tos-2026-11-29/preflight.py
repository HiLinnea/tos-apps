#!/usr/bin/env python3
"""TOS 7 Docker 应用包本地预检 (依据 TOS 7 开发指南 第 4/8/9/16/20 章 + Agent API 校验规则).

用法:
  python preflight.py <包目录> [--tar <appid>.tar.gz]

退出码 0 = 全部通过, 1 = 有阻塞项。
"""
import json
import os
import re
import sys
import tarfile

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ERRORS = []
WARNS = []
OKS = []


def err(m):
    ERRORS.append(m)


def warn(m):
    WARNS.append(m)


def ok(m):
    OKS.append(m)


CATEGORIES = {
    "Audio_Video_Entertainment", "Photography_Video", "Backup_Sync", "Development_Tools",
    "Utilities", "Web_Services", "Security", "Download", "Driver", "Artificial_Intelligence",
}
RESERVED_PORTS = {22, 80, 443, 445, 3306, 5050, 5432, 6379, 8181, 8443}
LANG_ORDER = [
    "zh-cn", "zh-hk", "en-us", "ko-kr", "ja-jp", "de-de", "fr-fr", "it-it", "es-es", "hu-hu",
    "pl-pl", "tr-tr", "ru-ru", "pt-pt", "cs-cz", "da-dk", "nl-nl", "nb-no", "sv-se", "el-gr",
    "ro-ro", "th-th", "vi-vn", "id-id", "ar-sa", "he-il",
]
LANG_REQUIRED_14 = LANG_ORDER[:14]

CFG_REQUIRED = ["id", "icon", "publisher", "exec", "version", "help", "category",
                "platform", "application_type", "user"]


def _has_comment_outside_strings(txt):
    """JSON 里 // 与 /* 只在字符串外才算注释（http:// 在字符串内是合法的）。"""
    out = []
    in_str = False
    esc = False
    for ch in txt:
        if in_str:
            out.append(" ")
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
            out.append(" ")
            continue
        out.append(ch)
    stripped = "".join(out)
    return "//" in stripped or "/*" in stripped


def read_text(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    if b"\r\n" in raw:
        err(f"{os.path.basename(path)}: 含 CRLF 行尾，必须为 LF")
    else:
        ok(f"{os.path.basename(path)}: 行尾为 LF")
    return raw.decode("utf-8-sig")


def check_dir(d):
    files = sorted(f for f in os.listdir(d) if os.path.isfile(os.path.join(d, f)))
    subdirs = [x for x in os.listdir(d) if os.path.isdir(os.path.join(d, x))]
    if subdirs:
        err(f"包根目录不应有子目录: {subdirs}")

    # 1. config.ini
    cfg_path = os.path.join(d, "config.ini")
    if not os.path.isfile(cfg_path):
        err("缺少 config.ini")
        return None
    txt = read_text(cfg_path)
    if _has_comment_outside_strings(txt):
        err("config.ini 含注释（JSON 不允许注释，模板里的 // 注释必须删掉）")
    try:
        cfg = json.loads(txt)
    except Exception as exc:
        err(f"config.ini 不是合法 JSON: {exc}")
        return None
    ok("config.ini: JSON 可解析")

    appid = cfg.get("id", "")
    for k in CFG_REQUIRED:
        v = cfg.get(k)
        if v is None or v == "" or (isinstance(v, list) and not v):
            err(f"config.ini 必填字段缺失或为空: {k}")
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,49}", appid or ""):
        err(f"id 不合法（小写字母/数字/连字符，字母开头，≤50）: {appid!r}")
    if (appid or "").startswith("tos"):
        err("id 不能以保留前缀 tos 开头")
    if appid in {"docker", "bin", "var", "api", "usr", "root", "admin", "system", "service"}:
        err(f"id 使用了被禁用的通用系统关键字: {appid}")
    if cfg.get("icon") != f"/images/icons/{appid}.svg":
        err(f"icon 必须为 /images/icons/{appid}.svg，实际 {cfg.get('icon')!r}")
    if cfg.get("application_type") != "docker":
        err("application_type 必须为 docker")
    if cfg.get("platform") not in ("x86_64", "aarch64"):
        err(f"platform 必须为 x86_64 或 aarch64，实际 {cfg.get('platform')!r}")
    ver = cfg.get("version", "")
    if not re.fullmatch(r"\d+(\.\d+){0,2}", str(ver)):
        err(f"version 必须为 1-3 段数字（如 4.18.42），实际 {ver!r}")
    cats = cfg.get("category") or []
    if len(cats) > 3:
        err(f"category 最多 3 个，实际 {len(cats)}")
    bad = [c for c in cats if c not in CATEGORIES]
    if bad:
        err(f"category 含未定义分类: {bad}")
    if "DockerEngine" not in (cfg.get("depend") or []):
        err("docker 应用 depend 必须包含 DockerEngine")
    if cfg.get("compose_project") != appid:
        warn(f"compose_project ({cfg.get('compose_project')!r}) 建议等于 id ({appid!r})")
    if cfg.get("user") in (None, "", "root", "0"):
        err("user 必须是平台侧非 root 系统用户名")
    # docker + UI: 必须 open_path=true + path http://${ip}:port, 且不得带 type
    if "type" in cfg:
        err("type 字段与 open_path 互斥；docker WebUI 应用不要写 type")
    if cfg.get("open_path") is not True:
        err("Docker 有 UI 的应用必须 open_path: true（tool-C23）")
    path = cfg.get("path", "")
    m = re.fullmatch(r"http://\$\{ip\}:(\d+)", str(path))
    if not m:
        err(f"path 必须为 http://${{ip}}:<port> 形式，实际 {path!r}")
        web_port = None
    else:
        web_port = int(m.group(1))
        if web_port in RESERVED_PORTS:
            err(f"path 端口 {web_port} 属系统保留端口")
    ok(f"config.ini: id={appid} version={ver} platform={cfg.get('platform')}")

    # 2. lang
    lang_path = os.path.join(d, f"{appid}.lang")
    if not os.path.isfile(lang_path):
        err(f"缺少 {appid}.lang")
    else:
        ltxt = read_text(lang_path)
        sections = {}
        cur = None
        for line in ltxt.replace("\r\n", "\n").split("\n"):
            s = line.strip()
            if not s or s.startswith("#") or s.startswith(";"):
                continue
            if s.startswith("[") and s.endswith("]"):
                cur = s[1:-1].strip()
                sections[cur] = {}
            elif "=" in s and cur:
                k, v = s.split("=", 1)
                sections[cur][k.strip()] = v.strip().strip('"')
        missing14 = [c for c in LANG_REQUIRED_14 if c not in sections]
        if missing14:
            err(f"lang 缺少 TOS 7.0 必需的 14 个语言段: {missing14}")
        missing26 = [c for c in LANG_ORDER if c not in sections]
        if missing26:
            warn(f"lang 未覆盖全部 26 语言（TOS 7.1 要求，非阻塞）: {missing26}")
        for code, kv in sections.items():
            for f in ("name", "auth", "descript"):
                if not kv.get(f, "").strip():
                    err(f"lang [{code}] 的 {f} 为空")
            extra = set(kv) - {"name", "auth", "descript", "release_note", "important"}
            if extra:
                warn(f"lang [{code}] 含非标准字段: {sorted(extra)}")
        if not missing14:
            ok(f"lang: {len(sections)} 个语言段，14 个必需段齐全")

    # 3. icon
    svg_path = os.path.join(d, f"{appid}.svg")
    if not os.path.isfile(svg_path):
        err(f"缺少 {appid}.svg")
    else:
        size = os.path.getsize(svg_path)
        stxt = read_text(svg_path)
        if size > 50 * 1024:
            err(f"图标 {size} 字节，超过 50KB 上限")
        tags = re.findall(r"<\s*([A-Za-z][\w:.-]*)", stxt)
        if len(tags) > 50:
            err(f"图标起始标签数 {len(tags)} 超过 50")
        low = stxt.lower()
        for bad_tag in ("script", "foreignobject", "iframe", "object", "embed"):
            if re.search(rf"<\s*(\w+:)?{bad_tag}\b", low):
                err(f"图标含被禁止的元素: {bad_tag}")
        if re.search(r"\bon[a-z]+\s*=", low):
            err("图标含 on* 事件属性")
        for proto in ("javascript:", "vbscript:", "file:", "ftp:", "about:", "blob:"):
            if proto in low:
                err(f"图标引用含被禁止的协议: {proto}")
        if "<!doctype" in low or "<!entity" in low:
            err("图标含 DOCTYPE/ENTITY")
        if re.search(r"<\?(?!xml\b)", low):
            err("图标含非 <?xml?> 的处理指令")
        if not ERRORS or not any(appid in e for e in ERRORS):
            ok(f"icon: {size} 字节，{len(tags)} 个标签，无危险元素")

    # 4. compose
    comp_path = os.path.join(d, "docker-compose.yml")
    if not os.path.isfile(comp_path):
        err("缺少 docker-compose.yml")
        return cfg
    ctxt = read_text(comp_path)
    clow = ctxt.lower()
    if not re.search(r'^version:\s*["\']?3\.(8|9|[1-9]\d)', ctxt, re.M):
        warn("compose 未声明 3.8+ 的 version")
    if re.search(r":latest\b", ctxt):
        err("镜像不得使用 :latest，必须锁定具体版本 tag")
    if "privileged" in clow:
        err("compose 出现 privileged（严禁）")
    if "network_mode" in clow and "host" in clow:
        err("compose 出现 network_mode: host（严禁）")
    if not re.search(r"^\s{4}user:\s*\S+", ctxt, re.M):
        err("compose 必须为非 root 容器用户设置 user: \"uid:gid\"")
    if not re.search(r"restart:\s*unless-stopped", ctxt):
        err("restart 应为 unless-stopped")
    if not re.search(rf"container_name:\s*{re.escape(appid)}\b", ctxt):
        err(f"container_name 必须等于应用 id ({appid})")
    if "healthcheck" not in clow:
        err("每个 service 必须有 healthcheck")
    if "x-app-meta" not in ctxt:
        err("WebUI 应用必须提供顶层 x-app-meta")
    elif web_port:
        mm = re.search(r"x-app-meta:[\s\S]*?port:\s*(\d+)", ctxt)
        if mm and int(mm.group(1)) != web_port:
            err(f"x-app-meta.web.port ({mm.group(1)}) 与 config.ini path 端口 ({web_port}) 不一致")

    # 端口（只在 ports: 区块内取样，避免把 user: "1000:1000" 误判为端口）
    host_ports = []
    in_ports = False
    for line in ctxt.split("\n"):
        if re.match(r"^\s*ports:\s*$", line):
            in_ports = True
            continue
        if in_ports:
            mm = re.match(r'^\s*-\s*"?(\d+):(\d+)"?\s*$', line)
            if mm:
                host_ports.append(int(mm.group(1)))
                continue
            if line.strip() == "":
                continue
            in_ports = False
    if not host_ports:
        warn("compose 未发现 host:container 端口映射")
    for p in host_ports:
        if p in RESERVED_PORTS:
            err(f"host 端口 {p} 属系统保留端口")
        elif not (8000 <= p <= 19999) and not (49152 <= p <= 65535):
            warn(f"host 端口 {p} 不在推荐区间 8000-19999 / 49152-65535")

    # volumes/ports 序列内不得有注释
    lines = ctxt.split("\n")
    in_seq = False
    for line in lines:
        if re.match(r"^\s*(volumes|ports):\s*$", line):
            in_seq = True
            continue
        if in_seq:
            if re.match(r"^\s*-\s", line):
                if "#" in line:
                    err("volumes/ports 序列内出现注释（会触发平台 compose 解析问题）")
                continue
            if line.strip() == "":
                continue
            in_seq = False
    if "/Volume*" in ctxt:
        err("compose 出现 /Volume* 通配（平台不解析，严禁）")
    ok(f"compose: 端口 {host_ports}，镜像 {re.search(r'image: *(\S+)', ctxt).group(1) if re.search(r'image: *(\S+)', ctxt) else '?'}")

    # 5. 文件集合
    expected = sorted(["config.ini", f"{appid}.lang", f"{appid}.svg", "docker-compose.yml"])
    if files != expected:
        err(f"包内文件必须恰好是 {expected}，实际 {files}")
    else:
        ok("包内文件恰好 4 个且命名正确")
    return cfg


def check_tar(tar_path, appid):
    if not os.path.isfile(tar_path):
        err(f"tar 不存在: {tar_path}")
        return
    with tarfile.open(tar_path, "r:gz") as tf:
        members = tf.getmembers()
    names = [m.name for m in members]
    if any(m.isdir() for m in members):
        err("tar 内不应包含目录条目（4 个文件放在归档根）")
    extra = [n for n in names if "/" in n]
    if extra:
        err(f"tar 内有位于子目录的条目: {extra}")
    expected = sorted(["config.ini", f"{appid}.lang", f"{appid}.svg", "docker-compose.yml"])
    if sorted(names) != expected:
        err(f"tar 内容必须恰好是 {expected}，实际 {sorted(names)}")
    else:
        ok(f"tar: 恰好 4 个文件，{os.path.getsize(tar_path)} 字节")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    d = sys.argv[1]
    tar_path = None
    if "--tar" in sys.argv:
        tar_path = sys.argv[sys.argv.index("--tar") + 1]
    cfg = check_dir(d)
    if tar_path and cfg:
        check_tar(tar_path, cfg.get("id"))
    print("=== PASS ===")
    for m in OKS:
        print("  [ok]   " + m)
    if WARNS:
        print("=== WARN (非阻塞) ===")
        for m in WARNS:
            print("  [warn] " + m)
    if ERRORS:
        print("=== FAIL (阻塞) ===")
        for m in ERRORS:
            print("  [err]  " + m)
        return 1
    print("\n结论: 通过预检")
    return 0


if __name__ == "__main__":
    sys.exit(main())
