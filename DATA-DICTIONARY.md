# Data dictionary

Dates are `YYYY-MM-DD`. `sector` is `public` (federal government) or `private`. `holiday` is a key from
`holiday_names.csv`.

## announcements.csv (kept by hand)

| Column | Meaning |
|---|---|
| `year` | Year of the occasion |
| `holiday` | Holiday key |
| `sector` | `public` or `private` |
| `start`, `end` | First and last day of the holiday as announced |
| `work_resumes` | The day work resumes, where the announcement states it |
| `hijri_basis` | The Hijri days the holiday marks, for Hijri holidays |
| `left_to_moon` | `yes` when the announcement left the start or the end to the moon sighting |
| `applies_to` | `all`, or the group the leave was for |
| `announced_on` | Date of the announcement, or of the cited page where the circular's own date is not given |
| `issuer` | Body that announced it: FAHR, MoHRE, UAE Cabinet and others |
| `source_type` | `official`: a page of the state news agency or of a government body. `press`: a newspaper's report of the announcement |
| `source_url`, `source_title` | The page the row rests on |
| `quote` | One sentence from that page that states the dates |
| `confidence` | `high`: the page states the dates of the row. `medium`: part of the row is worked out |
| `note` | What else the announcement says, and how a worked-out date was reached |

## rules.csv (kept by hand)

| Column | Meaning |
|---|---|
| `announced_on` | Date of the decision or of the page |
| `effective_from` | Date from which it applies |
| `kind` | `rule`, `advance_list`, `weekend` or `one_off` |
| `title` | What changed, in one line |
| `issuer`, `source_type`, `source_url`, `source_title`, `quote`, `note` | As in `announcements.csv` |

## holidays.csv

| Column | Meaning |
|---|---|
| `year`, `holiday`, `name`, `sector`, `start`, `end` | From the announcement |
| `days` | Days from `start` to `end` |
| `working_days` | Of them, days not on the weekend of that sector and date |
| `first_weekday`, `last_weekday` | Weekdays of `start` and `end` |
| `announced_on`, `notice_days` | Date of the announcement and days from it to `start` |
| `left_to_moon`, `applies_to` | From the announcement |
| `hijri_date` | First Hijri day of the rule for that holiday and year |
| `calendar_start`, `calendar_end` | The days the rule names, placed with the Umm al-Qura calendar, or the fixed dates |
| `tabular_start` | The same first day on the tabular Islamic calendar |
| `calendar_days` | Number of calendar days |
| `calendar_days_off` | How many of them were in the announced holiday |
| `as_calendar` | `yes` when the announced days are exactly the calendar days |
| `shift_days` | For a one-day holiday: day off minus calendar date, in days |
| `extra_days` | Announced days that are not calendar days |
| `issuer`, `source_type`, `source_url` | From the announcement |

## days_off.csv

| Column | Meaning |
|---|---|
| `date`, `weekday` | The day off |
| `sector` | `public` or `private` |
| `year`, `holiday`, `name` | The holiday it belongs to |
| `weekend` | `yes` when the day was a weekend day for that sector anyway |
| `source_url` | The announcement |

## by_year.csv

| Column | Meaning |
|---|---|
| `year`, `sector` | Calendar year and sector |
| `complete` | `no` for a year whose holidays are not all announced yet |
| `holidays` | Holidays of that year |
| `days_off` | Holiday days that fall in the year |
| `on_weekend`, `working_days_off` | Of them, on the weekend and not |
| `long_weekends`, `longest_break_days` | Runs of three or more days off that start in the year, and the longest |
| `lunar_holidays`, `lunar_as_calendar` | Hijri holidays, and how many were exactly on the calendar days |
| `median_notice_days` | Median days of notice for the Hijri holidays |

## public_vs_private.csv

| Column | Meaning |
|---|---|
| `year`, `holiday`, `name` | The holiday |
| `public_start`, `public_end`, `public_days` | Federal government |
| `private_start`, `private_end`, `private_days` | Private sector |
| `same` | `yes` when the days are the same |
| `public_only_days`, `public_only_working_days`, `private_only_days` | Days only one sector had |
| `public_only_dates`, `private_only_dates` | Those dates, separated by `;` |

## long_weekends.csv

| Column | Meaning |
|---|---|
| `year`, `sector` | Year of the first holiday in the run, and sector |
| `start`, `end`, `days` | The run of days off |
| `holiday_days`, `weekend_days`, `working_days_off` | Holiday days in it, weekend days in it, holiday days not on a weekend |
| `first_weekday`, `last_weekday` | Weekdays of `start` and `end` |
| `holidays` | Holiday keys in the run, separated by `;` |

## hijri_calendar.csv

| Column | Meaning |
|---|---|
| `hijri_year`, `hijri_month`, `hijri_day`, `hijri_date` | The Hijri day |
| `key` | What it is for: `eid_al_fitr` is 1 Shawwal, `arafat_day` 9 Dhu al-Hijjah, `eid_al_adha` 10 Dhu al-Hijjah, and so on |
| `umm_al_qura` | Its Gregorian date on the Umm al-Qura calendar |
| `tabular` | Its Gregorian date on the tabular Islamic calendar |

## holiday_names.csv

| Column | Meaning |
|---|---|
| `holiday` | Key |
| `name`, `name_ar` | English and Arabic names |
| `kind` | `fixed`, `lunar` or `one_off` |
| `calendar_days` | The days by rule, in words |

## software.csv (kept by hand)

| Column | Meaning |
|---|---|
| `project`, `language` | The open-source library |
| `what_went_wrong` | What its UAE calendar had |
| `what_the_announcements_say` | What the official record says |
| `fix_sent` | The change proposed to the project |

## library_check.csv

Written by `tools/check_library.py`. The library's `public` category is compared with the private sector, and
`public` plus `government` with the federal government.

| Column | Meaning |
|---|---|
| `library`, `version` | The library compared and its version |
| `year`, `sector` | Calendar year and sector |
| `announced_days`, `library_days` | Days off in this table and in the library |
| `same_days` | Days in both |
| `only_announced`, `only_in_library` | Days in one and not the other |
| `exact` | `yes` when the two sets are the same |
| `only_announced_dates`, `only_in_library_dates` | Those dates, separated by `;` |
