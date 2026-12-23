"""The hand-kept tables are complete and sourced, and the derived tables are exactly what the build makes of them.

    python3 -m unittest discover -s tests
"""
import csv
import filecmp
import json
import os
import re
import sys
import tempfile
import unittest
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build  # noqa: E402

DERIVED = ["holidays.csv", "days_off.csv", "by_year.csv", "public_vs_private.csv", "long_weekends.csv", "holiday_names.csv"]
OFFICIAL_HOSTS = ("wam.ae", "mohre.gov.ae", "fahr.gov.ae", "uaelegislation.gov.ae", "u.ae")


def table(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def host(url):
    return re.sub(r"^https://(www\.)?", "", url).split("/")[0]


class Announcements(unittest.TestCase):
    rows = table("announcements.csv")

    def test_every_row_has_a_source_and_a_quote(self):
        for r in self.rows:
            where = (r["year"], r["holiday"], r["sector"])
            self.assertTrue(r["source_url"].startswith("https://"), where)
            self.assertGreater(len(r["quote"]), 15, where)
            self.assertTrue(r["source_title"], where)
            self.assertTrue(r["issuer"], where)
            self.assertRegex(r["announced_on"], r"^\d{4}-\d{2}-\d{2}$", where)

    def test_official_rows_point_to_official_sites(self):
        for r in self.rows:
            if r["source_type"] == "official":
                self.assertIn(host(r["source_url"]), OFFICIAL_HOSTS, r["source_url"])
            else:
                self.assertNotIn(host(r["source_url"]), OFFICIAL_HOSTS, r["source_url"])

    def test_most_rows_rest_on_official_pages(self):
        official = sum(r["source_type"] == "official" for r in self.rows)
        self.assertGreater(official / len(self.rows), 0.9)

    def test_one_row_for_each_holiday_year_and_sector(self):
        keys = [(r["year"], r["holiday"], r["sector"]) for r in self.rows]
        self.assertEqual(len(keys), len(set(keys)))

    def test_both_sectors_have_every_holiday(self):
        public = {(r["year"], r["holiday"]) for r in self.rows if r["sector"] == "public" and r["applies_to"] == "all"}
        private = {(r["year"], r["holiday"]) for r in self.rows if r["sector"] == "private" and r["applies_to"] == "all"}
        self.assertEqual(public, private)

    def test_every_complete_year_has_the_standing_holidays(self):
        years = {int(r["year"]) for r in self.rows if r["holiday"] == "national_day"}
        self.assertEqual(years, set(range(2017, max(years) + 1)))
        for y in years:
            have = {r["holiday"] for r in self.rows if int(r["year"]) == y and r["sector"] == "private"}
            need = {"new_year", "eid_al_fitr", "eid_al_adha", "islamic_new_year", "national_day"}
            self.assertFalse(need - have, (y, need - have))

    def test_dates_are_in_order_and_announced_before_they_begin(self):
        for r in self.rows:
            start, end, told = (date.fromisoformat(r[k]) for k in ("start", "end", "announced_on"))
            self.assertLessEqual(start, end)
            self.assertLessEqual(told, start)
            if r["work_resumes"]:
                self.assertGreater(date.fromisoformat(r["work_resumes"]), end)

    def test_holidays_of_one_sector_do_not_overlap(self):
        for sector in build.SECTORS:
            seen = {}
            for r in self.rows:
                if r["sector"] != sector or r["applies_to"] != "all":
                    continue
                for day in build.span(date.fromisoformat(r["start"]), date.fromisoformat(r["end"])):
                    self.assertNotIn(day, seen, (sector, day, r["holiday"], seen.get(day)))
                    seen[day] = r["holiday"]

    def test_weekdays_named_in_a_quote_match_the_dates(self):
        """A quote that says 'Thursday, 19 March 2026' must fall on a Thursday."""
        months = "January February March April May June July August September October November December".split()
        pattern = re.compile(r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),? (?:the )?(\d{1,2})(?:st|nd|rd|th)? (?:of )?("
                             + "|".join(months) + r"),? (\d{4})")
        checked = 0
        for r in self.rows:
            for weekday, day, month, year in pattern.findall(r["quote"]):
                checked += 1
                self.assertEqual(build.WEEKDAYS[date(int(year), months.index(month) + 1, int(day)).weekday()], weekday, r["quote"])
        self.assertGreater(checked, 10)


class Rules(unittest.TestCase):
    rows = table("rules.csv")

    def test_every_rule_has_a_source_and_a_quote(self):
        for r in self.rows:
            self.assertTrue(r["source_url"].startswith("https://"), r["title"])
            self.assertGreater(len(r["quote"]), 15, r["title"])
            self.assertIn(r["kind"], ("rule", "advance_list", "weekend", "one_off"))

    def test_the_weekend_change_used_by_the_code_is_in_the_rules(self):
        self.assertTrue(any(r["kind"] == "weekend" and r["effective_from"] == build.WEEKEND_CHANGE.isoformat() for r in self.rows))


class Calendar(unittest.TestCase):
    rows = table("hijri_calendar.csv")

    def test_known_dates(self):
        got = {r["hijri_date"]: r["umm_al_qura"] for r in self.rows}
        self.assertEqual(got["1 Shawwal 1445"], "2024-04-10")
        self.assertEqual(got["1 Muharram 1446"], "2024-07-07")
        self.assertEqual(got["10 Dhu al-Hijjah 1446"], "2025-06-06")
        self.assertEqual(got["12 Rabi' al-Awwal 1445"], "2023-09-27")

    def test_the_two_calendars_never_drift_apart(self):
        for r in self.rows:
            if r["umm_al_qura"] and r["tabular"]:
                gap = abs((date.fromisoformat(r["umm_al_qura"]) - date.fromisoformat(r["tabular"])).days)
                self.assertLessEqual(gap, 2, r["hijri_date"])

    def test_a_hijri_year_is_354_or_355_days(self):
        new_years = sorted(date.fromisoformat(r["umm_al_qura"]) for r in self.rows if r["key"] == "islamic_new_year")
        for a, b in zip(new_years, new_years[1:]):
            self.assertIn((b - a).days, (354, 355))


class Derived(unittest.TestCase):
    def test_the_published_tables_are_what_the_build_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            build.build(out_dir=tmp, verbose=False)
            for name in DERIVED:
                self.assertTrue(filecmp.cmp(os.path.join(tmp, name), os.path.join(ROOT, "data", name), shallow=False), name)
            with open(os.path.join(tmp, "data.json"), encoding="utf-8") as f:
                fresh = json.load(f)
            with open(os.path.join(ROOT, "python", "uae_holidays_announced", "data.json"), encoding="utf-8") as f:
                self.assertEqual(fresh, json.load(f))
            with open(os.path.join(ROOT, "js", "data.js"), encoding="utf-8") as f:
                text = f.read()
            self.assertEqual(fresh, json.loads(text[text.index("{"):text.rindex("}") + 1]))

    def test_days_off_add_up_to_the_announcements(self):
        days = table("days_off.csv")
        for h in table("holidays.csv"):
            if h["applies_to"] != "all":
                continue
            mine = [d for d in days if d["sector"] == h["sector"] and h["start"] <= d["date"] <= h["end"]]
            self.assertEqual(len(mine), int(h["days"]), (h["year"], h["holiday"], h["sector"]))
            self.assertEqual(sum(d["weekend"] == "no" for d in mine), int(h["working_days"]))

    def test_weekdays(self):
        for d in table("days_off.csv"):
            self.assertEqual(build.WEEKDAYS[date.fromisoformat(d["date"]).weekday()], d["weekday"])

    def test_the_weekend_moved_in_2022(self):
        self.assertTrue(build.is_weekend(date(2021, 12, 31), "public"))    # a Friday
        self.assertFalse(build.is_weekend(date(2022, 1, 7), "public"))     # a Friday
        self.assertTrue(build.is_weekend(date(2022, 1, 9), "public"))      # a Sunday
        self.assertFalse(build.is_weekend(date(2021, 12, 26), "public"))   # a Sunday
        self.assertEqual(build.weekend_days(date(2023, 5, 5), "public", "Sharjah"), (4, 5, 6))

    def test_long_weekends_are_unbroken_and_hold_a_holiday(self):
        off = {s: {d["date"] for d in table("days_off.csv") if d["sector"] == s} for s in build.SECTORS}
        for r in table("long_weekends.csv"):
            start, end = date.fromisoformat(r["start"]), date.fromisoformat(r["end"])
            run = build.span(start, end)
            self.assertEqual(len(run), int(r["days"]))
            self.assertGreaterEqual(len(run), 3)
            for day in run:
                self.assertTrue(day.isoformat() in off[r["sector"]] or build.is_weekend(day, r["sector"]))
            for edge in (start - timedelta(1), end + timedelta(1)):
                self.assertFalse(edge.isoformat() in off[r["sector"]] or build.is_weekend(edge, r["sector"]))
            self.assertGreaterEqual(int(r["holiday_days"]), 1)

    def test_calendar_comparison_on_cases_read_by_hand(self):
        rows = {(r["year"], r["holiday"], r["sector"]): r for r in table("holidays.csv")}
        self.assertEqual(rows[("2023", "mawlid", "private")]["shift_days"], "2")        # Wednesday 27 to Friday 29 September
        self.assertEqual(rows[("2026", "islamic_new_year", "public")]["shift_days"], "-1")
        self.assertEqual(rows[("2024", "mawlid", "public")]["as_calendar"], "yes")
        self.assertEqual(rows[("2025", "national_day", "private")]["calendar_days_off"], "1")   # 1 and 2 December
        self.assertEqual(rows[("2026", "eid_al_fitr", "private")]["as_calendar"], "yes")   # 30 Ramadan added
        self.assertEqual(rows[("2024", "eid_al_fitr", "public")]["extra_days"], "2")       # the fixed week

    def test_sector_differences_read_by_hand(self):
        rows = {(r["year"], r["holiday"]): r for r in table("public_vs_private.csv")}
        self.assertEqual(rows[("2026", "national_day")]["public_only_dates"], "2026-12-04")
        self.assertEqual(rows[("2022", "eid_al_fitr")]["public_only_dates"], "2022-05-05;2022-05-06")
        self.assertEqual(rows[("2025", "eid_al_fitr")]["same"], "yes")

    def test_library_check_adds_up_and_matches_the_days_off(self):
        days = table("days_off.csv")
        for r in table("library_check.csv"):
            mine = [d for d in days if d["sector"] == r["sector"] and d["date"][:4] == r["year"]]
            self.assertEqual(len(mine), int(r["announced_days"]), (r["year"], r["sector"]))
            self.assertEqual(int(r["same_days"]) + int(r["only_announced"]), int(r["announced_days"]))
            self.assertEqual(int(r["same_days"]) + int(r["only_in_library"]), int(r["library_days"]))
            self.assertEqual(r["exact"] == "yes", r["only_announced"] == "0" and r["only_in_library"] == "0")

    def test_text_columns_hold_only_known_words(self):
        for r in table("holidays.csv"):
            self.assertIn(r["holiday"], build.NAMES)
            self.assertIn(r["sector"], build.SECTORS)
            self.assertIn(r["as_calendar"], ("yes", "no", ""))


if __name__ == "__main__":
    unittest.main()
