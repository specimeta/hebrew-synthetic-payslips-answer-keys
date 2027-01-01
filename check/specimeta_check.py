#!/usr/bin/env python3
"""Checks the label files of these pages. Needs nothing but Python 3.8 or later.

    python3 check/specimeta_check.py specimeta        every labels.json below the folder

A file is refused when two fields have one id, a box leaves its page, a value is not what its own print says, a name is
not in names.json, or the one sum some pages carry does not hold.
Exit code 0 = everything holds, 1 = something is refused, 2 = there was nothing to check.
"""
import json
import os
import re
import sys
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))


def agorot(print_):
    """'1,234.50-' -> -123450; None when it is no amount"""
    text = re.sub("[\u200e\u200f\u202a-\u202e\u2066-\u2069\\s,]", "", print_)
    found = re.fullmatch(r"(-?)(\d*\.?\d+|\d+\.)(-?)", text)
    if not found:
        return None
    number = Decimal(found[2]) * 100
    return None if number != int(number) else int(number) * (-1 if found[1] or found[3] else 1)


def refused(labels, names):
    """-> what is wrong with one file, in words"""
    bad, ids, values = [], set(), {}
    pages = {p["page"]: p for p in labels["pages"]}
    for f in labels["fields"]:
        at = f"field {f['id']}"
        if f["id"] in ids:
            bad.append(f"{at} stands twice")
        ids.add(f["id"])
        page, box = pages.get(f["page"]), f["box"]
        if page is None or box is None:
            bad.append(f"{at} has no place")
        elif not (-2 <= box[0] < box[2] <= page["width"] + 2 and -2 <= box[1] < box[3] <= page["height"] + 2):
            bad.append(f"{at}: the box {box} leaves the page")
        if f["role"] != "answer":
            continue
        values[f["path"]] = f
        if f["name"] not in names:
            bad.append(f"{at}: the name {f['name']} is not in names.json")
        if f["as_printed"] not in f["text"]:
            bad.append(f"{at}: {f['as_printed']!r} is not in the printed text")
        if f["unit"] == "agorot" and agorot(f["as_printed"]) != f["value"]:
            bad.append(f"{at}: prints {f['as_printed']!r}, and the value is {f['value']}")
    for rule in labels["relations"]:
        parts = [rule["target"], *rule["terms"]]
        if any(p not in values for p in parts):
            bad.append(f"rule {rule['id']}: a value is missing")
            continue
        total = sum(sign * values[p]["value"] for sign, p in zip(rule["sign"], rule["terms"]))
        if total != values[rule["target"]]["value"]:
            bad.append(f"rule {rule['id']} does not hold: {values[rule['target']]['value']} against {total} agorot")
    return bad


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not argv or {"-h", "--help"} & set(argv):
        print(__doc__)
        return 0 if argv else 2
    with open(os.path.join(HERE, "names.json"), encoding="utf-8") as h:
        names = json.load(h)["names"]
    files = []
    for folder in argv:
        for base, folders, found in os.walk(folder):
            folders.sort()
            files += [os.path.join(base, "labels.json")] if "labels.json" in found else []
    wrong = 0
    for path in files:
        try:
            with open(path, encoding="utf-8") as h:
                bad = refused(json.load(h), names)
        except (ValueError, KeyError, TypeError, OSError) as why:
            bad = [f"the file cannot be read: {type(why).__name__} {why}"]
        wrong += bool(bad)
        print(("REFUSED " if bad else "holds   ") + path)
        for line in bad[:10]:
            print("    " + line)
    print(f"{len(files) - wrong} of {len(files)} files hold")
    return 1 if wrong else 0 if files else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
