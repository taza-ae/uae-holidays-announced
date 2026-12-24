# Changelog

## 1.1.1

No change to the data, the tables or the code: the release that is archived on Zenodo, so that this work can be cited
by DOI.

## 1.1.0

- The functions work across the turn of the year. New Year 2027 was announced and in the table, yet `holidays(2027)` and
  `working_days_between("2026-12-28", "2027-01-08")` raised `NotAnnounced`. A year whose first holidays are announced
  is now returned with `year_complete` false, and the functions answer up to `known_until()`.
- New: `year_complete()` and `known_until()` in Python, `yearComplete()` and `knownUntil()` in JavaScript.
- Every holiday returned says in `source_type` whether its source is `official` or `press`. The README names the seven
  rows that rest on a newspaper's report.
- The federal holiday for the Prophet's birthday in 2026 now cites the circular itself, FAHR No. 11 of 2026.
- Eid al-Adha 2018, private sector: announced on 14 August 2018, six days before the first day off. The table had
  18 August, the date in the news page's markup; the ministry's own post is of the 14th.
- Python: a `datetime` or a pandas `Timestamp` is read by its date. Before, `is_holiday` answered `False` for it on
  every holiday.
- TypeScript types in the npm package, whose files now sit in `js/`; full pages on npm and PyPI.
- The message of `NotAnnounced` says what the record covers.
- The scheduled check names itself, keeps the dates of its looks in `CHECKED.md`, and fails when the news agency could
  not be read for 45 days.

## 1.0.0

First release: announced holidays from 2017, rule changes, the calendar comparison, days off, long weekends, the two
sectors side by side, functions for Python and JavaScript, and a scheduled check for new announcements.
