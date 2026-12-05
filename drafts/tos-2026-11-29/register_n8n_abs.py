#!/usr/bin/env python3
"""Append n8n / Audiobookshelf entries to the create and submit script tables."""
import pathlib

ENTRIES_CREATE = (
    "    ('n8n', 'x86_64', ['n8n', 'linnea-n8n']),\n"
    "    ('n8n-arm', 'aarch64', ['n8n-arm', 'linnea-n8n-arm']),\n"
    "    ('audiobookshelf', 'x86_64', ['audiobookshelf', 'linnea-audiobookshelf']),\n"
    "    ('audiobookshelf-arm', 'aarch64', ['audiobookshelf-arm', 'linnea-audiobookshelf-arm']),\n"
)
ENTRIES_SUBMIT = (
    "    ('n8n', 'x86_64', '1.111.0', 'n8n.tar.gz'),\n"
    "    ('n8n-arm', 'aarch64', '1.111.0', 'n8n-arm.tar.gz'),\n"
    "    ('audiobookshelf', 'x86_64', '2.38.0', 'audiobookshelf.tar.gz'),\n"
    "    ('audiobookshelf-arm', 'aarch64', '2.38.0', 'audiobookshelf-arm.tar.gz'),\n"
)


def main():
    create = pathlib.Path("../.tdp/create_apps.py")
    text = create.read_text(encoding="utf-8")
    if "('n8n'" not in text:
        anchor = "    ('mealie-arm', 'aarch64', ['mealie-arm', 'linnea-mealie-arm']),\n"
        assert anchor in text, "create anchor missing"
        create.write_text(text.replace(anchor, anchor + ENTRIES_CREATE), encoding="utf-8", newline="\n")
        print("create_apps.py updated")

    submit = pathlib.Path("../.tdp/submit.py")
    text = submit.read_text(encoding="utf-8")
    if "('n8n'" not in text:
        anchor = "    ('mealie-arm', 'aarch64', '3.32.0', 'mealie-arm.tar.gz'),\n"
        assert anchor in text, "submit anchor missing"
        submit.write_text(text.replace(anchor, anchor + ENTRIES_SUBMIT), encoding="utf-8", newline="\n")
        print("submit.py updated")


if __name__ == "__main__":
    main()
