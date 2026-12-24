#!/usr/bin/env python3
"""Looks for holiday announcements that are not in data/announcements.csv yet.

Reads the monthly news sitemap of the Emirates News Agency (headline, date and address of every item) for this
month and the one before, keeps the headlines about a holiday for the federal government or the private sector,
and drops the ones already used as a source. It never edits the data: a person reads the announcement and adds
the row.

    python3 tools/watch.py                 print what is new
    python3 tools/watch.py --out new.md    also write the list as Markdown (used by the scheduled check)
    python3 tools/watch.py --record        also add a line to CHECKED.md, once a month, when the sitemaps were read

Prints `new: N`, or `unreachable` with a GitHub warning when the sitemap cannot be read. With --record it exits with 1
when the sitemaps cannot be read and the last line of CHECKED.md is more than 45 days old. Standard library only.
"""
import csv
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITEMAP = "https://www.wam.ae/sitemap/news/en/{year}/{month}/english.xml"
AGENT = "uae-holidays-announced (+https://github.com/taza-ae/uae-holidays-announced)"
LOG = "CHECKED.md"
QUIET_DAYS = 45                              # after this long without a successful look the run fails, so that somebody is told
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "n": "http://www.google.com/schemas/sitemap-news/0.9"}
WANTED = re.compile(r"\bholiday", re.I)
WHO = re.compile(r"federal|private[- ]sector|public and private|public sector|ministries|\bFAHR\b|\bMoHRE\b|cabinet|\bUAE announces\b", re.I)
LOCAL = re.compile(r"\b(Ajman|Sharjah|Fujairah|Umm Al Qaiwain|Ras Al Khaimah|Abu Dhabi|Dubai) (Government|government|Executive|Human Resources|HR)|"
                   r"operating hours|working hours|timings|\bschools?\b|travel|flights|airport|hotel|traffic|parking|"
                   r"\b(Saudi|Kuwait|Oman|Bahrain|Qatar|Egypt|Jordan|Pakistan|India)\b", re.I)


def months(today):
    y, m = today.year, today.month
    return [(y, m), (y, m - 1) if m > 1 else (y - 1, 12)]


def known():
    urls = set()
    for name in ("announcements.csv", "rules.csv"):
        with open(os.path.join(ROOT, "data", name), encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                urls.add(slug(r["source_url"]))
                urls.update(slug(u) for u in re.findall(r"https://www\.wam\.ae/\S+", r.get("note", "")))
    return urls


def slug(url):
    """The item code of an agency address: /en/article/c38h3xn-december-... -> c38h3xn"""
    m = re.search(r"/article/([a-z0-9]+)-", url)
    return m.group(1) if m else url.rstrip(").,;")


def headlines(xml):
    out = []
    for u in ET.fromstring(xml).findall("s:url", NS):
        loc = u.findtext("s:loc", "", NS)
        title = u.findtext("n:news/n:title", "", NS).strip()
        when = u.findtext("n:news/n:publication_date", "", NS)[:10]
        if loc and title:
            out.append((when, title, loc))
    return out


def relevant(title):
    return bool(WANTED.search(title) and WHO.search(title) and not LOCAL.search(title))


def fetch(year, month):
    req = urllib.request.Request(SITEMAP.format(year=year, month=month), headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def last_look(text):
    """The newest date in the log, or None."""
    days = re.findall(r"^\| (\d{4}-\d{2}-\d{2}) \|", text, re.M)
    return date.fromisoformat(max(days)) if days else None


def record(today, items, new, path=None):
    """Adds a line for the first successful look of a month. Returns True when it wrote one."""
    path = path or os.path.join(ROOT, LOG)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    last = last_look(text)
    if last and (last.year, last.month) == (today.year, today.month):
        return False
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.rstrip("\n") + f"\n| {today} | {items} | {new} |\n")
    return True


def main(argv):
    seen, found, read = known(), [], 0
    for year, month in months(date.today()):
        try:
            items = headlines(fetch(year, month))
            if not items and date.today().day > 2:
                raise ValueError("no headlines in it")
        except Exception as e:                       # the check must not fail the workflow when the site is down
            print("unreachable")
            print(f"::warning::The news sitemap for {year}-{month:02d} could not be read: {e}")
            if "--record" in argv:
                with open(os.path.join(ROOT, LOG), encoding="utf-8") as f:
                    last = last_look(f.read())
                if last and (date.today() - last).days > QUIET_DAYS:
                    print(f"::error::No successful look since {last}.")
                    return 1
            return 0
        read += len(items)
        found += [i for i in items if relevant(i[1]) and slug(i[2]) not in seen]
    found = sorted(set(found))
    print(f"new: {len(found)}")
    for when, title, loc in found:
        print(when, title, loc)
    if "--record" in argv and record(date.today(), read, len(found)):
        print("recorded in", LOG)
    if "--out" in argv and found:
        lines = ["Headlines of the Emirates News Agency about a public holiday that are not yet a source in `data/announcements.csv`.",
                 "Read each announcement, add or correct the row, then run `python3 tools/build.py` and the tests.", ""]
        lines += [f"- {when}: [{title}]({loc})" for when, title, loc in found]
        with open(argv[argv.index("--out") + 1], "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
