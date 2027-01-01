#!/usr/bin/env python3
"""Mark a reader's result against the answer key. Needs Python 3.8 or later and nothing else.

    python3 score.py RESULT.csv                 against the open answers beside this program
    python3 score.py RESULT.csv --key FOLDER    against another folder of answer files
    ... --details OUT.csv                       also write one line for each field that is not right
    ... --only-read                             leave out pages of which the result has no line at all

RESULT.csv has three columns, with this first line:  file,field,printed
  file     the page's file name as in pages.csv, with its layout in front: payslip_b/0023-m1.pdf
  field    a field of the map: payslip.net_pay, or for a line of a table payslip.payment.amount[3] (first line = 1)
  printed  what you read, as printed; leave an empty box empty or leave its line out

What is counted, for each field of the key:
  right      the same value; "exact" also counts the same characters (commas, minus sign, leading zeros)
  wrong      something else was read
  missed     something is printed, nothing was read
  invented   the box is empty on the page, something was read
  empty      the box is empty and nothing was read: agreed, but not counted as a reading
  share      right of printed; 100.0 % stands only where nothing is wrong, missed or invented
Lines of a table are paired in their order so that one missed line does not spoil the lines after it. A line read that is
not on the page counts as invented, field by field. Fields the key marks as unsure are left out and counted apart.
A misspelt or unknown field name stops the program: it would otherwise look like a miss.

ID, file and account numbers are fields like all others; a number read without its leading zeros or without its blanks is
right, but not exact.
"""
import argparse
import csv
import glob
import json
import os
import re
import sys
from decimal import Decimal, InvalidOperation

HERE = os.path.dirname(os.path.abspath(__file__))
FIGURES = {"agorot", "percent", "decimal", "count", "date", "month", "year", "identifier", "id", "file11", "account",
           "account_full", "iban"}
NUMBERS = {"id", "file11", "account", "account_full", "iban"}
_SAME = {"\u05f4": '"', "\u201d": '"', "\u201c": '"', "\u05f3": "'", "\u2019": "'", "\u2018": "'", "`": "'",
         "\u2212": "-", "\u2013": "-", "\u05be": "-", "\u00a0": " "}


def clean(text):
    """without the invisible marks of direction, with one kind of quotation mark, hyphen and blank"""
    text = re.sub("[\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", "".join(_SAME.get(c, c) for c in (text or "")))
    return re.sub(r"\s+", " ", text).strip()


def number(text):
    t = re.sub(r"[,\s%\u20aa]", "", clean(text))
    if t.endswith("-") and not t.startswith("-"):
        t = "-" + t[:-1]
    try:
        return Decimal(t) if re.fullmatch(r"-?\d*\.?\d+|-?\d+\.", t) else None
    except InvalidOperation:
        return None


def value_of(unit, text):
    """The value of a printed text in the unit of the map; None where the text is no such value."""
    t = clean(text)
    if t == "":
        return None
    if unit in ("agorot", "percent", "decimal", "count"):
        n = number(t)
        if n is None:
            return None
        if unit == "agorot":
            return int(n * 100) if n * 100 == int(n * 100) else None
        if unit == "count":
            return int(n) if n == int(n) else None
        return format(n.normalize(), "f")
    if unit == "date":
        m = re.fullmatch(r"(\d{1,2})[/.](\d{1,2})[/.](\d{4}|\d{2})", t)
        if not m:
            return None
        y = int(m.group(3))
        y += 0 if y > 99 else (2000 if y < 40 else 1900)
        return f"{y:04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    if unit == "month":
        m = re.fullmatch(r"(\d{1,2})/(\d{4}|\d{2})", t)
        if not m:
            return None
        y = int(m.group(2))
        return f"{y if y > 99 else 2000 + y:04d}-{int(m.group(1)):02d}"
    return t


def agrees(field, read):
    """(same value, same characters)"""
    read = clean(read)
    printed = clean(field["printed"])
    if printed == read:
        return True, True
    a, b = value_of(field["unit"], printed), value_of(field["unit"], read)
    if field["unit"] in NUMBERS:
        a, b = (re.sub(r"(^|-)0+(?=\d+$)", r"\1", re.sub(r"\s", "", t)) for t in (printed, read))
        return a == b, False
    if field["unit"] in ("text", "address", "tick"):
        return re.sub(r"\s", "", printed) == re.sub(r"\s", "", read), False
    return a is not None and a == b, False


def load_key(folder):
    pages = {}
    files = sorted(glob.glob(os.path.join(folder, "**", "*.json"), recursive=True))
    for f in files:
        with open(f, encoding="utf-8") as h:
            d = json.load(h)
        if d.get("format") == "specimeta-gov-answers":
            for p in d["pages"]:
                pages[f"{d['layout']}/{os.path.basename(p['file'])}"] = (d["layout"], p)
    if not pages:
        sys.exit(f"no answer files in {folder}")
    return pages


def load_names():
    names = {}
    for f in glob.glob(os.path.join(HERE, "maps", "*.json")):
        with open(f, encoding="utf-8") as h:
            d = json.load(h)
        names[d["layout"]] = {x["field"]: x["page"] for x in d["fields"]}
    return names


def load_result(path):
    out = {}
    with open(path, encoding="utf-8-sig", newline="") as h:
        rows = csv.DictReader(h)
        if rows.fieldnames is None or [c.strip() for c in rows.fieldnames[:3]] != ["file", "field", "printed"]:
            sys.exit("the first line of the result must be: file,field,printed")
        for n, r in enumerate(rows, 2):
            page = out.setdefault(r["file"].strip(), {})
            field = r["field"].strip()
            if field in page:
                sys.exit(f"line {n}: {r['file']} {field} is given twice")
            page[field] = clean(r["printed"])
    return out


def pair_lines(key_rows, read_rows):
    """Pair the lines of a table in their order: most right fields, then fewest lines left alone."""
    def worth(k, r):
        return sum(1 for name, f in k.items() if f["printed"] and r.get(name) and agrees(f, r[name])[0])
    K, R = len(key_rows), len(read_rows)
    best = [[(0, 0)] * (R + 1) for _ in range(K + 1)]
    step = [[None] * (R + 1) for _ in range(K + 1)]
    for i in range(K + 1):
        for j in range(R + 1):
            options = []
            if i:
                options.append((best[i - 1][j], "key"))
            if j:
                options.append((best[i][j - 1], "read"))
            if i and j:
                a, b = best[i - 1][j - 1]
                options.append(((a + worth(key_rows[i - 1], read_rows[j - 1]), b + 1), "both"))
            if options:
                best[i][j], step[i][j] = max(options, key=lambda o: o[0])
    pairs, i, j = [], K, R
    while i or j:
        s = step[i][j]
        i, j = i - (s != "read"), j - (s != "key")
        pairs.append((i if s != "read" else None, j if s != "key" else None))
    return pairs[::-1]


def mark(field, read):
    if field.get("unsure"):
        return "unsure"
    if not field["printed"]:
        return "invented" if read else "empty"
    if not read:
        return "missed"
    same, exact = agrees(field, read)
    return "exact" if exact else "right" if same else "wrong"


def score_page(page, read, known):
    """Yield (field id, unit, mark, key text, read text)."""
    split = {}
    for name, text in read.items():
        m = re.fullmatch(r"(.+?)\[(\d+)\]", name)
        base, row = (m.group(1), int(m.group(2))) if m else (name, 0)
        if known.get(base + "[n]" if m else base) != page["page"]:        # a field of another page would vanish without a word
            sys.exit(f"{page['file']}: no field of the name {name} on this page")
        if m:
            split.setdefault(base, {})[row] = text
    tables, units = {}, {}
    for f in page["fields"]:
        if "table" not in f:
            r = read.get(f["field"], "")
            yield f["field"], f["unit"], mark(f, r), f["printed"], r
        else:
            base = f["field"].split("[")[0]
            tables.setdefault(f["table"], {}).setdefault(f["row"], {})[base] = f
            units[base] = f["unit"]
    for t, names in page["tables"].items():
        rows = tables.get(t, {})
        key_rows = [rows[i] for i in sorted(rows)]
        numbers = sorted({n for b in names for n, text in split.get(b, {}).items() if text})
        read_rows = [{b: split.get(b, {}).get(n, "") for b in names} for n in numbers]
        for i, j in pair_lines(key_rows, read_rows):
            for b in names:
                r = read_rows[j][b] if j is not None else ""
                if i is not None:
                    f = key_rows[i][b]
                    yield f["field"], f["unit"], mark(f, r), f["printed"], r
                elif r:
                    yield f"{b}[line {numbers[j]} of the result]", names[b], "invented", "", r


def table_line(label, c):
    printed = c["exact"] + c["right"] + c["wrong"] + c["missed"]
    good = c["exact"] + c["right"]
    share = f"{100 * good / printed:6.1f} %" if printed else "     - "
    if share.endswith("100.0 %") and (good < printed or c["invented"]):      # 2,689 of 2,690 is not all of them
        share = "  99.9 %" if good < printed else " < 100 %"
    return f"{label:<22}{printed:>8}{good:>8}{share}{c['exact']:>8}{c['wrong']:>7}{c['missed']:>8}{c['invented']:>10}{c['unsure']:>8}"


def main(argv=None):
    a = argparse.ArgumentParser(description="mark a reader's result against the answer key")
    a.add_argument("result")
    a.add_argument("--key", default=os.path.join(HERE, "open"))
    a.add_argument("--details")
    a.add_argument("--only-read", action="store_true")
    a = a.parse_args(argv)
    key, known, result = load_key(a.key), load_names(), load_result(a.result)
    strange = sorted(set(result) - set(key))
    marks = ("exact", "right", "wrong", "missed", "invented", "empty", "unsure")
    totals, details, seen = {}, [], 0
    for name, (layout, page) in key.items():
        if name not in result and a.only_read:
            continue
        seen += 1
        for field, unit, m, want, got in score_page(page, result.get(name, {}), known[layout]):
            kind = "figures" if unit in FIGURES else "words"
            for group in (("all", kind), (layout, kind)):
                totals.setdefault(group, dict.fromkeys(marks, 0))[m] += 1
            if m in ("wrong", "missed", "invented", "right"):
                details.append((name, field, m, want, got))
    print(f"{seen} of {len(key)} pages marked" + ("" if seen == len(key) else " (pages without any line left out)"))
    if strange:
        print(f"{len(strange)} pages of the result are not in this key and were not marked: {', '.join(strange[:5])}"
              + (" ..." if len(strange) > 5 else ""))
    print(f"{'':<22}{'printed':>8}{'right':>8}{'share':>8}{'exact':>8}{'wrong':>7}{'missed':>8}{'invented':>10}{'unsure':>8}")
    for (group, kind), c in sorted(totals.items(), key=lambda x: (x[0][0] != "all", x[0])):
        print(table_line(f"{group} {kind}", c))
    if a.details:
        with open(a.details, "w", newline="", encoding="utf-8") as h:
            w = csv.writer(h)
            w.writerow(("file", "field", "mark", "key", "read"))
            w.writerows(details)
        print(f"{len(details)} lines in {a.details} (mark 'right' = the value agrees, the characters do not)")
    return totals


if __name__ == "__main__":
    main()
