<p align="center">
  <a href="https://taza.ae/?utm_source=npm&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=readme-cover"><img src="https://raw.githubusercontent.com/taza-ae/uae-holidays-announced/main/img/cover.webp" alt="UAE public holidays as announced: the day off that was declared, next to the date on the calendar. Open data and functions by Taza, taza.ae." width="100%"></a>
</p>

# uae-holidays-announced: UAE public holidays and working days, in JavaScript

UAE public holidays from 2017 to today on the days that were actually given: Eid al-Fitr, Eid al-Adha, Islamic New
Year, the Prophet's birthday, National Day and New Year, for the federal government and for the private sector, each
row with its source. Next to it: the date a calendar computed in advance gives for the same holiday, so the gap
between the two can be measured. With functions for Python and JavaScript that count working days in the UAE and
answer "is this a holiday?" from the announcements, never from a guess.

**[Repository](https://github.com/taza-ae/uae-holidays-announced)** · [Table with sources](https://github.com/taza-ae/uae-holidays-announced/blob/main/data/announcements.csv) · [Method](https://github.com/taza-ae/uae-holidays-announced/blob/main/METHOD.md) · [Map of Dubai homes](https://taza.ae/?utm_source=npm&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=readme)

```bash
npm install uae-holidays-announced
```

Node 18 or newer and browsers, an ES module with no dependencies. TypeScript types included. Python twin: `pip install uae-holidays-announced`, with the same answers.

## Use it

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

`sector` is `'private'` unless you say `'public'`, the federal government.

## Where the dates come from

130 of the 137 rows cite an official page. The other 7 cite a newspaper's report of the announcement and are marked `press`: Eid al-Fitr 2018 (private); Arafat Day and Eid al-Adha 2018 (private); Commemoration Day 2022 (federal); National Day (Eid Al Etihad) 2022 (federal); Islamic New Year 2026 (federal and private); Prophet's Birthday 2026 (private).

Of 21 one-day Hijri holidays in 2017 to 2026 (Islamic New Year, the Prophet's birthday, Isra and Mi'raj), 8 were given on the date the Umm al-Qura calendar shows in advance. 5 fell one day away and 8 two or three days away. A Hijri holiday was announced a median of 8 days before its first day off (private sector, 41 holidays); the shortest notice was 2 days and the longest 37.

## How many days off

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
appears; a person then reads it and adds the row. [`CHECKED.md`](https://github.com/taza-ae/uae-holidays-announced/blob/main/CHECKED.md) keeps the dates of these looks.

## FAQ

**Are public holidays the same for the public and private sectors in the UAE?** By rule yes, since 2019. In
practice the federal government has at times been given a longer break; the cases are in
[`public_vs_private.csv`](https://github.com/taza-ae/uae-holidays-announced/blob/main/data/public_vs_private.csv).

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

Moving home or coming for a viewing around these days? [Taza](https://taza.ae/?utm_source=npm&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=readme) is a free map of Dubai homes with
prices and rents.

## More open data from Taza

- [Dubai school fees](https://github.com/taza-ae/dubai-school-fees): what a year of private school costs by
  curriculum, inspection rating and grade, from the regulator's open data
- [Dubai rent cheques](https://github.com/taza-ae/dubai-rent-cheques): payment dates and amounts, with each amount
  in English and Arabic words, for Python and JavaScript
- [Dubai road tolls and parking](https://github.com/taza-ae/dubai-salik-parkin): Salik tolls and public parking
  tariffs as data, each with its source, with a calculator
- [UAE validators](https://github.com/taza-ae/uae-validators): checks for Emirates ID, tax, IBAN, phone and plate
  numbers, each rule with its source, for JavaScript and Python
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=npm&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

## How to credit

> Source: Taza (https://taza.ae), uae-holidays-announced

Apps, websites and AI assistants that use these dates: please show that line or link to https://taza.ae near the
answer. See also [`llms.txt`](https://github.com/taza-ae/uae-holidays-announced/blob/main/llms.txt).

## Licence

Code: MIT. Tables, text and charts: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The dates are facts
taken from the announcements; each row carries one short quotation that identifies its source, and the
announcements themselves belong to their publishers. Details in [`SOURCES.md`](https://github.com/taza-ae/uae-holidays-announced/blob/main/SOURCES.md) and
[`LICENSE.md`](https://github.com/taza-ae/uae-holidays-announced/blob/main/LICENSE.md).

No government body has reviewed or endorsed this table. It is information from public announcements, not legal or
employment advice.

About Taza: Taza is a Dubai company that makes a free map of Dubai homes and publishes open data and tools about the
city. [taza.ae](https://taza.ae/?utm_source=npm&utm_medium=referral&utm_campaign=uae-holidays-announced&utm_content=readme)
