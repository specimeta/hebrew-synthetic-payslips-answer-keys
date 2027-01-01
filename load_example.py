#!/usr/bin/env python3
"""Read every labels.json below a folder. The same lines read these pages and any set in the Specimeta format.

    python3 load_example.py                  the pages beside this program
    python3 load_example.py FOLDER           another set
"""
import json
import os
import sys


def documents(folder):
    """(path of the page file, its labels) of every document below the folder"""
    for base, folders, files in os.walk(folder):
        folders.sort()
        if "labels.json" in files:
            with open(os.path.join(base, "labels.json"), encoding="utf-8") as h:
                labels = json.load(h)
            yield os.path.join(base, labels["file"]), labels


def values(labels):
    """[(name, value, unit, page, box)] of everything printed that is a value"""
    return [(f["name"], f["value"], f["unit"], f["page"], f["box"]) for f in labels["fields"] if f["role"] == "answer"]


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    here = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "specimeta")
    count = 0
    for page_file, labels in documents(here):
        count += 1
        print(f"\n{labels['document']} ({labels['kind']}): {page_file}")
        for name, value, unit, page, box in values(labels):
            print(f"  {name:<45} {value!s:<30} {unit:<12} page {page} {box}")
    print(f"\n{count} documents")
    sys.exit(0 if count else 2)
