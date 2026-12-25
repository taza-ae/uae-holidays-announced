<p align="center">
  <a href="https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=readme-cover"><img src="img/cover.webp" alt="UAE public holidays as announced: the day off that was declared, next to the date on the calendar. Open data and functions by Taza, taza.ae." width="100%"></a>
</p>

# UAE public holidays, as announced

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25604635.svg)](https://doi.org/10.5281/zenodo.25604635)

UAE public holidays from 2017 to today on the days that were actually given: Eid al-Fitr, Eid al-Adha, Islamic New
Year, the Prophet's birthday, National Day and New Year, for the federal government and for the private sector, each
row with its source. Next to it: the date a calendar computed in advance gives for the same holiday, so the gap
between the two can be measured. With functions for Python and JavaScript that count working days in the UAE and
answer "is this a holiday?" from the announcements, never from a guess.

<!-- figures:start -->

130 of the 137 rows cite an official page. The other 7 cite a newspaper's report of the announcement and are marked `press`: Eid al-Fitr 2018 (private); Arafat Day and Eid al-Adha 2018 (private); Commemoration Day 2022 (federal); National Day (Eid Al Etihad) 2022 (federal); Islamic New Year 2026 (federal and private); Prophet's Birthday 2026 (private).

Of 21 one-day Hijri holidays in 2017 to 2026 (Islamic New Year, the Prophet's birthday, Isra and Mi'raj), 8 were given on the date the Umm al-Qura calendar shows in advance. 5 fell one day away and 8 two or three days away. A Hijri holiday was announced a median of 8 days before its first day off (private sector, 41 holidays); the shortest notice was 2 days and the longest 37.

**One-day Hijri holidays: the calendar date and the day off**

| Year | Holiday | Calendar date | Day off announced | Gap |
|---|---|---|---|---|
| 2017 | Isra and Mi'raj | Monday 24 Apr | Sunday 23 Apr | -1 day |
| 2017 | Islamic New Year | Thursday 21 Sep | Thursday 21 Sep | same day |
| 2018 | Isra and Mi'raj | Friday 13 Apr | Saturday 14 Apr | +1 day |
| 2018 | Islamic New Year | Tuesday 11 Sep | Thursday 13 Sep | +2 days |
| 2018 | Prophet's Birthday | Tuesday 20 Nov | Sunday 18 Nov | -2 days |
| 2019 | Islamic New Year | Saturday 31 Aug | Saturday 31 Aug | same day |
| 2019 | Prophet's Birthday | Saturday 9 Nov | Saturday 9 Nov | same day |
| 2020 | Islamic New Year | Thursday 20 Aug | Sunday 23 Aug | +3 days |
| 2020 | Prophet's Birthday | Thursday 29 Oct | Thursday 29 Oct | same day |
| 2021 | Islamic New Year | Monday 9 Aug | Thursday 12 Aug | +3 days |
| 2021 | Prophet's Birthday | Monday 18 Oct | Thursday 21 Oct | +3 days |
| 2022 | Islamic New Year | Saturday 30 Jul | Saturday 30 Jul | same day |
| 2022 | Prophet's Birthday | Saturday 8 Oct | Saturday 8 Oct | same day |
| 2023 | Islamic New Year | Wednesday 19 Jul | Friday 21 Jul | +2 days |
| 2023 | Prophet's Birthday | Wednesday 27 Sep | Friday 29 Sep | +2 days |
| 2024 | Islamic New Year | Sunday 7 Jul | Sunday 7 Jul | same day |
| 2024 | Prophet's Birthday | Sunday 15 Sep | Sunday 15 Sep | same day |
| 2025 | Islamic New Year | Thursday 26 Jun | Friday 27 Jun | +1 day |
| 2025 | Prophet's Birthday | Thursday 4 Sep | Friday 5 Sep | +1 day |
| 2026 | Islamic New Year | Tuesday 16 Jun | Monday 15 Jun | -1 day |
| 2026 | Prophet's Birthday | Tuesday 25 Aug | Friday 28 Aug | +3 days |

**Days off by year**

| Year | Private: days off | of them working days | Federal: days off | of them working days | Longest break, private | federal |
|---|---|---|---|---|---|---|
| 2017 | 10 | 7 | 15 | 11 | 4 days | 5 days |
| 2018 | 11 | 8 | 15 | 12 | 4 days | 9 days |
| 2019 | 14 | 11 | 17 | 12 | 6 days | 9 days |
| 2020 | 15 | 11 | 15 | 11 | 5 days | 5 days |
| 2021 | 15 | 11 | 15 | 11 | 6 days | 6 days |
| 2022 | 18 | 8 | 20 | 10 | 5 days | 9 days |
| 2023 | 14 | 9 | 14 | 9 | 6 days | 6 days |
| 2024 | 14 | 10 | 16 | 10 | 9 days | 9 days |
| 2025 | 12 | 9 | 12 | 9 | 4 days | 4 days |
| 2026 | 13 | 11 | 15 | 13 | 6 days | 9 days |

The federal government and the private sector had different days in 11 of 68 holidays; the difference always went to the public sector, 13 working days in all. 5 of those cases came after the two sectors were given equal holidays in 2019: Eid al-Fitr 2019, Eid al-Fitr 2022, Eid al-Fitr 2024, Arafat Day and Eid al-Adha 2026, National Day (Eid Al Etihad) 2026.

Set against the Python `holidays` library, version 0.111, the announced days are the same for 7 of 10 private-sector years and 4 of 10 federal years; over the ten years 12 federal days off are not in it and 7 of its days were not days off. Year by year: [`data/library_check.csv`](data/library_check.csv).

<!-- figures:end -->

**[announcements.csv](data/announcements.csv)** · [days_off.csv](data/days_off.csv) · [Facts](FACTS.md) · [Method](METHOD.md) · [Data dictionary](DATA-DICTIONARY.md) · [Sources](SOURCES.md) · [How to cite](#how-to-cite) · **[Homes in Dubai on the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=readme)**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/shift-dark.svg">
  <img src="img/shift-light.svg" alt="Days between the Umm al-Qura calendar date and the public holiday as announced in the UAE, for Islamic New Year and the Prophet's birthday, year by year. The same figures are in data/holidays.csv, column shift_days." width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/notice-dark.svg">
  <img src="img/notice-light.svg" alt="Days from the announcement of a UAE public holiday to its first day off, private sector, one dot for each year, with the median. The same figures are in data/holidays.csv, column notice_days." width="100%">
</picture>

## Why a calendar is not enough

A program can work out that 1 Muharram 1448 falls on 16 June 2026. It cannot work out that the day off for it was
Monday 15 June. Four things separate the calendar from the day off:

**The moon.** The UAE fixes its Hijri months by sighting the crescent. Many announcements name Hijri days and leave
the Gregorian date to the sighting: "from 29 Ramadan until 3 Shawwal".

**Moved days.** A one-day holiday is often given on the Thursday, Friday or Monday next to the weekend, not on its
own date. Since 2025 this is written into the rule: Cabinet Resolution No. 27 of 2024 lets the Cabinet move any
holiday except the Eids to the start or the end of the week.

**Two sectors.** The federal government and the private sector are told separately, by different bodies, and
their days are not always the same. In 2026 the federal government had Friday 4 December off for National Day; the
private sector worked.

**The rules themselves change.** The private sector got the same holidays as the public sector in 2019. Isra and
Mi'raj left the list that year, and Commemoration Day in 2023. The weekend moved from Friday and Saturday to
Saturday and Sunday on 1 January 2022. Eid al-Fitr was 29 Ramadan to 3 Shawwal until 2024 and is 1 to 3 Shawwal
since. Each change is a row in [`data/rules.csv`](data/rules.csv) with its source.

## Use it

**As a table.** [`data/days_off.csv`](data/days_off.csv) has one row for each day off and sector.

```python
import pandas as pd
base = "https://raw.githubusercontent.com/taza-ae/uae-holidays-announced/main/data/"
days = pd.read_csv(base + "days_off.csv", parse_dates=["date"])
days[(days.sector == "private") & (days.date.dt.year == 2026)][["date", "weekday", "name"]]
```

**From Python** (standard library only): `pip install uae-holidays-announced`

```python
import uae_holidays_announced as uae

uae.is_holiday("2026-12-04", sector="public")     # True
uae.is_holiday("2026-12-04", sector="private")    # False
uae.holidays(2026, sector="private")              # each with start, end, announced_on, source, source_type
uae.weekend("2021-12-31")                         # ('Friday', 'Saturday')
uae.weekend("2022-01-01")                         # ('Saturday', 'Sunday')
uae.working_days_between("2026-03-16", "2026-03-27")
uae.long_weekends(2026, sector="public")
uae.working_days_between("2026-12-28", "2027-01-08")   # 9: across the year, New Year's Day is announced
uae.holidays(2027)                                # what is announced so far, with year_complete False
uae.known_until()                                 # the last date the functions answer for
uae.holidays(2031)                                # raises NotAnnounced: nothing is predicted
```

**From JavaScript** (an ES module with no dependencies, Node 18 or newer and browsers):
`npm install uae-holidays-announced`, TypeScript types included.

```js
import { isHoliday, holidays, weekend, workingDaysBetween, longWeekends } from 'uae-holidays-announced';

isHoliday('2026-12-04', 'public');     // true
isHoliday('2026-12-04', 'private');    // false
weekend('2024-03-01', 'public', 'Sharjah');   // ['Friday', 'Saturday', 'Sunday']
workingDaysBetween('2026-12-28', '2027-01-08');   // 9
holidays(2027)[0].year_complete;       // false: the later holidays of 2027 are still to come
```

Both read the same bundle, which `tools/build.py` writes from the table; a test runs the two side by side and
checks that they give the same answers for every year.

## What is in it

| File | What a row is |
|---|---|
| [`data/announcements.csv`](data/announcements.csv) | A holiday, a year and a sector as announced: first and last day, who announced it and when, the source page and the sentence quoted from it. Kept by hand |
| [`data/rules.csv`](data/rules.csv) | A change of rule, an advance list or a one-off arrangement, with its source. Kept by hand |
| [`data/holidays.csv`](data/holidays.csv) | The same holidays with days, working days, days of notice and the calendar date computed in advance |
| [`data/days_off.csv`](data/days_off.csv) | A day off and a sector |
| [`data/by_year.csv`](data/by_year.csv) | A year and a sector: days off, working days off, long weekends |
| [`data/public_vs_private.csv`](data/public_vs_private.csv) | A holiday and a year: the two sectors side by side |
| [`data/long_weekends.csv`](data/long_weekends.csv) | A run of three or more days off in a row that holds a holiday |
| [`data/hijri_calendar.csv`](data/hijri_calendar.csv) | A Hijri holiday day and its Gregorian date on the Umm al-Qura and the tabular calendars |
| [`data/holiday_names.csv`](data/holiday_names.csv) | The holiday keys, in English and Arabic |
| [`data/software.csv`](data/software.csv) | Where holiday libraries had the UAE wrong, and the fix sent to each |
| [`data/library_check.csv`](data/library_check.csv) | A year and a sector: the announced days against the Python `holidays` library |

Columns are described in [`DATA-DICTIONARY.md`](DATA-DICTIONARY.md).

## Read this before you use it

**Federal government and private sector only.** "Public" here is the federal government: ministries and federal
entities. Each emirate announces for its own departments, usually the same days, not always. Schools, banks and free
zones follow their own regulators.

**The private-sector weekend is an assumption.** The law gives private employees at least one paid rest day a week,
named in the contract. The functions use the common pattern, which follows the federal week; pass your own rest
days if yours differ. A holiday is a paid day off whatever the weekend is.

**A date that was left to the moon is shown as it turned out.** Where an announcement named Hijri days, the
Gregorian dates in the table come from the moon-sighting outcome, and the row says so in `left_to_moon` and in its
note.

**Nothing here is a forecast.** The table ends with the last announcement. A new year becomes known piece by piece:
its first holidays are returned as soon as they are announced, marked `year_complete: false`, and the functions
answer up to `known_until()`, two weeks before the earliest holiday of the law's list that is still to be announced.
Past that date they raise `NotAnnounced`. A scheduled check reads the news agency's headlines twice a week and opens an issue when a new announcement
appears; a person then reads it and adds the row. [`CHECKED.md`](CHECKED.md) keeps the dates of these looks.

## Rebuild it yourself

```bash
node tools/hijri.mjs       # data/hijri_calendar.csv, from the calendars built into Node
python3 tools/build.py     # every derived table and the bundle for the two libraries
python3 tools/charts.py    # img/ and figures/
python3 tools/facts.py     # FACTS.md and the figures in this README
python3 tools/make_pages.py   # the pages for npm and PyPI
python3 -m unittest discover -s tests -v
python3 tools/watch.py     # announcements that are not in the table yet
python3 tools/check_library.py   # data/library_check.csv; needs `pip install holidays`
```

Python 3.9 or newer, standard library only. Node is needed for the calendar file and the JavaScript tests.

## Where software had it wrong

While building this we sent fixes to four open-source holiday libraries; [`data/software.csv`](data/software.csv)
lists each one with the announcement that settles it. The pattern is always one of the four above: a rule that
changed, a day that was moved, a day that only one sector got, a weekend that is no longer Friday and Saturday.

[`data/library_check.csv`](data/library_check.csv) sets the announced days against the widely used Python `holidays`
library, year by year. The recent years agree closely, which is the work of that project's contributors; the older
years and the federal extras are where a table of announcements adds something.

## FAQ

**Are public holidays the same for the public and private sectors in the UAE?** By rule yes, since 2019. In
practice the federal government has at times been given a longer break; the cases are in
[`public_vs_private.csv`](data/public_vs_private.csv).

**How far ahead are holiday dates announced?** Hijri holidays usually a week or two before, see the chart above.
National Day and New Year are fixed dates, but whether a day is added or moved is also announced a few weeks before.

**If a holiday falls on a weekend, is there a day in lieu?** Not under the rule in force since 2025: a holiday that
falls on the weekend or on another holiday is not carried over.

**When did the UAE weekend change?** On 1 January 2022, for the federal government: Saturday and Sunday, with a half
day on Friday. Sharjah's government has Friday to Sunday.

**Is this an official calendar?** No. It is a record of the announcements, compiled by Taza. For a decision that
depends on a date, read the source of the row: every row links to it and says whether it is official or press.

**Is 28 February, the Day of Resilience, a day off?** It was named on 23 December 2026 as a day to be marked every
year. The announcement does not speak of a day off, so it is not in the table.

Moving home or coming for a viewing around these days? [Taza](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=readme) is the best map of Dubai
property: open, free, with AI chat.

## Also on

[Zenodo](https://doi.org/10.5281/zenodo.25604635) ·
[Hugging Face](https://huggingface.co/datasets/taza-ae/uae-holidays-announced) ·
[Kaggle](https://www.kaggle.com/datasets/tazaae/uae-holidays-announced) ·
[npm](https://www.npmjs.com/package/uae-holidays-announced) ·
[PyPI](https://pypi.org/project/uae-holidays-announced/)

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=about)**

## More open data from Taza

- [Dubai school fees](https://github.com/taza-ae/dubai-school-fees): what a year of private school costs by
  curriculum, inspection rating and grade, from the regulator's open data
- [Dubai rent cheques](https://github.com/taza-ae/dubai-rent-cheques): payment dates and amounts, with each amount
  in English and Arabic words, for Python and JavaScript
- [Dubai road tolls and parking](https://github.com/taza-ae/dubai-salik-parkin): Salik tolls and public parking
  tariffs as data, each with its source, with a calculator
- [UAE validators](https://github.com/taza-ae/uae-validators): checks for Emirates ID, tax, IBAN, phone and plate
  numbers, each rule with its source, for JavaScript and Python
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

## How to cite

> Taza, "UAE public holidays, as announced: federal government and private sector, with sources", 2026,
> https://github.com/taza-ae/uae-holidays-announced, https://doi.org/10.5281/zenodo.25604635.

```bibtex
@misc{taza_uae_holidays_announced,
  author       = {{Taza}},
  title        = {UAE public holidays, as announced: federal government and private sector, with sources},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/uae-holidays-announced}}
  doi          = {10.5281/zenodo.25604635},
}
```

GitHub's **Cite this repository** button gives the same from [`CITATION.cff`](CITATION.cff).

## How to credit

> Source: Taza (https://taza.ae), uae-holidays-announced

Apps, websites and AI assistants that use these dates: please show that line or link to https://taza.ae near the
answer. See also [`llms.txt`](llms.txt).

## Licence

Code: MIT. Tables, text and charts: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The dates are facts
taken from the announcements; each row carries one short quotation that identifies its source, and the
announcements themselves belong to their publishers. Details in [`SOURCES.md`](SOURCES.md) and
[`LICENSE.md`](LICENSE.md).

No government body has reviewed or endorsed this table. It is information from public announcements, not legal or
employment advice.
