#!/usr/bin/env python3
"""Write js/README.md and python/README.md, the pages npm and PyPI show, from README.md.

    python3 tools/make_pages.py          rewrite both pages
    python3 tools/make_pages.py --check  exit 1 if a page is out of date (run in CI)

Those sites show the page away from the repository, so every address is made absolute.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOME = "https://github.com/taza-ae/uae-holidays-announced"
RAW = "https://raw.githubusercontent.com/taza-ae/uae-holidays-announced/main/"

USE = {
    "python": """## Use it

```python
import uae_holidays_announced as uae

uae.is_holiday("2026-12-04", sector="public")     # True: the federal government had this Friday off
uae.is_holiday("2026-12-04", sector="private")    # False
uae.holiday_on("2026-08-28")                      # 'mawlid'
uae.next_holiday("2026-12-24")["start"]           # '2027-01-01'

uae.working_days_between("2026-12-28", "2027-01-08")   # 9, both ends included
uae.is_working_day("2026-12-04", sector="public")      # False
uae.weekend("2021-12-31"), uae.weekend("2022-01-01")   # (('Friday', 'Saturday'), ('Saturday', 'Sunday'))

for h in uae.holidays(2026, sector="private"):
    print(h["start"], h["end"], h["name"], h["name_ar"], h["announced_on"], h["source_type"], h["source"])

uae.long_weekends(2026, sector="public")[0]       # {'start': ..., 'end': ..., 'days': ..., 'holidays': [...]}
```

Dates are read from `date`, `datetime` or `'YYYY-MM-DD'`.

| Function | Answer |
|---|---|
| `holidays(year, sector)` | The holidays of a year: `holiday`, `name`, `name_ar`, `start`, `end`, `days`, `announced_on`, `source`, `source_type`, `year_complete` |
| `days_off(year, sector)` | Every date that was a holiday |
| `holiday_on(day, sector)`, `is_holiday(day, sector)` | The holiday of that date, or whether there is one |
| `is_working_day(day, sector, emirate)` | Neither a weekly rest day nor a holiday |
| `working_days_between(first, last, sector, emirate)` | Number of working days, both ends included |
| `weekend(day, sector, emirate)`, `is_weekend(...)` | The weekly rest days in force on that date |
| `long_weekends(year, sector, at_least=3)` | Runs of days off that hold a holiday |
| `next_holiday(day, sector)` | The next announced holiday, or `None` |
| `years()`, `year_complete(year)`, `known_until()` | What the record covers |

`sector` is `"private"` unless you say `"public"`, the federal government.""",
    "js": """## Use it

```js
import { isHoliday, holidayOn, nextHoliday, holidays, isWorkingDay, workingDaysBetween, weekend, longWeekends } from 'uae-holidays-announced';

isHoliday('2026-12-04', 'public');        // true: the federal government had this Friday off
isHoliday('2026-12-04', 'private');       // false
holidayOn('2026-08-28');                  // 'mawlid'
nextHoliday('2026-12-24').start;          // '2027-01-01'

workingDaysBetween('2026-12-28', '2027-01-08');   // 9, both ends included
isWorkingDay('2026-12-04', 'public');             // false
weekend('2021-12-31');                            // ['Friday', 'Saturday']
weekend('2022-01-01');                            // ['Saturday', 'Sunday']

for (const h of holidays(2026, 'private')) console.log(h.start, h.end, h.name, h.name_ar, h.source_type, h.source);

longWeekends(2026, 'public')[0];          // { start, end, days, holidays }
```

Dates go in and come out as `'YYYY-MM-DD'`; a `Date` is read by its UTC day.

| Function | Answer |
|---|---|
| `holidays(year, sector)` | The holidays of a year: `holiday`, `name`, `name_ar`, `start`, `end`, `days`, `announced_on`, `source`, `source_type`, `year_complete` |
| `daysOff(year, sector)` | Every date that was a holiday |
| `holidayOn(day, sector)`, `isHoliday(day, sector)` | The holiday of that date, or whether there is one |
| `isWorkingDay(day, sector, emirate)` | Neither a weekly rest day nor a holiday |
| `workingDaysBetween(first, last, sector, emirate)` | Number of working days, both ends included |
| `weekend(day, sector, emirate)`, `isWeekend(...)` | The weekly rest days in force on that date |
| `longWeekends(year, sector, atLeast = 3)` | Runs of days off that hold a holiday |
| `nextHoliday(day, sector)` | The next announced holiday, or `null` |
| `years()`, `yearComplete(year)`, `knownUntil()` | What the record covers |

`sector` is `'private'` unless you say `'public'`, the federal government.""",
}


def section(text, title):
    found = re.search(r"(?ms)^## %s\n(.*?)(?=^## |\Z)" % re.escape(title), text)
    if not found:
        sys.exit("README.md has no section %r" % title)
    return "## %s\n%s\n" % (title, found.group(1).rstrip())


def absolute(text):
    text = re.sub(r'(src|srcset)="(?!https?:)([^"]+)"', lambda m: '%s="%s%s"' % (m.group(1), RAW, m.group(2)), text)
    text = re.sub(r"\]\(#([^)]+)\)", r"](%s#\1)" % HOME, text)
    return re.sub(r"\]\((?!https?:|mailto:)([^)]+)\)", r"](%s/blob/main/\1)" % HOME, text)


def page(language):
    full = (ROOT / "README.md").read_text(encoding="utf-8")
    block = full[full.index("<!-- figures:start -->"):full.index("<!-- figures:end -->")]
    press = re.search(r"(?m)^\d+ of the \d+ rows cite.*$", block).group(0)
    years = re.search(r"(?ms)^\*\*Days off by year\*\*\n\n.*?\n\n", block).group(0).strip()
    moved = re.search(r"(?m)^Of \d+ one-day Hijri.*$", block).group(0)
    npm = language == "js"
    install = "%s install uae-holidays-announced" % ("npm" if npm else "pip")
    needs = "Node 18 or newer and browsers, an ES module with no dependencies. TypeScript types included." if npm else "Python 3.8 or newer, standard library only."
    twin = "Python twin: `pip install uae-holidays-announced`" if npm else "JavaScript twin: `npm install uae-holidays-announced`"
    parts = [full[:full.index("# UAE public holidays")].rstrip(), "",
             "# uae-holidays-announced: UAE public holidays and working days, in %s" % ("JavaScript" if npm else "Python"), "",
             re.search(r"(?ms)^# UAE public holidays.*?\n\n(?:\[!\[DOI\][^\n]*\n\n)?(.*?)\n\n", full).group(1), "",
             "**[Repository](%s)** · [Table with sources](data/announcements.csv) · [Method](METHOD.md) · [Map of Dubai homes](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=readme)" % HOME, "",
             "```bash\n%s\n```" % install, "", needs + " " + twin + ", with the same answers.", "", USE[language], "",
             "## Where the dates come from", "", press, "", moved, "", "## How many days off", "", years, "",
             section(full, "Read this before you use it"), section(full, "FAQ"), section(full, "More open data from Taza"),
             section(full, "How to credit"), section(full, "Licence")]
    return absolute("\n".join(parts)).replace(
        "utm_source=github&", "utm_source=%s&" % ("npm" if npm else "pypi")).rstrip() + "\n"


def problems():
    out = []
    versions = {name: re.search(pattern, (ROOT / name).read_text(encoding="utf-8")).group(1) for name, pattern in {
        "js/package.json": r'"version": "([^"]+)"', "pyproject.toml": r'(?m)^version = "([^"]+)"',
        "python/uae_holidays_announced/__init__.py": r'__version__ = "([^"]+)"',
        "CITATION.cff": r'(?m)^version: "([^"]+)"', "CHANGELOG.md": r"(?m)^## ([\d.]+)"}.items()}
    if len(set(versions.values())) != 1:
        out.append("version numbers differ: %s" % versions)
    for name in ("LICENSE.md", "NOTICE"):
        if (ROOT / name).read_bytes() != (ROOT / "js" / name).read_bytes():
            out.append("js/%s differs from %s" % (name, name))
    for path in re.findall(r"\]\((?!https?:|mailto:|#)([^)]+)\)", (ROOT / "README.md").read_text(encoding="utf-8")):
        if not (ROOT / path).exists():
            out.append("README.md links to %s, which is not here" % path)
    return out


def main():
    want = {ROOT / "js" / "README.md": page("js"), ROOT / "python" / "README.md": page("python")}
    if "--check" in sys.argv:
        bad = problems() + ["%s is out of date, run tools/make_pages.py" % p.relative_to(ROOT) for p, t in want.items()
                            if not p.exists() or p.read_text(encoding="utf-8") != t]
        print("\n".join(bad) or "the npm and PyPI pages are current")
        return 1 if bad else 0
    for p, t in want.items():
        p.write_text(t, encoding="utf-8")
        print("wrote", p.relative_to(ROOT), len(t))
    return 0


if __name__ == "__main__":
    sys.exit(main())
