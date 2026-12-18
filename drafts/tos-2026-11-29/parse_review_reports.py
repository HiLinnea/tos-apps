#!/usr/bin/env python3
"""Parse TerraMaster review report HTML files into a compact summary (robust)."""
import json
import pathlib
import re


def clean(text):
    text = re.sub(r"<[^>]+>", "", text)
    for a, b in (("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&mdash;", "-"),
                 ("&middot;", "·"), ("&nbsp;", " "), ("&quot;", '"')):
        text = text.replace(a, b)
    text = re.sub(r"&#(\d+);", lambda m: chr(int(m.group(1))), text)
    return " ".join(text.split())


def parse(path):
    raw = path.read_text(encoding="utf-8", errors="replace")
    out = {"file": path.name}
    m = re.search(r"Report date:[^<]*<span[^>]*>([^<]+)</span>", raw)
    out["date"] = m.group(1) if m else None
    m = re.search(r'<div class="verdict-box">.*?<div class="val">(.*?)</div>', raw, re.S)
    out["verdict"] = clean(m.group(1)) if m else None

    info = {}
    for label in ("Application name", "Application ID", "Version", "Package type", "Architecture",
                  "Developer", "Package SHA-256", "Ticket reference"):
        m = re.search(r"<td>" + re.escape(label) + r'</td>(?:<td[^>]*>)?(.*?)</td>', raw, re.S)
        if m:
            info[label] = clean(m.group(1))
    # Package SHA-256 sits in a class="muted" td after a span; take 64-hex anywhere
    m = re.search(r"\b([0-9a-f]{64})\b", raw)
    if m:
        info["sha256"] = m.group(1)
    out["info"] = info

    out["selftest"] = clean(re.search(r"Package <span[^>]*>self-test</span></td><td>(.*?)</td>", raw, re.S).group(1)) if re.search(r"Package <span[^>]*>self-test</span></td><td>(.*?)</td>", raw, re.S) else None
    m = re.search(r"Installation / <span[^>]*>start-up</span></td><td>(.*?)</td>", raw, re.S)
    out["install"] = clean(m.group(1)) if m else None
    m = re.search(r"Vulnerability scan \(CVE\)</td><td>(.*?)</td>", raw, re.S)
    out["cve"] = clean(m.group(1)) if m else None

    findings = []
    m = re.search(r"<h2>3\.(.*?)</table>", raw, re.S)
    if m:
        section = m.group(1)
        for row in re.findall(r"<tr>(.*?)</tr>", section, re.S):
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
            if len(cells) >= 7:
                findings.append({
                    "no": clean(cells[0]), "code": clean(cells[1]), "category": clean(cells[2]),
                    "item": clean(cells[3]), "issue": clean(cells[4]),
                    "source": clean(cells[5]), "remediation": clean(cells[6]),
                })
    out["findings"] = findings
    return out


def main():
    d = pathlib.Path("F:/下载")
    files = sorted(d.glob("*Review_Report*.html"))
    results = []
    for f in files:
        try:
            results.append(parse(f))
        except Exception as exc:
            results.append({"file": f.name, "error": f"{type(exc).__name__}: {exc}"})
    out = pathlib.Path(__file__).resolve().parent.parent / "review-reports-summary.json"
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for r in results:
        if r.get("error"):
            print("ERR", r["file"], r["error"][:80]); continue
        i = r["info"]
        print(f"\n### {r['file']}")
        print(f"   {r['date']} | {r['verdict']} | {i.get('Application ID')} {i.get('Architecture')} v{i.get('Version')}")
        print(f"   selftest={r['selftest']} | install={r['install']} | cve={r['cve']}")
        for f in r["findings"]:
            issue = f["issue"] if f["issue"] not in ("—", "-", "") else ""
            print(f"   [{f['code']}] {f['item']}" + (f" :: {issue[:220]}" if issue else ""))
    print("\nfiles parsed:", len(results))


if __name__ == "__main__":
    main()
