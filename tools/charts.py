#!/usr/bin/env python3
"""Draw the README charts (img/) and the plain charts for reuse (figures/) from data/holidays.csv.

    python3 tools/charts.py

Standard library only.
"""
import csv
import os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "'DejaVu Sans', 'Liberation Sans', Arial, Helvetica, sans-serif"
SOURCE = "Data: Taza (taza.ae) from official UAE holiday announcements"

THEMES = {
    "light": dict(bg="#ffffff", ink="#14233a", ink2="#5a6677", grid="#e2e7ee", soft="#cfe2fb", main="#1757ac", accent="#f47230"),
    "dark": dict(bg="#0d1117", ink="#eef2f7", ink2="#a3afbf", grid="#2a3647", soft="#22395a", main="#4a9af0", accent="#f08a4b"),
    "plain": dict(bg="#ffffff", ink="#202122", ink2="#54595d", grid="#dcdcdc", soft="#d6e6fa", main="#1757ac", accent="#f47230"),
}
SINGLE = (("islamic_new_year", "Islamic New Year", "main"), ("mawlid", "Prophet's birthday", "accent"))
NOTICE = (("eid_al_fitr", "Eid al-Fitr"), ("eid_al_adha", "Arafat Day and Eid al-Adha"), ("islamic_new_year", "Islamic New Year"),
          ("mawlid", "Prophet's birthday"), ("national_day", "National Day"))


def rows(sector="private"):
    with open(os.path.join(ROOT, "data", "holidays.csv"), newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r["sector"] == sector and r["applies_to"] == "all"]


def write_if_changed(path, text):
    data = text.encode("utf-8")
    if os.path.exists(path) and open(path, "rb").read() == data:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    print("written", os.path.relpath(path, ROOT))


def t(s):
    return escape(str(s))


def median(values):
    v = sorted(values)
    return v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2


def shifts(theme, title=True):
    """Day off against the calendar date, for the two one-day Hijri holidays, year by year."""
    c = THEMES[theme]
    data = [r for r in rows() if r["shift_days"] != "" and r["holiday"] in [k for k, _, _ in SINGLE]]
    years = sorted({int(r["year"]) for r in data})
    W, H = 1200, 600
    L, R = 150, 40
    top = 150 if title else 50
    base = H - 120
    LOW, HIGH = -2, 3
    Y = lambda v: base - (v - LOW) / (HIGH - LOW) * (base - top)
    step = (W - L - R) / len(years)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">',
         f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>']
    if title:
        o.append(f'<text x="40" y="58" font-size="30" font-weight="700" fill="{c["ink"]}">The date on the calendar and the day off that was announced</text>')
        o.append(f'<text x="40" y="92" font-size="19" fill="{c["ink2"]}">UAE, days between the Umm al-Qura calendar date and the public holiday as announced. Zero: the same day.</text>')
    for g in range(LOW, HIGH + 1):
        zero = g == 0
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(g):.1f}" y2="{Y(g):.1f}" stroke="{c["ink2"] if zero else c["grid"]}" stroke-width="{2 if zero else 1}"/>')
        label = "calendar date" if zero else (f"{g} day{'s' if abs(g) > 1 else ''} later" if g > 0 else f"{-g} day{'s' if abs(g) > 1 else ''} earlier")
        o.append(f'<text x="{L - 12}" y="{Y(g) + 5:.1f}" font-size="15" text-anchor="end" font-weight="{700 if zero else 400}" fill="{c["ink"] if zero else c["ink2"]}">{label}</text>')
    for i, year in enumerate(years):
        cx = L + step * i + step / 2
        o.append(f'<text x="{cx:.1f}" y="{base + 34}" font-size="16" text-anchor="middle" fill="{c["ink"]}">{year}</text>')
        for n, (key, _, colour) in enumerate(SINGLE):
            hit = [r for r in data if int(r["year"]) == year and r["holiday"] == key]
            if not hit:
                continue
            v = int(hit[0]["shift_days"])
            x = cx + (n - 0.5) * 30
            if v:
                o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{Y(0):.1f}" y2="{Y(v):.1f}" stroke="{c[colour]}" stroke-width="5" stroke-linecap="round"/>')
            o.append(f'<circle cx="{x:.1f}" cy="{Y(v):.1f}" r="{9 if v else 7}" fill="{c[colour]}" stroke="{c["bg"]}" stroke-width="2"/>')
            if v > 0:
                o.append(f'<text x="{x:.1f}" y="{Y(v) - 16:.1f}" font-size="15" font-weight="700" text-anchor="middle" fill="{c["ink"]}">+{v}</text>')
            elif v < 0:
                o.append(f'<text x="{x + 16:.1f}" y="{Y(v) + 5:.1f}" font-size="15" font-weight="700" fill="{c["ink"]}">\u2212{-v}</text>')
    x = 40
    for key, name, colour in SINGLE:
        o.append(f'<circle cx="{x + 8}" cy="{H - 27}" r="8" fill="{c[colour]}"/>')
        o.append(f'<text x="{x + 24}" y="{H - 22}" font-size="15" fill="{c["ink2"]}">{t(name)}</text>')
        x += 40 + len(name) * 8.6
    o.append(f'<text x="{W - 40}" y="{H - 22}" font-size="15" text-anchor="end" fill="{c["ink2"]}">{t(SOURCE)}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


def notice(theme, title=True):
    """How many days before a holiday its dates were announced: one dot a year, private sector."""
    c = THEMES[theme]
    data = rows()
    W = 1200
    L, R = 300, 60
    top = 150 if title else 40
    band = 70
    H = top + band * len(NOTICE) + 110
    MAX = 40
    X = lambda v: L + min(v, MAX) / MAX * (W - L - R)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">',
         f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>']
    if title:
        o.append(f'<text x="40" y="58" font-size="30" font-weight="700" fill="{c["ink"]}">How much notice a UAE public holiday comes with</text>')
        o.append(f'<text x="40" y="92" font-size="19" fill="{c["ink2"]}">Days from the announcement to the first day off, private sector. One dot for each year; the bar is the median.</text>')
    for g in range(0, MAX + 1, 5):
        o.append(f'<line x1="{X(g):.1f}" x2="{X(g):.1f}" y1="{top - 8}" y2="{top + band * len(NOTICE)}" stroke="{c["grid"]}" stroke-width="1"/>')
        o.append(f'<text x="{X(g):.1f}" y="{top + band * len(NOTICE) + 26}" font-size="15" text-anchor="middle" fill="{c["ink2"]}">{g}{"+" if g == MAX else ""}</text>')
    o.append(f'<text x="{(L + W - R) / 2:.1f}" y="{top + band * len(NOTICE) + 52}" font-size="15" text-anchor="middle" fill="{c["ink2"]}">days of notice</text>')
    for i, (key, name) in enumerate(NOTICE):
        cy = top + band * i + band / 2
        values = sorted(int(r["notice_days"]) for r in data if r["holiday"] == key)
        m = median(values)
        o.append(f'<text x="{L - 18}" y="{cy - 2:.1f}" font-size="19" text-anchor="end" fill="{c["ink"]}">{t(name)}</text>')
        o.append(f'<text x="{L - 18}" y="{cy + 19:.1f}" font-size="14" text-anchor="end" fill="{c["ink2"]}">median {m:g} days, {len(values)} years</text>')
        o.append(f'<rect x="{X(m) - 3:.1f}" y="{cy - 24:.1f}" width="6" height="48" rx="3" fill="{c["accent"]}"/>')
        seen = {}
        for v in values:
            n = seen.get(min(v, MAX), 0)
            seen[min(v, MAX)] = n + 1
            lift = ((n + 1) // 2) * 14 * (-1 if n % 2 else 1)
            o.append(f'<circle cx="{X(v):.1f}" cy="{cy + lift:.1f}" r="7" fill="{c["main"]}" fill-opacity="0.78" stroke="{c["bg"]}" stroke-width="1.5"/>')
    o.append(f'<text x="{W - 40}" y="{H - 22}" font-size="15" text-anchor="end" fill="{c["ink2"]}">{t(SOURCE)}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


def main():
    for theme in ("light", "dark"):
        write_if_changed(os.path.join(ROOT, "img", f"shift-{theme}.svg"), shifts(theme))
        write_if_changed(os.path.join(ROOT, "img", f"notice-{theme}.svg"), notice(theme))
    write_if_changed(os.path.join(ROOT, "figures", "UAE_public_holidays_calendar_date_and_day_off.svg"), shifts("plain", title=False))
    write_if_changed(os.path.join(ROOT, "figures", "UAE_public_holidays_days_of_notice.svg"), notice("plain", title=False))


if __name__ == "__main__":
    main()
