"""UAE public holidays as they were officially announced, for the federal government and the private sector.

    >>> import uae_holidays_announced as uae
    >>> uae.is_holiday("2026-12-04", sector="public"), uae.is_holiday("2026-12-04", sector="private")
    (True, False)
    >>> [h["start"] for h in uae.holidays(2026) if h["holiday"] == "mawlid"]
    ['2026-08-28']

Every date comes from an announcement listed with its source in data/announcements.csv of
https://github.com/taza-ae/uae-holidays-announced . Nothing here is predicted: a year that has not been
announced raises NotAnnounced instead of returning a guess. Standard library only.
"""
import json
import os
from datetime import date, timedelta

__all__ = ["holidays", "days_off", "is_holiday", "holiday_on", "weekend", "is_weekend", "is_working_day",
           "long_weekends", "working_days_between", "next_holiday", "years", "NotAnnounced", "SECTORS"]
__version__ = "1.0.0"

SECTORS = ("public", "private")
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json"), encoding="utf-8") as _f:
    _DATA = json.load(_f)
_WEEKEND_CHANGE = date.fromisoformat(_DATA["weekend_change"])
_COMPLETE = set(_DATA["complete_years"])
_OFF = {s: {} for s in SECTORS}
for _h in _DATA["holidays"]:
    if _h["applies_to"] == "all":
        _day, _end = date.fromisoformat(_h["start"]), date.fromisoformat(_h["end"])
        while _day <= _end:
            _OFF[_h["sector"]][_day] = _h
            _day += timedelta(1)


class NotAnnounced(LookupError):
    """The year is outside what has been announced, so there is no answer to give."""


def _date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def _sector(sector):
    if sector not in SECTORS:
        raise ValueError("sector is 'public' (federal government) or 'private'")
    return sector


def _known(year):
    if year not in _COMPLETE:
        first, last = min(_COMPLETE), max(_COMPLETE)
        raise NotAnnounced(f"{year}: the announced years are {first} to {last}")


def years():
    """The years for which every holiday has been announced."""
    return sorted(_COMPLETE)


def holidays(year, sector="private"):
    """The holidays of a year as announced: a list of dicts with holiday, name, name_ar, start, end, days,
    announced_on and source, in date order. One-off closures are included; leave for a group of people is not."""
    _sector(sector)
    _known(year)
    out = []
    for h in _DATA["holidays"]:
        if h["year"] == year and h["sector"] == sector and h["applies_to"] == "all":
            names = _DATA["names"][h["holiday"]]
            start, end = date.fromisoformat(h["start"]), date.fromisoformat(h["end"])
            out.append({"holiday": h["holiday"], "name": names["en"], "name_ar": names["ar"], "start": h["start"],
                        "end": h["end"], "days": (end - start).days + 1, "announced_on": h["announced_on"],
                        "source": h["source"]})
    return sorted(out, key=lambda h: h["start"])


def days_off(year, sector="private"):
    """Every date of the calendar year that was a public holiday, as a sorted list of dates."""
    _sector(sector)
    _known(year)
    return sorted(day for day in _OFF[sector] if day.year == year)


def holiday_on(day, sector="private"):
    """The holiday key for that date ('eid_al_fitr', 'national_day', ...) or None."""
    day = _date(day)
    _sector(sector)
    hit = _OFF[sector].get(day)
    if hit is None:
        _known(day.year)
        return None
    return hit["holiday"]


def is_holiday(day, sector="private"):
    """True when the date was announced as a public holiday for that sector."""
    return holiday_on(day, sector) is not None


def weekend(day, sector="private", emirate=None):
    """The weekly rest days in force on that date, as weekday names.

    Federal government: Friday and Saturday until 31 December 2021, Saturday and Sunday from 1 January 2022
    (Friday is a half day). Sharjah's own government: Friday to Sunday from 2022. The private sector's rest
    day is set in each contract; the answer here is the common pattern, which follows the federal week."""
    day = _date(day)
    _sector(sector)
    if day < _WEEKEND_CHANGE:
        return ("Friday", "Saturday")
    if sector == "public" and (emirate or "").strip().lower() == "sharjah":
        return ("Friday", "Saturday", "Sunday")
    return ("Saturday", "Sunday")


def is_weekend(day, sector="private", emirate=None):
    day = _date(day)
    return WEEKDAYS[day.weekday()] in weekend(day, sector, emirate)


def is_working_day(day, sector="private", emirate=None):
    """True when the date is neither a weekly rest day nor an announced holiday."""
    day = _date(day)
    return not is_weekend(day, sector, emirate) and not is_holiday(day, sector)


def working_days_between(first, last, sector="private", emirate=None):
    """Working days from first to last, both included."""
    first, last = _date(first), _date(last)
    count = 0
    while first <= last:
        count += is_working_day(first, sector, emirate)
        first += timedelta(1)
    return count


def long_weekends(year, sector="private", at_least=3):
    """Runs of days off in a row (holidays and weekends together) that hold a holiday and begin in that year:
    a list of dicts with start, end, days and holidays."""
    _sector(sector)
    _known(year)
    out, run = [], []
    day, last = date(year, 1, 1) - timedelta(10), date(year, 12, 31) + timedelta(10)
    while day <= last:
        free = day in _OFF[sector] or is_weekend(day, sector)
        if free:
            run.append(day)
        if (not free or day == last) and run:
            held = [x for x in run if x in _OFF[sector]]
            if held and len(run) >= at_least and run[0].year == year:
                names = []
                for x in held:
                    if _OFF[sector][x]["holiday"] not in names:
                        names.append(_OFF[sector][x]["holiday"])
                out.append({"start": run[0].isoformat(), "end": run[-1].isoformat(), "days": len(run), "holidays": names})
            run = []
        day += timedelta(1)
    return out


def next_holiday(day, sector="private"):
    """The first announced holiday that starts on or after the date, or None when nothing later is announced."""
    day = _date(day)
    _sector(sector)
    later = [h for h in _DATA["holidays"]
             if h["sector"] == sector and h["applies_to"] == "all" and date.fromisoformat(h["start"]) >= day]
    if not later:
        return None
    h = min(later, key=lambda h: h["start"])
    names = _DATA["names"][h["holiday"]]
    return {"holiday": h["holiday"], "name": names["en"], "name_ar": names["ar"], "start": h["start"], "end": h["end"],
            "announced_on": h["announced_on"], "source": h["source"]}
