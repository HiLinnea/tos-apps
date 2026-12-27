#!/usr/bin/env python3
"""Read TerraMaster review feedback from QQ Mail via IMAP (read-only).

Credentials come from .tdp/qq-mail.txt (two lines: address, IMAP authorisation
code). The code is never printed and never written to any published file.
Only messages that look like TerraMaster application review feedback are
fetched; everything else stays unread on the server.
"""
import email
from email.header import decode_header
from email.utils import parsedate_to_datetime
import imaplib
import json
from pathlib import Path
import re
import sys
import time

WORKSPACE = Path(__file__).resolve().parents[1]
CRED = WORKSPACE / ".tdp" / "qq-mail.txt"
OUT = WORKSPACE / "napcat-pkg" / "mail"
KEYWORDS = ("terra-master", "terramaster", "review", "审核", "上架", "下架", "应用",
            "app center", "developer", "application", "rejected", "approved",
            "not passed", "条件通过", "撤回", "驳回")


def decode(value):
    if not value:
        return ""
    parts = []
    for text, charset in decode_header(value):
        if isinstance(text, bytes):
            try:
                parts.append(text.decode(charset or "utf-8", "replace"))
            except LookupError:
                parts.append(text.decode("utf-8", "replace"))
        else:
            parts.append(text)
    return "".join(parts)


def connect(addr, code):
    imaplib.Commands["ID"] = ("NONAUTH", "AUTH", "SELECTED")
    mail = imaplib.IMAP4_SSL("imap.qq.com", 993, timeout=60)
    mail.login(addr, code)
    try:
        mail.xatom("ID", '("name" "tos-review-audit" "version" "1.0" "vendor" "tos-review-audit")')
    except Exception as exc:  # QQ sometimes needs no ID; do not fail on it
        print("ID command note:", type(exc).__name__, str(exc)[:80])
    return mail


def list_folders(mail):
    typ, data = mail.list()
    folders = []
    for raw in data or []:
        if not raw:
            continue
        text = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else str(raw)
        m = re.search(r'"(?:\\[^"]*)*"\s+"?([^"]+)"?$', text)
        name = m.group(1) if m else text
        folders.append(name)
    return folders


def all_uids(mail):
    try:
        typ, data = mail.uid("SEARCH", None, "SINCE", "01-Dec-2026")
        if typ != "OK":
            return []
        return [u.decode() for u in (data[0] or b"").split()]
    except Exception as exc:
        print("search failed:", type(exc).__name__, str(exc)[:100])
        return []


def fetch_headers(mail, uids):
    rows = []
    for uid in uids:
        typ, data = mail.uid("FETCH", uid, "(BODY.PEEK[HEADER])")
        if typ != "OK":
            continue
        raw = b""
        for part in data or []:
            if isinstance(part, tuple) and len(part) >= 2:
                raw = part[1]
        if not raw:
            continue
        msg = email.message_from_bytes(raw)
        subject = decode(msg.get("Subject"))
        sender = decode(msg.get("From"))
        date = msg.get("Date", "")
        try:
            dt = parsedate_to_datetime(date).strftime("%Y-%m-%d %H:%M") if date else ""
        except Exception:
            dt = date
        rows.append({"uid": uid, "subject": subject, "from": sender, "date": dt})
    return rows


def is_review_mail(row):
    blob = (row["subject"] + " " + row["from"]).lower()
    if "terra-master.com" in blob or "terramaster.com" in blob:
        return True
    return any(k in blob for k in KEYWORDS)


def main():
    lines = [l.strip() for l in CRED.read_text(encoding="utf-8").splitlines() if l.strip()]
    addr, code = lines[0], lines[1]
    for attempt in range(2):
        try:
            mail = connect(addr, code)
            break
        except Exception as exc:
            print("connect attempt", attempt + 1, "failed:", type(exc).__name__, str(exc)[:120])
            time.sleep(3)
    else:
        raise SystemExit("cannot log in to QQ Mail via IMAP")

    try:
        folders = list_folders(mail)
        print("folders:", len(folders))
        for f in folders[:30]:
            print("   ", f)
        OUT.mkdir(parents=True, exist_ok=True)
        summary = []
        for folder in ("INBOX",):
            typ, _ = mail.select(f'"{folder}"', readonly=True)
            if typ != "OK":
                typ, _ = mail.select(folder, readonly=True)
            uids = all_uids(mail)
            print(f"{folder}: {len(uids)} messages since 2026-12-01")
            rows = fetch_headers(mail, uids)
            for row in rows:
                row["folder"] = folder
                row["review"] = is_review_mail(row)
            summary.extend(rows)
        matches = [r for r in summary if r["review"]]
        print("\nreview-related messages:", len(matches))
        for r in sorted(matches, key=lambda x: x["date"]):
            print(f"   {r['date']:16} | {r['from'][:48]:48} | {r['subject'][:90]}")

        # save full raw messages for the matches
        for r in matches:
            typ, data = mail.uid("FETCH", r["uid"], "(RFC822)")
            if typ != "OK":
                continue
            raw = b""
            for part in data or []:
                if isinstance(part, tuple) and len(part) >= 2:
                    raw = part[1]
            if raw:
                safe_subject = re.sub(r"[^A-Za-z0-9_.-]+", "_", r["subject"])[:60] or "mail"
                path = OUT / f"{r['date'][:10]}_{r['uid']}_{safe_subject}.eml"
                path.write_bytes(raw)
        (OUT / "index.json").write_text(json.dumps(matches, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("\nsaved", len(matches), "messages to", OUT)
    finally:
        try:
            mail.logout()
        except Exception:
            pass


if __name__ == "__main__":
    main()
