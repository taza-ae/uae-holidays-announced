"""UAE public holidays as they were officially announced, for the federal government and the private sector.

    >>> import uae_holidays_announced as uae
    >>> uae.is_holiday("2026-12-04", sector="public"), uae.is_holiday("2026-12-04", sector="private")
    (True, False)
    >>> [h["start"] for h in uae.holidays(2026) if h["holiday"] == "mawlid"]
    ['2026-08-28']

Every date comes from an announcement listed with its source in data/announcements.csv of
https://github.com/taza-ae/uae-holidays-announced . Nothing here is predicted: a year that has not been
announced raises NotAnnounced instead of returning a guess. Standard library only.

A year becomes known piece by piece. Its first holidays are returned as soon as they are announced, with
"year_complete": False, and known_until() is the last date for which the functions answer.
"""
import json
import os
from datetime import date, datetime, timedelta

__all__ = ["holidays", "days_off", "is_holiday", "holiday_on", "weekend", "is_weekend", "is_working_day",
           "long_weekends", "working_days_between", "next_holiday", "years", "year_complete",
           "known_until", "NotAnnounced", "SECTORS"]
__version__ = "1.1.0"

SECTORS = ("public", "private")
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json"), encoding="utf-8") as _f:
    _DATA = json.load(_f)
_WEEKEND_CHANGE = date.fromisoformat(_DATA["weekend_change"])
_COMPLETE = set(_DATA["complete_years"])
_KNOWN_UNTIL = date.fromisoformat(_DATA["known_until"])
_OFF = {s: {} for s in SECTORS}
for _h in _DATA["holidays"]:
    if _h["applies_to"] == "all":
        _day, _end = date.fromisoformat(_h["start"]), date.fromisoformat(_h["end"])
        while _day <= _end:
            _OFF[_h["sector"]][_day] = _h
            _day += timedelta(1)


class NotAnnounced(LookupError):
    """The date or the year is outside what has been announced, so there is no answer to give."""


def _date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def _sector(sector):
    if sector not in SECTORS:
        raise ValueError("sector is 'public' (federal government) or 'private'")
    return sector


def _record():
    first, last = min(_COMPLETE), max(_COMPLETE)
    until = f"{_KNOWN_UNTIL.day} {_KNOWN_UNTIL:%B %Y}"
    return (f"the record covers {first} to {last}" + (f" in full and {_KNOWN_UNTIL.year} up to {until}" if _KNOWN_UNTIL.year > last else "")
            + ". Later holidays are added when they are announced, usually one to two weeks ahead")


def _known_year(year):
    year = int(year)
    if year not in _COMPLETE and not any(h["year"] == year for h in _DATA["holidays"]):
        raise NotAnnounced(f"{year} has not been announced: {_record()}")
    return year


def _known_day(day):
    if day.year < min(_COMPLETE) or day > _KNOWN_UNTIL:
        raise NotAnnounced(f"{day} is outside the announced dates: {_record()}")


def years():
    """The years for which every holiday has been announced."""
    return sorted(_COMPLETE)


def year_complete(year):
    """True when every holiday of the year has been announced, False when none or only some have."""
    return int(year) in _COMPLETE


def known_until():
    """The last date for which the announcements settle whether it is a holiday or a working day."""
    return _KNOWN_UNTIL


def holidays(year, sector="private"):
    """The holidays of a year as announced: a list of dicts with holiday, name, name_ar, start, end, days,
    announced_on, source, source_type and year_complete, in date order. One-off closures are included; leave for a
    group of people is not.

    source_type is "official" or "press" (a newspaper's report of the announcement). year_complete is False while
    the later holidays of that year are still to be announced, so the list is only its beginning."""
    _sector(sector)
    year = _known_year(year)
    out = []
    for h in _DATA["holidays"]:
        if h["year"] == year and h["sector"] == sector and h["applies_to"] == "all":
            names = _DATA["names"][h["holiday"]]
            start, end = date.fromisoformat(h["start"]), date.fromisoformat(h["end"])
            out.append({"holiday": h["holiday"], "name": names["en"], "name_ar": names["ar"], "start": h["start"],
                        "end": h["end"], "days": (end - start).days + 1, "announced_on": h["announced_on"],
                        "source": h["source"], "source_type": h["source_type"], "year_complete": year in _COMPLETE})
    return sorted(out, key=lambda h: h["start"])


def days_off(year, sector="private"):
    """Every date of the calendar year that was a public holiday, as a sorted list of dates.
    For a year with year_complete(year) False these are the days announced so far."""
    _sector(sector)
    year = _known_year(year)
    return sorted(day for day in _OFF[sector] if day.year == year)


def holiday_on(day, sector="private"):
    """The holiday key for that date ('eid_al_fitr', 'national_day', ...) or None."""
    day = _date(day)
    _sector(sector)
    hit = _OFF[sector].get(day)
    if hit is None:
        _known_day(day)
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
    """Working days from first to last, both included. Raises NotAnnounced when the range runs past known_until()."""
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
    year = _known_year(year)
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
            "announced_on": h["announced_on"], "source": h["source"], "source_type": h["source_type"]}
