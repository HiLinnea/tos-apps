#!/usr/bin/env python3
"""Decode saved review emails: summarize verdicts and extract on-hold reasons."""
import email
from email import policy
from email.utils import parsedate_to_datetime
import html as htmllib
import json
from pathlib import Path
import re

MAIL = Path(__file__).resolve().parent / "mail"


def text_of(msg):
    parts = []
    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            if ctype in ("text/plain", "text/html"):
                try:
                    parts.append(part.get_content())
                except Exception:
                    pass
    else:
        try:
            parts.append(msg.get_content())
        except Exception:
            pass
    text = "\n".join(parts)
    if "<html" in text.lower() or "<div" in text.lower():
        text = re.sub(r"(?is)<(script|style).*?</\1>", " ", text)
        text = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</tr>|</li>|</h[1-6]>", "\n", text)
        text = re.sub(r"<[^>]+>", " ", text)
        text = htmllib.unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n", text)
    return text.strip()


def main():
    index = json.loads((MAIL / "index.json").read_text(encoding="utf-8"))
    out_dir = MAIL / "decoded"
    out_dir.mkdir(exist_ok=True)
    records = []
    for r in index:
        # find the matching eml by date/uid prefix
        candidates = list(MAIL.glob(f"{r['date'][:10]}_{r['uid']}_*.eml"))
        if not candidates:
            continue
        raw = candidates[0].read_bytes()
        msg = email.message_from_bytes(raw, policy=policy.default)
        body = text_of(msg)
        subj = " ".join(str(msg.get("Subject", "")).split())
        records.append({**r, "file": candidates[0].name, "body": body})
        (out_dir / (candidates[0].stem + ".txt")).write_text(
            f"Subject: {subj}\nFrom: {msg.get('From','')}\nDate: {r['date']}\n\n{body}\n",
            encoding="utf-8")
    (MAIL / "decoded.json").write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8")
    print("decoded", len(records))


if __name__ == "__main__":
    main()
