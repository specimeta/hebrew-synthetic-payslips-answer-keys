#!/usr/bin/env python3
"""Find the publisher's files of these 48 pages in the packages you took from data.gov.il yourself, by their fingerprints. Works offline.

    python3 check_pages.py FOLDER                     look through every zip file and every unpacked PDF below FOLDER
    python3 check_pages.py FOLDER --out PAGES         also copy the pages found to the folder PAGES

pages.csv lists them with their names and fingerprints.
Exit 0 when all 48 are found, 1 when some are not: their package is not in FOLDER, or it changed at the publisher.
"""
import argparse
import csv
import hashlib
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))


def pdfs(folder):
    """(where it stands, bytes) of every PDF in the zip files and folders below."""
    for base, _, files in os.walk(folder):
        for name in sorted(files):
            path = os.path.join(base, name)
            if name.lower().endswith(".zip") and zipfile.is_zipfile(path):
                with zipfile.ZipFile(path) as z:
                    for member in z.namelist():
                        if member.lower().endswith(".pdf"):
                            yield f"{name[:-4]}/{member}", z.read(member)
            elif name.lower().endswith(".pdf"):
                with open(path, "rb") as h:
                    yield os.path.relpath(path, folder), h.read()


def main(argv=None):
    a = argparse.ArgumentParser(description="find the pages by their fingerprints")
    a.add_argument("folder")
    a.add_argument("--out")
    a = a.parse_args(argv)
    wanted = set()
    with open(os.path.join(HERE, "pages.csv"), encoding="utf-8", newline="") as h:
        for r in csv.DictReader(h):
            wanted.add(r["sha256_original"])
    found, looked = {}, 0
    for where, raw in pdfs(a.folder):
        looked += 1
        mark = hashlib.sha256(raw).hexdigest()
        if mark in wanted and mark not in found:
            found[mark] = where
            if a.out:
                target = os.path.join(a.out, where.replace("/", "__").replace(os.sep, "__"))
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with open(target, "wb") as h:
                    h.write(raw)
    print(f"{len(found)} of {len(wanted)} pages found, {looked} PDFs looked at")
    return 0 if len(found) == len(wanted) else 1


if __name__ == "__main__":
    sys.exit(main())
