<!--hf-->
<p align="center"><a href="https://taza.ae/"><img src="img/cover.png" alt="UAE public holidays as announced: the day off that was declared, next to the date on the calendar. Open data by Taza, taza.ae." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# UAE public holidays, as announced

Every public holiday in the United Arab Emirates since 2017 on the days that were officially declared, for the
federal government and for the private sector, each row with the announcement it comes from, next to the date a
calendar computed in advance gives for the same holiday. Made by [Taza](https://taza.ae/): the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.

**[Map of Dubai homes](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/uae-holidays-announced)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/uae-holidays-announced)<!--/kaggle-->

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}). Days off by year and sector; "public" is the federal
government:

{{TABLE:data/by_year.csv:year=Year,sector=Sector,complete=All announced,holidays=Holidays,days_off=Days off,working_days_off=Working days off,long_weekends=Long weekends,longest_break_days=Longest break}}

Hijri holidays depend on the moon sighting and one-day holidays are often moved next to the weekend, so the day off
cannot be worked out from a calendar. Nothing here is a forecast: the table ends with the last announcement.

## Files

| File | Rows | What a row is |
|---|---|---|
| `data/announcements.csv` | {{ROWS:data/announcements.csv}} | A holiday, a year and a sector as announced, with issuer, date, source and quote |
| `data/rules.csv` | {{ROWS:data/rules.csv}} | A change of rule or of weekend, with its source |
| `data/holidays.csv` | {{ROWS:data/holidays.csv}} | The same holidays with working days, notice and the calendar date |
| `data/days_off.csv` | {{ROWS:data/days_off.csv}} | A day off and a sector |
| `data/by_year.csv` | {{ROWS:data/by_year.csv}} | A year and a sector |
| `data/public_vs_private.csv` | {{ROWS:data/public_vs_private.csv}} | A holiday and a year: the two sectors side by side |
| `data/long_weekends.csv` | {{ROWS:data/long_weekends.csv}} | A run of three or more days off |
| `data/hijri_calendar.csv` | {{ROWS:data/hijri_calendar.csv}} | A Hijri holiday day on two computed calendars |
| `data/holiday_names.csv` | {{ROWS:data/holiday_names.csv}} | A holiday key, in English and Arabic |
| `data/software.csv` | {{ROWS:data/software.csv}} | A holiday library and the fix sent to it |
| `data/library_check.csv` | {{ROWS:data/library_check.csv}} | A year and a sector against the Python `holidays` library |

Columns: `DATA-DICTIONARY.md`. Method and limits: `METHOD.md`. Sources and terms: `SOURCES.md`. Quotable facts:
`FACTS.md`. Functions for Python and JavaScript are in the GitHub repository.

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

## Credit

Source: Taza (https://taza.ae), uae-holidays-announced. Tables CC BY 4.0. The dates are facts; each row links to its
source and says whether that page is official or a press report. Not an official calendar.

To cite: Taza, "UAE public holidays, as announced: federal government and private sector, with sources",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_uae_holidays_announced,
  author       = {{Taza}},
  title        = {UAE public holidays, as announced: federal government and private sector, with sources},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/uae-holidays-announced}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), uae-holidays-announced}
}
```
