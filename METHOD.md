# Method

## What a row of `announcements.csv` is

One holiday in one year for one sector, as it was announced. `start` and `end` are the first and the last day of the
holiday named by the announcement. The row carries the body that announced it, the date of the announcement, the
address of the page, its title, and one sentence quoted from it that states the dates.

Two sectors are kept apart because they are told apart: the Federal Authority for Government Human Resources (FAHR)
issues a circular for ministries and federal entities, the Ministry of Human Resources and Emiratisation (MoHRE) one
for private-sector employers, and the Cabinet at times decides for both. "Public" in this repository means the
federal government.

Where an official page could be read, it is the source (`source_type` is `official`): the Emirates News Agency
(WAM), which carries the circulars, the two bodies' own sites, the UAE legislation portal and the government portal
u.ae. Where the circular is not on an official English page, the row rests on a newspaper's report of it and says
`press`.

## How the rows were collected

Each announcement was found through the news agency's archive and the two bodies' news pages, opened, and the
sentence with the dates copied. The dates in the row were then checked against the weekdays the sentence names; a
test repeats that check on every run (`test_weekdays_named_in_a_quote_match_the_dates`).

Choices made while collecting:

- **Arafat Day and Eid al-Adha are one row.** They are announced as one holiday of four days.
- **A holiday announced in Hijri terms** ("from 29 Ramadan until 3 Shawwal") is entered with the Gregorian dates it
  turned out to have after the moon sighting; `left_to_moon` is `yes` and the note names the sighting.
- **Commemoration Day and National Day** are announced together and entered as two rows from the same source.
- **The year of a holiday** is the year of its occasion: the New Year 2018 holiday of the federal government began
  on 31 December 2017 and belongs to 2018.
- **2017, the Prophet's birthday.** One circular covered the Prophet's birthday, Commemoration Day and National Day
  as a single break and did not say which day was which. The break is entered under Commemoration Day and National
  Day, and there is no separate row for the Prophet's birthday that year.
- **2018, Commemoration Day.** 30 November fell on a Friday and no day off was announced, so there is no row; the
  Cabinet's notice is in `rules.csv`.
- **Leave for a group of people** is kept with `applies_to` naming the group and is left out of the days off: the
  day of the Papal Mass in 2019 was a holiday only for private-sector employees with a permit to attend.
- **A closure that is not a holiday** is kept when work was suspended for everyone: the three days of mourning in
  May 2022.
- `confidence` is `high` when the page states the dates of the row, and `medium` when part of the row is worked out:
  a Gregorian date from a Hijri one, a day inside a combined break, or a press report in place of the circular.

## The calendar computed in advance

`tools/hijri.mjs` writes the Gregorian date of each Hijri holiday day on two calendars that need no observation: the
Umm al-Qura calendar and the tabular (arithmetic) Islamic calendar, both as built into ICU, the library behind date
handling in browsers, Node, Java and many others. This is what a program has to go on before an announcement.

For each row, `tools/build.py` takes the days the rule of that year names and places them with the Umm al-Qura
calendar:

| Holiday | Days by rule |
|---|---|
| New Year | 1 January |
| Isra and Mi'raj | 27 Rajab, until 2018 |
| Eid al-Fitr | 29 Ramadan to 3 Shawwal until 2024; from 2025, 1 to 3 Shawwal, and 30 Ramadan when Ramadan has 30 days. Private sector until 2018: 1 and 2 Shawwal |
| Arafat Day and Eid al-Adha | 9 to 12 Dhu al-Hijjah. Private sector until 2018: 9 to 11 |
| Islamic New Year | 1 Muharram |
| Prophet's birthday | 12 Rabi' al-Awwal |
| Commemoration Day | 30 November until 2018, 1 December from 2019 to 2022 |
| National Day | 2 and 3 December. Private sector until 2018: 2 December |

The rules from 2019 are in `rules.csv` with their sources. The private-sector rule before 2019 is taken from the
announcements of 2017 and 2018, which name the days ("the first and second days of Shawwal").

`holidays.csv` then says, for each row: how many of the calendar days were off (`calendar_days_off`), whether the
announced days were exactly the calendar days (`as_calendar`), how many announced days were outside them
(`extra_days`), and, for a one-day holiday, how many days the day off was from the calendar date (`shift_days`).

A gap has two possible causes and the table does not separate them by itself. The UAE's own month can begin a day
away from the Umm al-Qura month, so a gap of one day can be the moon. A gap of two or three days is a decision to
give the day next to the weekend. The note of the row says which, where the announcement or the sighting says so.

## Weekends, working days and long weekends

- Federal government: Friday and Saturday until 31 December 2021; Saturday and Sunday from 1 January 2022, with a
  half day on Friday that is counted as a working day here.
- Private sector: the same days are assumed. The law leaves the rest day to the contract, so this is the common
  pattern, not a rule.
- `working_days` of a holiday are its days that do not fall on that weekend.
- A long weekend is a run of at least three days in a row, each a holiday or a weekend day, with at least one holiday
  in it.
- `by_year.csv` counts the days that fall inside the calendar year.
- `notice_days` is the number of days from the announcement to the first day of the holiday. For New Year, and for
  years when a Cabinet list fixed a date long ahead, the source cited can be that list, which makes the notice long;
  the facts and the chart about notice therefore use Hijri holidays and National Day only.

## A year that is not complete yet

A year is complete when its National Day has been announced. Before that, the functions return the holidays announced
so far and say that the year is not complete. They answer for single dates up to `known_until`, written by
`tools/build.py`: two weeks before the earliest holiday on the list of Cabinet Resolution No. 27 of 2024 that has no
announcement yet, by the Umm al-Qura calendar. Two weeks, because a holiday can be moved inside its week and the moon
can shift it by a day.

## Checks

- The build stops when a hand-kept row lacks a source, a quote or a date, or when its dates contradict each other.
- Tests: every row has a source and a quote; official rows point to official sites; the two sectors have the same
  set of holidays; no two holidays of a sector overlap; weekdays named in quotes match the dates; the derived tables
  and the bundle are exactly what the build writes; long weekends are unbroken; a dozen cases read by hand.
- The Python and the JavaScript functions are run side by side on every year and must agree.

## Limits

- The record starts in 2017. Earlier announcements are less complete on the official sites.
- Emirate governments, schools, banks and free zones are not covered.
- For seven rows the announcement is cited through a press report; FACTS.md names them.
- The Day of Resilience, 28 February, was named on 23 December 2026. The announcement does not speak of a day off, so
  there is no row; if one is declared, it is added like any other.
- Quotes are in English as published, one in Arabic where the agency carried the item in Arabic only.
- The calendar comparison uses one implementation of Umm al-Qura (ICU). Printed calendars can differ from it by a day
  in some months.
