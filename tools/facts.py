#!/usr/bin/env python3
"""Writes FACTS.md and the figures block of README.md from the tables, so that no number is typed by hand.

    python3 tools/facts.py
"""
import csv
import os
from collections import Counter
from datetime import date

import build

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START, END = "<!-- figures:start -->", "<!-- figures:end -->"
ONE_DAY = ("isra_miraj", "islamic_new_year", "mawlid")
LUNAR = ONE_DAY + ("eid_al_fitr", "eid_al_adha")
MONTHS = "January February March April May June July August September October November December".split()


def table(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def put(path, text):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            if f.read() == text:
                return
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("written", os.path.relpath(path, ROOT))


def median(values):
    v = sorted(values)
    m = v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2
    return f"{m:g}"


def day(text):
    x = date.fromisoformat(text)
    return f"{x.day} {MONTHS[x.month - 1]} {x.year}"


def short(text):
    x = date.fromisoformat(text)
    return f"{x.day} {MONTHS[x.month - 1][:3]}"


def facts():
    ann, hol = table("announcements.csv"), table("holidays.csv")
    pairs, years, longs = table("public_vs_private.csv"), table("by_year.csv"), table("long_weekends.csv")
    full = [y for y in years if y["complete"] == "yes"]
    first, last = full[0]["year"], full[-1]["year"]
    private = [h for h in hol if h["sector"] == "private" and h["applies_to"] == "all"]
    public = [h for h in hol if h["sector"] == "public" and h["applies_to"] == "all"]
    out = {}

    official = sum(r["source_type"] == "official" for r in ann)
    out["coverage"] = (f"The table holds {len(ann)} announced holidays for {first} to {last} and the first of {int(last) + 1}, "
                       f"one row for each holiday, year and sector. {official} rest on an official page "
                       f"(the state news agency, the sites of the two bodies that issue the circulars, the legislation portal) and {len(ann) - official} on a press report of the announcement.")

    press = [r for r in ann if r["source_type"] == "press"]
    named = {}
    for r in press:
        named.setdefault((r["year"], build.NAMES[r["holiday"]][0]), []).append("federal" if r["sector"] == "public" else "private")
    out["press"] = (f"{official} of the {len(ann)} rows cite an official page. The other {len(press)} cite a newspaper's report of the announcement and are marked `press`: "
                    + "; ".join(f"{name} {year} ({' and '.join(who)})" for (year, name), who in named.items()) + ".")

    one = [h for h in private if h["holiday"] in ONE_DAY]
    shift = Counter(int(h["shift_days"]) for h in one)
    far = sum(n for v, n in shift.items() if abs(v) >= 2)
    near = sum(n for v, n in shift.items() if abs(v) == 1)
    out["one_day"] = (f"Of {len(one)} one-day Hijri holidays in {first} to {last} (Islamic New Year, the Prophet's birthday, Isra and Mi'raj), "
                      f"{shift[0]} were given on the date the Umm al-Qura calendar shows in advance. {near} fell one day away and "
                      f"{far} two or three days away.")
    worst = sorted((h for h in one if abs(int(h["shift_days"])) == 3), key=lambda h: h["year"])
    out["three_days"] = ("The day off was three days after the calendar date " + str(len(worst)) + " times: "
                         + "; ".join(f"{h['name']} {h['year']} (calendar {short(h['calendar_start'])}, day off {h['first_weekday']} {short(h['start'])})" for h in worst) + ".")

    lunar_pri = [h for h in private if h["holiday"] in LUNAR]
    lunar_pub = [h for h in public if h["holiday"] in LUNAR]
    same_pri = sum(h["as_calendar"] == "yes" for h in lunar_pri)
    same_pub = sum(h["as_calendar"] == "yes" for h in lunar_pub)
    out["as_calendar"] = (f"Taking every Hijri holiday with the rule of its year, the announced days were exactly the days a calendar "
                          f"computed in advance gives in {same_pri} of {len(lunar_pri)} cases for the private sector and {same_pub} of {len(lunar_pub)} for the federal government.")

    notice = [int(h["notice_days"]) for h in lunar_pri]
    out["notice"] = (f"A Hijri holiday was announced a median of {median(notice)} days before its first day off (private sector, {len(notice)} holidays); "
                     f"the shortest notice was {min(notice)} days and the longest {max(notice)}.")
    moon = sum(r["left_to_moon"] == "yes" for r in ann)
    out["moon"] = (f"{moon} of {len(ann)} announcements left the start or the end of the holiday to the moon sighting: "
                   f"they named Hijri days, or added a day if Ramadan ran to 30.")

    differ = [p for p in pairs if p["same"] == "no"]
    since = [p for p in differ if int(p["year"]) >= 2019]
    extra = sum(int(p["public_only_working_days"]) for p in differ)
    out["sectors"] = (f"The federal government and the private sector had different days in {len(differ)} of {len(pairs)} holidays; "
                      f"the difference always went to the public sector, {extra} working days in all. "
                      f"{len(since)} of those cases came after the two sectors were given equal holidays in 2019: "
                      + ", ".join(f"{p['name']} {p['year']}" for p in since) + ".")

    pri_years = [y for y in full if y["sector"] == "private"]
    pub_years = [y for y in full if y["sector"] == "public"]
    lo = min(pri_years, key=lambda y: int(y["working_days_off"]))
    hi = max(pri_years, key=lambda y: int(y["working_days_off"]))
    out["working_days"] = (f"Holidays took between {lo['working_days_off']} ({lo['year']}) and {hi['working_days_off']} ({hi['year']}) working days out of a private-sector year, "
                           f"and between {min(int(y['working_days_off']) for y in pub_years)} and {max(int(y['working_days_off']) for y in pub_years)} out of a federal one.")
    wk = sum(int(y["on_weekend"]) for y in pri_years)
    tot = sum(int(y["days_off"]) for y in pri_years)
    out["weekend"] = (f"{wk} of {tot} private-sector holiday days in {first} to {last} fell on the weekend of the time "
                      f"({100 * wk / tot:.0f}%). Under the rule in force since 2025 such a day is not carried over.")

    top = max(int(r["days"]) for r in longs)
    best = [r for r in longs if int(r["days"]) == top]
    out["longest"] = (f"The longest unbroken break was {top} days, {len([r for r in best if r['sector'] == 'public'])} times for the federal government "
                      f"({', '.join(sorted({r['year'] for r in best if r['sector'] == 'public'}))})"
                      + (f" and {len([r for r in best if r['sector'] == 'private'])} for the private sector ({', '.join(sorted({r['year'] for r in best if r['sector'] == 'private'}))})." if any(r["sector"] == "private" for r in best) else "."))

    comm = sorted(int(h["year"]) for h in private if h["holiday"] == "commemoration_day")
    out["commemoration"] = (f"Commemoration Day was a day off for the last time in {comm[-1]}. It is not on the Cabinet's list from {comm[-1] + 1}, "
                            f"and Isra and Mi'raj was a holiday for the last time in {max(int(h['year']) for h in private if h['holiday'] == 'isra_miraj')}.")
    lib = table("library_check.csv")
    pri = [r for r in lib if r["sector"] == "private"]
    pub = [r for r in lib if r["sector"] == "public"]
    out["library"] = (f"Set against the Python `holidays` library, version {lib[0]['version']}, the announced days are the same for "
                      f"{sum(r['exact'] == 'yes' for r in pri)} of {len(pri)} private-sector years and {sum(r['exact'] == 'yes' for r in pub)} of {len(pub)} federal years; "
                      f"over the ten years {sum(int(r['only_announced']) for r in pub)} federal days off are not in it and {sum(int(r['only_in_library']) for r in pub)} of its days were not days off.")
    return out, {"first": first, "last": last, "one": one, "pri_years": pri_years, "pub_years": pub_years}


def facts_md(f):
    lines = ["# Facts", "",
             "Each line below is written by `tools/facts.py` from the tables in `data/`. Quote any of them with the credit line",
             "\"Source: Taza (https://taza.ae), uae-holidays-announced\".", ""]
    lines += [f"{n}. {text}" for n, text in enumerate(f.values(), 1)]
    lines += ["", "\"Calendar date\" means the Umm al-Qura calendar as built into ICU, the calendar most software uses to place a Hijri day ahead of time.",
              "The UAE fixes its own Hijri months by moon sighting, so a one-day gap can be the moon; a gap of two or three days is a decision to move the day off.", ""]
    return "\n".join(lines)


def readme_block(f, x):
    o = [START, "", f["press"], "", f["one_day"] + " " + f["notice"], "",
         "**One-day Hijri holidays: the calendar date and the day off**", "",
         "| Year | Holiday | Calendar date | Day off announced | Gap |", "|---|---|---|---|---|"]
    for h in x["one"]:
        gap = int(h["shift_days"])
        o.append(f"| {h['year']} | {h['name']} | {h['first_weekday'] if not gap else date.fromisoformat(h['calendar_start']).strftime('%A')} {short(h['calendar_start'])} "
                 f"| {h['first_weekday']} {short(h['start'])} | {'same day' if not gap else f'{gap:+d} day' + ('s' if abs(gap) > 1 else '')} |")
    o += ["", "**Days off by year**", "",
          "| Year | Private: days off | of them working days | Federal: days off | of them working days | Longest break, private | federal |", "|---|---|---|---|---|---|---|"]
    for pri, pub in zip(x["pri_years"], x["pub_years"]):
        o.append(f"| {pri['year']} | {pri['days_off']} | {pri['working_days_off']} | {pub['days_off']} | {pub['working_days_off']} | {pri['longest_break_days']} days | {pub['longest_break_days']} days |")
    o += ["", f["sectors"], "", f["library"] + " Year by year: [`data/library_check.csv`](data/library_check.csv).", "", END]
    return "\n".join(o)


def main():
    f, x = facts()
    put(os.path.join(ROOT, "FACTS.md"), facts_md(f))
    path = os.path.join(ROOT, "README.md")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        if START in text and END in text:
            put(path, text[:text.index(START)] + readme_block(f, x) + text[text.index(END) + len(END):])
    return f


if __name__ == "__main__":
    for line in main().values():
        print("-", line)
