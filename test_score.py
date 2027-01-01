#!/usr/bin/env python3
"""Try score.py on results whose marks are known beforehand: python3 test_score.py [--key FOLDER]

A perfect result (made from the key), an empty one,
faulty ones with a counted number of planted faults, and results in other notations. Exit 1 when a mark is not as expected.
"""
import argparse
import contextlib
import csv
import io
import os
import re
import sys
import tempfile

import score

BAD = []


def expect(what, got, want):
    print(("ok    " if got == want else "WRONG ") + what + ("" if got == want else f": {got}, expected {want}"))
    if got != want:
        BAD.append(what)


def perfect(key):
    return [[name, f["field"], f["printed"]] for name, (_, page) in key.items() for f in page["fields"] if f["printed"]]


def run(rows, key_folder):
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "result.csv")
        with open(p, "w", newline="", encoding="utf-8") as h:
            w = csv.writer(h)
            w.writerow(["file", "field", "printed"])
            w.writerows(rows)
        with contextlib.redirect_stdout(io.StringIO()):
            totals = score.main([p, "--key", key_folder])
    out = dict.fromkeys(("exact", "right", "wrong", "missed", "invented", "empty", "unsure"), 0)
    for (group, _), c in totals.items():
        if group == "all":
            for k, v in c.items():
                out[k] += v
    return out


def shares(**marks):
    c = dict.fromkeys(("exact", "right", "wrong", "missed", "invented", "empty", "unsure"), 0)
    return score.table_line("x", {**c, **marks}).split("%")[0].split(maxsplit=3)[-1].strip()


def refuses(rows, key_folder):
    try:
        run(rows, key_folder)
    except SystemExit as e:
        return bool(e.code)
    return False


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--key", default=os.path.join(score.HERE, "open"))
    key_folder = a.parse_args().key
    key = score.load_key(key_folder)
    fields = [f for _, p in key.values() for f in p["fields"]]
    unsure = sum(1 for f in fields if f.get("unsure"))
    empty = sum(1 for f in fields if not f["printed"] and not f.get("unsure"))
    full = len(fields) - unsure - empty
    print(f"{len(key)} pages, {len(fields)} fields: {full} printed, {empty} empty, {unsure} unsure")

    rows = perfect(key)
    good = {"exact": full, "right": 0, "wrong": 0, "missed": 0, "invented": 0, "empty": empty, "unsure": unsure}
    expect("a perfect result is all exact", run(rows, key_folder), good)
    expect("100.0 % stands only where nothing is wrong, missed or invented",
           [shares(exact=2690), shares(exact=2689, wrong=1), shares(exact=2000, right=689, missed=1), shares(exact=2690, invented=1), shares(exact=2, wrong=1), shares(missed=3)],
           ["100.0", "99.9", "99.9", "< 100", "66.7", "0.0"])
    expect("an empty result misses all that is printed", run([], key_folder), {**good, "exact": 0, "missed": full})

    money = [i for i, r in enumerate(rows) if re.fullmatch(r"-?\d{1,3}(,\d{3})+\.\d\d", r[2]) and "[" not in r[1]]
    changed = [list(r) for r in rows]
    for i in money:
        changed[i][2] = changed[i][2].replace(",", "")
    expect("figures without commas have the right value, not the same characters", run(changed, key_folder),
           {**good, "exact": full - len(money), "right": len(money)})

    changed = [list(r) for r in rows]
    for i in money[:40]:
        t = changed[i][2]
        changed[i][2] = t[:-1] + str((int(t[-1]) + 1) % 10)
    expect("40 figures with one other digit are wrong", run(changed, key_folder), {**good, "exact": full - 40, "wrong": 40})

    changed = [list(r) for r in rows]
    for i in money[:40]:
        changed[i][2] = changed[i][2][1:] if changed[i][2][0] == "-" else "-" + changed[i][2]
    expect("40 figures with the sign turned are wrong", run(changed, key_folder), {**good, "exact": full - 40, "wrong": 40})
    changed = [list(r) for r in rows]
    minus = [i for i, r in enumerate(rows) if re.fullmatch(r"-[\d,]+\.\d\d", r[2])]
    for i in minus:
        changed[i][2] = changed[i][2][1:] + "-"
    expect("a minus behind the figure is the same value", run(changed, key_folder),
           {**good, "exact": full - len(minus), "right": len(minus)})

    expect("an invisible mark of direction before every print changes nothing",
           [run([[n, f, mark + t] for n, f, t in rows], key_folder) for mark in ("\u200e", "\u200f", "\u202b", "\u2068")], [good] * 4)
    ids = [i for i, r in enumerate(rows) if r[1].endswith("employee.id_number")]
    changed = [list(r) for r in rows]
    for i in ids:
        changed[i][2] = rows[i][2][:-1] + str((int(rows[i][2][-1]) + 1) % 10)
    if ids:
        expect("ID numbers with one other digit are wrong", run(changed, key_folder),
               {**good, "exact": full - len(ids), "wrong": len(ids)})

    units = {(n, f["field"]): f for n, (_, p) in key.items() for f in p["fields"] if f["unit"] in score.NUMBERS}
    all_numbers = [i for i, r in enumerate(rows) if (r[0], r[1]) in units]
    if all_numbers:
        changed = [list(r) for r in rows]
        for i in all_numbers:
            f, t = units[rows[i][0], rows[i][1]], rows[i][2]
            changed[i][2] = next(x for x in (t[:-1] + d for d in "0123456789" if d != t[-1]) if not score.agrees(f, x)[0])
        expect(f"all {len(all_numbers)} ID, file and account numbers with another last digit are wrong", run(changed, key_folder),
               {**good, "exact": full - len(all_numbers), "wrong": len(all_numbers)})
        expect("without these numbers each of them is missed", run([r for i, r in enumerate(rows) if i not in set(all_numbers)], key_folder),
               {**good, "exact": full - len(all_numbers), "missed": len(all_numbers)})
    zero = [i for i in all_numbers if rows[i][2][0] == "0"]
    if zero:
        changed = [list(r) for r in rows]
        for i in zero:
            changed[i][2] = changed[i][2].lstrip("0")
        expect(f"{len(zero)} numbers without their leading zeros are the same value", run(changed, key_folder),
               {**good, "exact": full - len(zero), "right": len(zero)})
    blanks = [i for i in all_numbers if " " in rows[i][2]]
    if blanks:
        changed = [list(r) for r in rows]
        for i in blanks:
            changed[i][2] = changed[i][2].replace(" ", "")
        expect(f"{len(blanks)} IBANs without blanks are the same value", run(changed, key_folder),
               {**good, "exact": full - len(blanks), "right": len(blanks)})

    page = next(n for n, (l, p) in key.items() if l == "payslip_b" and sum(1 for r in rows if r[0] == n and "payment.description" in r[1]) >= 5)
    line = [r for r in rows if r[0] == page and r[1].startswith("payslip.payment.") and r[1].endswith("[2]")]

    def moved(r, by):
        m = re.fullmatch(r"(payslip\.payment\.\w+)\[(\d+)\]", r[1])
        return [r[0], f"{m.group(1)}[{int(m.group(2)) + by}]", r[2]] if r[0] == page and m and int(m.group(2)) > 2 else r
    changed = [moved(r, -1) for r in rows if r not in line]
    expect("one line of a table left out costs that line only", run(changed, key_folder),
           {**good, "exact": full - len(line), "missed": len(line)})
    changed = [moved(r, 1) for r in rows] + [[page, "payslip.payment.description[3]", "שורה שאינה בדף"], [page, "payslip.payment.amount[3]", "12.34"]]
    expect("one line too many counts as invented, field by field", run(changed, key_folder), {**good, "invented": 2})

    blank = next([n, f["field"]] for n, (l, p) in key.items() if l == "payslip_b" for f in p["fields"]
                 if not f["printed"] and "[" not in f["field"])
    expect("a value in an empty box is invented", run(rows + [blank + ["1.00"]], key_folder), {**good, "invented": 1, "empty": empty - 1})

    expect("an unknown field name stops the program", refuses(rows + [[page, "payslip.net_pya", "1.00"]], key_folder), True)
    other = next(([n.replace("-p1", "-p2"), f["field"]] for n, (l, p) in key.items() if l == "payslip_a" and p["page"] == 1
                  for f in p["fields"] if f["field"] == "payslip.net_payable"), None)
    if other and other[0] in key:
        expect("a value on the wrong page of a payslip stops the program", refuses(rows + [other + ["999.99"]], key_folder), True)
    expect("a field given twice stops the program", refuses(rows + [rows[0]], key_folder), True)
    print("all as expected" if not BAD else f"{len(BAD)} not as expected")
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
