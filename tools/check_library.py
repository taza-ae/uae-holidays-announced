#!/usr/bin/env python3
"""Compares the UAE calendar of the Python `holidays` library with the announced days, year by year.

    pip install holidays
    python3 tools/check_library.py          # writes data/library_check.csv

The library's "public" category is set against the private sector here, and "government" (public plus the
days it lists for government only) against the federal government. The version compared is written into each row.
"""
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = (("private", ("public",)), ("public", ("public", "government")))


def main():
    try:
        import holidays
    except ImportError:
        sys.exit("pip install holidays")
    with open(os.path.join(ROOT, "data", "days_off.csv"), encoding="utf-8", newline="") as f:
        days = list(csv.DictReader(f))
    with open(os.path.join(ROOT, "data", "by_year.csv"), encoding="utf-8", newline="") as f:
        years = sorted({int(r["year"]) for r in csv.DictReader(f) if r["complete"] == "yes"})
    rows = []
    for sector, categories in PAIRS:
        for year in years:
            announced = {r["date"] for r in days if r["sector"] == sector and r["date"][:4] == str(year)}
            lib = {d.isoformat() for d in holidays.country_holidays("AE", years=year, categories=categories)}
            rows.append({"library": "holidays", "version": holidays.__version__, "year": year, "sector": sector,
                         "announced_days": len(announced), "library_days": len(lib), "same_days": len(announced & lib),
                         "only_announced": len(announced - lib), "only_in_library": len(lib - announced),
                         "exact": "yes" if announced == lib else "no",
                         "only_announced_dates": ";".join(sorted(announced - lib)),
                         "only_in_library_dates": ";".join(sorted(lib - announced))})
    path = os.path.join(ROOT, "data", "library_check.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r["year"], r["sector"].ljust(7), r["exact"].ljust(3), "-" + r["only_announced_dates"], "+" + r["only_in_library_dates"])


if __name__ == "__main__":
    main()
