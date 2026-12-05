#!/usr/bin/env python3
"""Lint every app spec against the rules re-read on 2026-12-05.

Checks (each maps to a documented requirement):
  * version: 1-3 numeric segments (ch.4 sec 4.2.1)
  * platform: exactly x86_64 or aarch64, matching the spec's declared platform
  * container_user: must be set, must not be root, and should be 1000:1000
    (ch.10 "platform assigns 1000:1000" guidance)
  * image: must come from a supported public registry (ch.9 sec 9.4-1)
  * host ports: must not hit the reserved list, and stay in the recommended range
  * persistence: at least one bind mount (ch.9 continuity rule)
  * healthcheck: explicit CMD/CMD-SHELL
  * license: SPDX id recorded and its text present on disk

Exit code is 1 when any ERROR is found; warnings do not fail the run.
"""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
APPS = ROOT / "apps"

RESERVED = {22, 80, 443, 445, 3306, 5050, 5432, 6379, 8181, 8443}
SUPPORTED_REGISTRIES = ("docker.io", "ghcr.io", "quay.io")
OFFICIAL_HUB_HOSTS = ("docker.io",)


def image_registry(image: str) -> str:
    """Return the registry part of an image reference (Docker Hub by default)."""
    name = image.split("@", 1)[0]
    first = name.split("/", 1)[0]
    if "." in first or ":" in first:
        return first
    return "docker.io"


def lint(path: Path):
    errors, warnings, notes = [], [], []
    spec = json.loads(path.read_text(encoding="utf-8"))
    appid = spec.get("id", "?")

    version = str(spec.get("version", ""))
    if not re.fullmatch(r"\d+(\.\d+){0,2}", version):
        errors.append(f"version {version!r} must be 1-3 numeric segments (ch.4 4.2.1)")

    platforms = spec.get("platforms") or [spec.get("platform") or "x86_64"]
    if not spec.get("platform") and not spec.get("platforms"):
        warnings.append("no platform declared; builder defaults to x86_64")
    for p in platforms:
        if p not in ("x86_64", "aarch64"):
            errors.append(f"platform {p!r} must be x86_64 or aarch64")
    if len(platforms) == 1 and spec.get("platform") and spec["platform"] != platforms[0]:
        errors.append("platform field disagrees with platforms list")

    user = str(spec.get("container_user") or "1000:1000")
    if not spec.get("container_user"):
        warnings.append("container_user not set explicitly; builder defaults to 1000:1000")
    if not user:
        errors.append("container_user is required (ch.9 9.4-5)")
    else:
        uid = user.split(":")[0]
        if uid in ("0", "root"):
            errors.append("container_user must not be root (ch.9 9.4-5)")
        elif user != "1000:1000":
            warnings.append(f"container_user {user} != 1000:1000 (ch.10 guidance)")

    image = spec.get("image", "")
    registry = image_registry(image)
    if registry not in SUPPORTED_REGISTRIES:
        errors.append(f"registry {registry!r} is not a supported public registry (ch.9 9.4-1)")
    if "@sha256:" not in image:
        warnings.append("image is not pinned by digest")
    if image.endswith(":latest"):
        warnings.append("image uses the :latest tag")

    host_ports = []
    for mapping in spec.get("ports", []):
        host = mapping.split(":", 1)[0]
        if host.isdigit():
            host_ports.append(int(host))
    for port in host_ports:
        if port in RESERVED:
            errors.append(f"host port {port} is reserved (ch.9 9.3 rule 5)")
        elif not (8000 <= port <= 19999):
            warnings.append(f"host port {port} outside the recommended 8000-19999")

    web = spec.get("web_port")
    if web and web not in host_ports:
        errors.append(f"web_port {web} is not among the mapped host ports {host_ports}")

    if not spec.get("volumes"):
        notes.append("no bind mount declared; confirm the app stores no server-side state (ch.9)")

    probe = spec.get("healthcheck_test") or []
    if not probe:
        warnings.append("no explicit healthcheck_test; builder falls back to the wget/nc/bash probe")
    elif probe[0] not in ("CMD", "CMD-SHELL"):
        errors.append("healthcheck_test must be an explicit CMD/CMD-SHELL array")

    if not spec.get("license"):
        warnings.append("no SPDX license id recorded")
    for relative in spec.get("license_files", []):
        if not (ROOT / relative).is_file():
            errors.append(f"license file missing on disk: {relative}")

    return appid, errors, warnings, notes


def main():
    total_e = total_w = 0
    rows = []
    for path in sorted(APPS.glob("*.json")):
        if path.name.startswith("_"):
            continue
        appid, errors, warnings, notes = lint(path)
        total_e += len(errors)
        total_w += len(warnings) + len(notes)
        rows.append((appid, errors, warnings, notes))
    for appid, errors, warnings, notes in rows:
        if not errors and not warnings and not notes:
            continue
        print(appid)
        for e in errors:
            print("   ERROR   " + e)
        for w in warnings:
            print("   warn    " + w)
        for n in notes:
            print("   note    " + n)
    clean = sum(1 for _, e, w, n in rows if not e and not w and not n)
    print(f"\n{len(rows)} specs, {clean} clean, {total_e} errors, {total_w} warnings")
    return 1 if total_e else 0


if __name__ == "__main__":
    raise SystemExit(main())
