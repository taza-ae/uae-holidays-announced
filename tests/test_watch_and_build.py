"""The scheduled check and the date up to which the functions answer."""
import os
import sys
import tempfile
import unittest
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build  # noqa: E402
import watch  # noqa: E402


class Watch(unittest.TestCase):
    def test_it_says_who_is_asking(self):
        self.assertTrue(watch.AGENT.startswith("uae-holidays-announced "))
        self.assertNotIn("Mozilla", watch.AGENT)

    def test_headlines_it_must_catch_and_must_leave(self):
        for title in ("Friday, 1 January 2027, announced as public holiday for federal government entities, private sector",
                      "2 & 3 December 2026 declared as official holiday for private sector to mark the 55th Eid Al Etihad",
                      "Eid al-Fitr holiday for Federal Government announced", "New Year holiday announced for federal government"):
            self.assertTrue(watch.relevant(title), title)
        for title in ("Prophet Muhammad's Birthday holiday for Dubai Government set for 28 August 2026",
                      "SEHA CLINICS continues services during Prophet's Birthday holiday"):
            self.assertFalse(watch.relevant(title), title)

    def test_one_line_a_month(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "log.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write("| Date | A | B |\n|---|---|---|\n")
            self.assertTrue(watch.record(date(2027, 1, 4), 900, 0, path))
            self.assertFalse(watch.record(date(2027, 1, 7), 950, 1, path))
            self.assertTrue(watch.record(date(2027, 2, 1), 800, 0, path))
            with open(path, encoding="utf-8") as f:
                text = f.read()
            self.assertEqual(text.count("| 2027-"), 2)
            self.assertEqual(watch.last_look(text), date(2027, 2, 1))


class KnownUntil(unittest.TestCase):
    rows, hijri = build.read("announcements.csv"), build.read("hijri_calendar.csv")

    def until(self, keep):
        return build.known_until([r for r in self.rows if keep(r)], self.hijri)

    def test_a_complete_year_ends_on_31_december(self):
        self.assertEqual(self.until(lambda r: int(r["year"]) <= 2025), date(2025, 12, 31))

    def test_two_weeks_before_the_next_holiday_of_the_list(self):
        self.assertEqual(self.until(lambda r: int(r["year"]) <= 2025 or (r["year"], r["holiday"]) == ("2026", "new_year")), date(2026, 3, 5))
        self.assertEqual(self.until(lambda r: int(r["year"]) <= 2025 or (r["year"] == "2026" and r["holiday"] != "national_day")), date(2026, 11, 18))

    def test_one_sector_is_not_enough(self):
        self.assertEqual(self.until(lambda r: int(r["year"]) <= 2025 or (r["year"], r["holiday"], r["sector"]) == ("2026", "new_year", "public")),
                         date(2025, 12, 31))

    def test_it_would_never_have_been_wrong(self):
        """Replays every year: on the day each holiday was announced, the date answered for lay before that holiday."""
        for y in range(2020, 2027):
            news = sorted((r for r in self.rows if int(r["year"]) == y and r["applies_to"] == "all" and r["holiday"] in build.LAW_LIST), key=lambda r: r["start"])
            for n, r in enumerate(news):
                before = {(x["holiday"], x["sector"]) for x in news[:n] if x["start"] < r["start"]}
                until = self.until(lambda x: int(x["year"]) < y or (int(x["year"]) == y and (x["holiday"], x["sector"]) in before))
                self.assertLess(until, date.fromisoformat(r["start"]), (y, r["holiday"]))


if __name__ == "__main__":
    unittest.main()
