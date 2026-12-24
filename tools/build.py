#!/usr/bin/env python3
"""Builds every derived table from the two hand-kept ones.

Hand-kept, each row with its official source:
    data/announcements.csv   one row for each holiday, year and sector, as announced
    data/rules.csv           rule changes, advance lists and one-off arrangements
Computed in advance, by tools/hijri.mjs:
    data/hijri_calendar.csv  the Gregorian date of each Hijri holiday day on two calendars

Written here:
    data/holidays.csv            each announcement next to the calendar date known in advance
    data/days_off.csv            one row for each day off and sector
    data/by_year.csv             days off and working days lost, by year and sector
    data/public_vs_private.csv   the two sectors side by side
    data/long_weekends.csv       runs of three or more days off in a row
    data/holiday_names.csv       the keys used here, in English and Arabic
    python/uae_holidays_announced/data.json and js/data.js   the same days for the two libraries

Standard library only:  python3 tools/build.py
"""
import csv
import io
import json
import os
import sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

SECTORS = ("public", "private")
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
WEEKEND_CHANGE = date(2022, 1, 1)          # rules.csv, 7 December 2021
UNIFIED_FROM = 2019                        # rules.csv, 5 March 2019
RESOLUTION_27_FROM = 2025                  # rules.csv, 1 April 2024
LONG_WEEKEND = 3
NOTICE = 14                                # days kept before the next holiday the law names: a day can be moved inside its week
                                           # and the moon can shift it by one, so nothing nearer is taken as settled
LAW_LIST = ("new_year", "eid_al_fitr", "eid_al_adha", "islamic_new_year", "mawlid", "national_day")   # rules.csv, 1 April 2024

# key: English name, Arabic name, kind
NAMES = {
    "new_year": ("New Year's Day", "رأس السنة الميلادية", "fixed"),
    "isra_miraj": ("Isra and Mi'raj", "الإسراء والمعراج", "lunar"),
    "eid_al_fitr": ("Eid al-Fitr", "عيد الفطر", "lunar"),
    "eid_al_adha": ("Arafat Day and Eid al-Adha", "وقفة عرفة وعيد الأضحى", "lunar"),
    "islamic_new_year": ("Islamic New Year", "رأس السنة الهجرية", "lunar"),
    "mawlid": ("Prophet's Birthday", "المولد النبوي الشريف", "lunar"),
    "commemoration_day": ("Commemoration Day", "يوم الشهيد", "fixed"),
    "national_day": ("National Day (Eid Al Etihad)", "عيد الاتحاد", "fixed"),
    "mourning": ("Official mourning, work suspended", "حداد رسمي", "one_off"),
    "papal_mass": ("Papal Mass day", "يوم القداس البابوي", "one_off"),
}
ORDER = list(NAMES)

# The days each holiday is tied to in the rules: the days a calendar written in advance would mark.
# Hijri days are (first key, last key) of data/hijri_calendar.csv; fixed days are (month, day) pairs.
LUNAR_DAYS = {
    "isra_miraj": ("isra_miraj", "isra_miraj"),
    "eid_al_fitr": ("eid_al_fitr", "shawwal_3"),
    "eid_al_adha": ("arafat_day", "dhu_al_hijjah_12"),
    "islamic_new_year": ("islamic_new_year", "islamic_new_year"),
    "mawlid": ("mawlid", "mawlid"),
}
RULE_TEXT = {
    "new_year": "1 January",
    "isra_miraj": "27 Rajab (a holiday until 2018)",
    "eid_al_fitr": "29 Ramadan to 3 Shawwal until 2024; from 2025: 1 to 3 Shawwal, and 30 Ramadan when Ramadan has 30 days; private sector until 2018: 1 and 2 Shawwal",
    "eid_al_adha": "9 to 12 Dhu al-Hijjah; private sector until 2018: 9 to 11 Dhu al-Hijjah",
    "islamic_new_year": "1 Muharram",
    "mawlid": "12 Rabi' al-Awwal",
    "commemoration_day": "30 November until 2018, 1 December from 2019 to 2022, not a day off from 2023",
    "national_day": "2 and 3 December; private sector until 2018: 2 December",
    "mourning": "",
    "papal_mass": "",
}


def read(name):
    with open(os.path.join(DATA, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, fields, rows, out_dir=None):
    path = os.path.join(out_dir or DATA, name)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fields, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    put(path, buf.getvalue())
    return rows


def put(path, text):
    """Write only when the text changed, so that a rebuild leaves untouched files alone."""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            if f.read() == text:
                return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def d(text):
    return date.fromisoformat(text)


def span(start, end):
    return [start + timedelta(n) for n in range((end - start).days + 1)]


def weekend_days(day, sector="public", emirate=None):
    """Weekday numbers (Monday is 0) of the weekly rest days on that date.

    Federal government: Friday and Saturday until 31 December 2021, Saturday and Sunday from 1 January 2022
    (Friday is a half day). Sharjah's own government has Friday to Sunday from 2022. The private sector's
    rest day is set in each contract; the common pattern, used here, follows the federal week."""
    if day < WEEKEND_CHANGE:
        return (4, 5)
    if sector == "public" and (emirate or "").lower() == "sharjah":
        return (4, 5, 6)
    return (5, 6)


def is_weekend(day, sector="public"):
    return day.weekday() in weekend_days(day, sector)


def calendar_days(holiday, year, sector, hijri):
    """The days the rule names for that holiday and year, on the Umm al-Qura calendar or by fixed date."""
    old_private = sector == "private" and year < UNIFIED_FROM
    if holiday == "new_year":
        return [date(year, 1, 1)]
    if holiday == "commemoration_day":
        return [date(year, 11, 30)] if year < 2019 else [date(year, 12, 1)]
    if holiday == "national_day":
        return [date(year, 12, 2)] if old_private else [date(year, 12, 2), date(year, 12, 3)]
    if holiday in LUNAR_DAYS:
        def on(key):
            hits = [d(r["umm_al_qura"]) for r in hijri if r["key"] == key and r["umm_al_qura"][:4] == str(year)]
            return hits[0] if hits else None
        start = on(LUNAR_DAYS[holiday][0])
        if not start:
            return []
        if holiday == "eid_al_fitr":
            if old_private:                                  # the labour law of the time: two days
                return span(start, start + timedelta(1))
            if year < RESOLUTION_27_FROM:                    # 29 Ramadan to 3 Shawwal
                return span(on("ramadan_29"), start + timedelta(2))
            first = on("ramadan_30") or start                # 1 to 3 Shawwal, and 30 Ramadan when the month has 30 days
            return span(first, start + timedelta(2))
        if holiday == "eid_al_adha":
            return span(start, start + timedelta(2 if old_private else 3))
        return [start]
    return []


def hijri_label(holiday, year, hijri):
    if holiday not in LUNAR_DAYS:
        return ""
    for r in hijri:
        if r["key"] == LUNAR_DAYS[holiday][0] and r["umm_al_qura"][:4] == str(year):
            return r["hijri_date"]
    return ""


def tabular_date(holiday, year, hijri):
    if holiday not in LUNAR_DAYS:
        return ""
    label = hijri_label(holiday, year, hijri)
    for r in hijri:
        if r["hijri_date"] == label:
            return r["tabular"]
    return ""


def check(rows, rules):
    """Stops the build when a hand-kept row is incomplete or contradicts itself."""
    errors = []
    seen = set()
    for n, r in enumerate(rows, 2):
        where = f"announcements.csv line {n} ({r['year']} {r['holiday']} {r['sector']})"
        key = (r["year"], r["holiday"], r["sector"])
        if key in seen:
            errors.append(where + ": repeated")
        seen.add(key)
        if r["holiday"] not in NAMES:
            errors.append(where + ": unknown holiday")
        if r["sector"] not in SECTORS:
            errors.append(where + ": unknown sector")
        for field in ("start", "end", "announced_on", "issuer", "source_url", "source_title", "quote"):
            if not r[field].strip():
                errors.append(where + f": no {field}")
        if not r["source_url"].startswith("https://"):
            errors.append(where + ": source is not an https address")
        if r["source_type"] not in ("official", "press") or r["confidence"] not in ("high", "medium"):
            errors.append(where + ": source_type or confidence")
        if r["left_to_moon"] not in ("yes", "no"):
            errors.append(where + ": left_to_moon")
        try:
            start, end, told = d(r["start"]), d(r["end"]), d(r["announced_on"])
            if end < start or (end - start).days > 9:
                errors.append(where + ": dates")
            if told > start:
                errors.append(where + ": announced after it began")
            if r["work_resumes"] and d(r["work_resumes"]) <= end:
                errors.append(where + ": work resumes inside the holiday")
            if not (int(r["year"]) - 1 <= start.year <= int(r["year"])):
                errors.append(where + ": year")
        except ValueError:
            errors.append(where + ": a date is not a date")
    for n, r in enumerate(rules, 2):
        for field in ("announced_on", "effective_from", "kind", "title", "issuer", "source_url", "quote"):
            if not r[field].strip():
                errors.append(f"rules.csv line {n}: no {field}")
    if errors:
        sys.exit("\n".join(errors))


def known_until(rows, hijri):
    """The last date for which the announcements settle whether it is a holiday.

    When every holiday of the last year is announced, that is 31 December. When the next year has begun to be
    announced, it is two weeks before the earliest holiday of the law's list that has no announcement yet."""
    have = {(int(r["year"]), r["holiday"], r["sector"]) for r in rows if r["applies_to"] == "all"}
    complete = max(y for y, h, _ in have if h == "national_day")
    year, end = complete + 1, date(complete, 12, 31)
    open_days = [c[0] for h in LAW_LIST for s in SECTORS if (year, h, s) not in have
                 for c in [calendar_days(h, year, s, hijri)] if c]
    return max(end, min(open_days) - timedelta(NOTICE)) if open_days else date(year, 12, 31)


def build(out_dir=None, verbose=True):
    rows = read("announcements.csv")
    rules = read("rules.csv")
    hijri = read("hijri_calendar.csv")
    check(rows, rules)
    rows.sort(key=lambda r: (int(r["year"]), r["start"], ORDER.index(r["holiday"]), SECTORS.index(r["sector"])))

    # holidays.csv
    holidays = []
    for r in rows:
        year, start, end = int(r["year"]), d(r["start"]), d(r["end"])
        days = span(start, end)
        cal = calendar_days(r["holiday"], year, r["sector"], hijri) if r["applies_to"] == "all" else []
        off = [c for c in cal if c in days]
        single = len(days) == 1 and len(cal) == 1
        holidays.append({
            "year": year, "holiday": r["holiday"], "name": NAMES[r["holiday"]][0], "sector": r["sector"],
            "start": r["start"], "end": r["end"], "days": len(days),
            "working_days": sum(1 for x in days if not is_weekend(x, r["sector"])),
            "first_weekday": WEEKDAYS[start.weekday()], "last_weekday": WEEKDAYS[end.weekday()],
            "announced_on": r["announced_on"], "notice_days": (start - d(r["announced_on"])).days,
            "left_to_moon": r["left_to_moon"], "applies_to": r["applies_to"],
            "hijri_date": hijri_label(r["holiday"], year, hijri),
            "calendar_start": cal[0].isoformat() if cal else "", "calendar_end": cal[-1].isoformat() if cal else "",
            "tabular_start": tabular_date(r["holiday"], year, hijri),
            "calendar_days": len(cal) if cal else "", "calendar_days_off": len(off) if cal else "",
            "as_calendar": ("yes" if days == cal else "no") if cal else "",
            "shift_days": (start - cal[0]).days if single else "",
            "extra_days": len([x for x in days if x not in cal]) if cal else "",
            "issuer": r["issuer"], "source_type": r["source_type"], "source_url": r["source_url"],
        })
    write("holidays.csv", list(holidays[0]), holidays, out_dir)

    # days_off.csv
    days_off = []
    for r in rows:
        if r["applies_to"] != "all":
            continue
        for x in span(d(r["start"]), d(r["end"])):
            days_off.append({"date": x.isoformat(), "weekday": WEEKDAYS[x.weekday()], "sector": r["sector"],
                             "year": int(r["year"]), "holiday": r["holiday"], "name": NAMES[r["holiday"]][0],
                             "weekend": "yes" if is_weekend(x, r["sector"]) else "no",
                             "source_url": r["source_url"]})
    days_off.sort(key=lambda r: (r["date"], SECTORS.index(r["sector"])))
    write("days_off.csv", list(days_off[0]), days_off, out_dir)
    off = {s: {r["date"]: r["holiday"] for r in days_off if r["sector"] == s} for s in SECTORS}

    # long_weekends.csv
    longs = []
    for s in SECTORS:
        dates = sorted(d(x) for x in off[s])
        day, last = dates[0] - timedelta(7), dates[-1] + timedelta(7)
        run = []
        while day <= last:
            free = day.isoformat() in off[s] or is_weekend(day, s)
            if free:
                run.append(day)
            if (not free or day == last) and run:
                held = [x for x in run if x.isoformat() in off[s]]
                if held and len(run) >= LONG_WEEKEND:
                    names = []
                    for x in held:
                        if off[s][x.isoformat()] not in names:
                            names.append(off[s][x.isoformat()])
                    longs.append({"year": held[0].year, "sector": s, "start": run[0].isoformat(), "end": run[-1].isoformat(),
                                  "days": len(run), "holiday_days": len(held),
                                  "weekend_days": sum(1 for x in run if is_weekend(x, s)),
                                  "working_days_off": sum(1 for x in held if not is_weekend(x, s)),
                                  "first_weekday": WEEKDAYS[run[0].weekday()], "last_weekday": WEEKDAYS[run[-1].weekday()],
                                  "holidays": ";".join(names)})
                run = []
            day += timedelta(1)
    longs.sort(key=lambda r: (r["start"], SECTORS.index(r["sector"])))
    write("long_weekends.csv", list(longs[0]), longs, out_dir)

    # public_vs_private.csv
    pairs = []
    index = {(r["year"], r["holiday"], r["sector"]): r for r in holidays if r["applies_to"] == "all"}
    for (year, holiday, sector), pub in index.items():
        pri = index.get((year, holiday, "private"))
        if sector != "public" or not pri:
            continue
        a, b = set(span(d(pub["start"]), d(pub["end"]))), set(span(d(pri["start"]), d(pri["end"])))
        only_pub, only_pri = sorted(a - b), sorted(b - a)
        pairs.append({"year": year, "holiday": holiday, "name": pub["name"],
                      "public_start": pub["start"], "public_end": pub["end"], "public_days": pub["days"],
                      "private_start": pri["start"], "private_end": pri["end"], "private_days": pri["days"],
                      "same": "yes" if a == b else "no",
                      "public_only_days": len(only_pub),
                      "public_only_working_days": sum(1 for x in only_pub if not is_weekend(x, "public")),
                      "private_only_days": len(only_pri),
                      "public_only_dates": ";".join(x.isoformat() for x in only_pub),
                      "private_only_dates": ";".join(x.isoformat() for x in only_pri)})
    write("public_vs_private.csv", list(pairs[0]), pairs, out_dir)

    # by_year.csv: a year counts the days that fall inside it
    years = sorted({int(x[:4]) for s in SECTORS for x in off[s]})
    complete = {int(r["year"]) for r in rows if r["holiday"] == "national_day"}
    by_year = []
    for y in years:
        for s in SECTORS:
            mine = sorted(d(x) for x in off[s] if x[:4] == str(y))
            lost = [x for x in mine if not is_weekend(x, s)]
            runs = [r for r in longs if r["sector"] == s and r["start"][:4] == str(y)]
            block = [h for h in holidays if h["sector"] == s and h["year"] == y and h["applies_to"] == "all"]
            lunar = [h for h in block if NAMES[h["holiday"]][2] == "lunar"]
            by_year.append({"year": y, "sector": s, "complete": "yes" if y in complete else "no",
                            "holidays": len(block), "days_off": len(mine),
                            "on_weekend": len(mine) - len(lost), "working_days_off": len(lost),
                            "long_weekends": len(runs), "longest_break_days": max([r["days"] for r in runs], default=0),
                            "lunar_holidays": len(lunar),
                            "lunar_as_calendar": sum(1 for h in lunar if h["as_calendar"] == "yes"),
                            "median_notice_days": median([h["notice_days"] for h in lunar]) if lunar else ""})
    write("by_year.csv", list(by_year[0]), by_year, out_dir)

    # holiday_names.csv
    names = [{"holiday": k, "name": v[0], "name_ar": v[1], "kind": v[2], "calendar_days": RULE_TEXT[k]} for k, v in NAMES.items()]
    write("holiday_names.csv", list(names[0]), names, out_dir)

    # the bundle the two libraries read
    bundle = {
        "first_year": min(int(r["year"]) for r in rows), "last_year": max(int(r["year"]) for r in rows),
        "complete_years": sorted(complete),
        "known_until": known_until(rows, hijri).isoformat(),
        "weekend_change": WEEKEND_CHANGE.isoformat(),
        "names": {k: {"en": v[0], "ar": v[1], "kind": v[2]} for k, v in NAMES.items()},
        "holidays": [{"year": h["year"], "holiday": h["holiday"], "sector": h["sector"], "start": h["start"], "end": h["end"],
                      "announced_on": h["announced_on"], "applies_to": h["applies_to"], "source_type": h["source_type"], "source": h["source_url"]} for h in holidays],
    }
    text = json.dumps(bundle, ensure_ascii=False, indent=1) + "\n"
    if out_dir is None:
        put(os.path.join(ROOT, "python", "uae_holidays_announced", "data.json"), text)
        put(os.path.join(ROOT, "js", "data.js"), "// Written by tools/build.py from data/announcements.csv.\nexport default " + text.rstrip() + ";\n")
    else:
        put(os.path.join(out_dir, "data.json"), text)
    if verbose:
        print(f"{len(rows)} announcements, {len(days_off)} days off, {len(longs)} long weekends, {len(pairs)} pairs, {len(by_year)} year rows")
    return {"holidays": holidays, "days_off": days_off, "long_weekends": longs, "pairs": pairs, "by_year": by_year}


def median(values):
    v = sorted(values)
    n = len(v)
    m = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    return int(m) if m == int(m) else m


if __name__ == "__main__":
    build()
