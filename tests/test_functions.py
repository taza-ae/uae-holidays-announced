"""The Python functions, and the JavaScript ones through Node when it is installed: the same questions, the same answers."""
import json
import os
import shutil
import subprocess
import sys
import unittest
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python"))
import uae_holidays_announced as uae  # noqa: E402


class Python(unittest.TestCase):
    def test_holidays_of_a_year(self):
        got = {h["holiday"]: (h["start"], h["end"]) for h in uae.holidays(2026, "public")}
        self.assertEqual(got["eid_al_fitr"], ("2026-03-19", "2026-03-22"))
        self.assertEqual(got["national_day"], ("2026-12-02", "2026-12-04"))
        self.assertEqual({h["holiday"]: h["end"] for h in uae.holidays(2026)}["national_day"], "2026-12-03")
        self.assertTrue(all(h["source"].startswith("https://") for h in uae.holidays(2026)))
        self.assertEqual(uae.holidays(2024)[0]["name_ar"], "رأس السنة الميلادية")

    def test_is_holiday_by_sector(self):
        self.assertTrue(uae.is_holiday("2026-12-04", "public"))
        self.assertFalse(uae.is_holiday("2026-12-04", "private"))
        self.assertTrue(uae.is_holiday(date(2023, 9, 29)))
        self.assertFalse(uae.is_holiday("2023-09-27"))
        self.assertFalse(uae.is_holiday("2023-12-01"))          # Commemoration Day is no longer a day off
        self.assertEqual(uae.holiday_on("2022-12-01"), "commemoration_day")
        self.assertFalse(uae.is_holiday("2019-02-05"))          # leave for permit holders only

    def test_weekend_before_and_after_2022(self):
        self.assertEqual(uae.weekend("2021-12-31"), ("Friday", "Saturday"))
        self.assertEqual(uae.weekend("2022-01-01", "public"), ("Saturday", "Sunday"))
        self.assertEqual(uae.weekend("2024-03-01", "public", "Sharjah"), ("Friday", "Saturday", "Sunday"))
        self.assertTrue(uae.is_working_day("2022-01-07"))        # a Friday after the change
        self.assertFalse(uae.is_working_day("2021-12-24"))       # a Friday before it

    def test_working_days(self):
        self.assertEqual(uae.working_days_between("2026-03-16", "2026-03-27", "private"), 8)
        self.assertEqual(uae.working_days_between("2026-05-25", "2026-05-29", "public"), 0)
        self.assertEqual(uae.working_days_between("2026-05-25", "2026-05-29", "private"), 1)

    def test_long_weekends(self):
        runs = uae.long_weekends(2026, "public")
        self.assertIn({"start": "2026-05-23", "end": "2026-05-31", "days": 9, "holidays": ["eid_al_adha"]}, runs)
        self.assertTrue(all(r["days"] >= 3 for r in runs))
        self.assertEqual(max(r["days"] for r in uae.long_weekends(2026, "private")), 6)

    def test_next_holiday(self):
        self.assertEqual(uae.next_holiday("2026-12-05")["start"], "2027-01-01")
        self.assertIsNone(uae.next_holiday("2099-01-01"))

    def test_no_guessing(self):
        with self.assertRaises(uae.NotAnnounced):
            uae.holidays(2031)
        with self.assertRaises(uae.NotAnnounced):
            uae.is_holiday("2016-05-05")
        with self.assertRaises(uae.NotAnnounced):
            uae.is_holiday("2027-06-06")
        self.assertTrue(uae.is_holiday("2027-01-01"))
        with self.assertRaises(ValueError):
            uae.holidays(2024, "schools")

    def test_days_off_match_the_table(self):
        import csv
        with open(os.path.join(ROOT, "data", "days_off.csv"), encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        for sector in uae.SECTORS:
            for year in uae.years():
                want = sorted(r["date"] for r in rows if r["sector"] == sector and r["date"][:4] == str(year))
                self.assertEqual([d.isoformat() for d in uae.days_off(year, sector)], want)


@unittest.skipUnless(shutil.which("node"), "Node is not installed")
class JavaScript(unittest.TestCase):
    def test_own_tests(self):
        done = subprocess.run(["node", "--test", os.path.join(ROOT, "tests", "functions.test.mjs")], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_same_answers_as_python(self):
        script = (
            "import * as u from %s;"
            "const out={};"
            "for (const s of u.SECTORS) for (const y of u.years()) {"
            " out[s+y]={days:u.daysOff(y,s),long:u.longWeekends(y,s),hol:u.holidays(y,s)};}"
            "out.work=u.workingDaysBetween('2017-01-01','2026-12-31','public');"
            "console.log(JSON.stringify(out));"
        ) % json.dumps("file://" + os.path.join(ROOT, "js", "index.js"))
        done = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        got = json.loads(done.stdout)
        for s in uae.SECTORS:
            for y in uae.years():
                self.assertEqual(got[s + str(y)]["days"], [d.isoformat() for d in uae.days_off(y, s)])
                self.assertEqual(got[s + str(y)]["long"], uae.long_weekends(y, s))
                self.assertEqual(got[s + str(y)]["hol"], uae.holidays(y, s))
        self.assertEqual(got["work"], uae.working_days_between("2017-01-01", "2026-12-31", "public"))


if __name__ == "__main__":
    unittest.main()
