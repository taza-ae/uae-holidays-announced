"""The Python functions, and the JavaScript ones through Node when it is installed: the same questions, the same answers."""
import csv
import json
import os
import shutil
import subprocess
import sys
import unittest
from datetime import date, datetime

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

    def test_across_the_turn_of_the_year(self):
        self.assertEqual(uae.working_days_between("2026-12-28", "2027-01-08"), 9)
        self.assertEqual(uae.working_days_between("2026-12-28", "2027-01-08", "public"), 9)
        self.assertFalse(uae.is_holiday("2027-01-04"))
        self.assertEqual(uae.next_holiday("2026-12-24")["start"], "2027-01-01")

    def test_a_year_that_is_not_complete_says_so(self):
        last = uae.years()[-1]
        until = uae.known_until()
        self.assertTrue(uae.year_complete(last))
        self.assertFalse(uae.year_complete(last + 1))
        self.assertTrue(all(h["year_complete"] for h in uae.holidays(last)))
        self.assertGreaterEqual(until, date(last, 12, 31))
        if until.year > last:
            self.assertTrue(uae.holidays(until.year))
            self.assertFalse(any(h["year_complete"] for h in uae.holidays(until.year)))
            self.assertEqual(uae.days_off(until.year)[0], date(until.year, 1, 1))
            self.assertEqual(uae.long_weekends(until.year)[0]["holidays"], ["new_year"])
            with self.assertRaises(uae.NotAnnounced):
                uae.working_days_between(until, date(until.year, 12, 31))

    def test_the_error_says_what_is_covered(self):
        for ask in (lambda: uae.holidays(2031), lambda: uae.is_holiday("2016-05-05")):
            with self.assertRaises(uae.NotAnnounced) as e:
                ask()
            self.assertIn("the record covers 2017 to", str(e.exception))

    def test_a_datetime_is_read_by_its_date(self):
        self.assertTrue(uae.is_holiday(datetime(2026, 12, 2, 9, 30)))
        self.assertEqual(uae.working_days_between(datetime(2026, 12, 1, 9), datetime(2026, 12, 4, 18)), 2)

    def test_press_rows_are_marked(self):
        kinds = {h["holiday"]: h["source_type"] for h in uae.holidays(2026, "public")}
        self.assertEqual((kinds["mawlid"], kinds["islamic_new_year"]), ("official", "press"))

    def test_eid_al_adha_2018_was_announced_on_the_14th(self):
        """The news page's markup says 18 August; the ministry's post and the text ("on Tuesday") say the 14th."""
        with open(os.path.join(ROOT, "data", "holidays.csv"), encoding="utf-8") as f:
            row = next(r for r in csv.DictReader(f)
                       if (r["year"], r["holiday"], r["sector"]) == ("2018", "eid_al_adha", "private"))
        self.assertEqual((row["announced_on"], row["notice_days"]), ("2018-08-14", "6"))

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
            "for (const s of u.SECTORS) for (const y of [...u.years(), Number(u.knownUntil().slice(0,4))]) {"
            " out[s+y]={days:u.daysOff(y,s),long:u.longWeekends(y,s),hol:u.holidays(y,s)};}"
            "out.work=u.workingDaysBetween('2017-01-01',u.knownUntil(),'public');"
            "out.until=u.knownUntil();out.next=u.nextHoliday('2026-12-24');"
            "try{u.holidays(2031)}catch(e){out.error=e.message};try{u.isHoliday('2016-05-05')}catch(e){out.early=e.message}"
            "console.log(JSON.stringify(out));"
        ) % json.dumps("file://" + os.path.join(ROOT, "js", "index.js"))
        done = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        got = json.loads(done.stdout)
        for s in uae.SECTORS:
            for y in uae.years() + [uae.known_until().year]:
                self.assertEqual(got[s + str(y)]["days"], [d.isoformat() for d in uae.days_off(y, s)])
                self.assertEqual(got[s + str(y)]["long"], uae.long_weekends(y, s))
                self.assertEqual(got[s + str(y)]["hol"], uae.holidays(y, s))
        self.assertEqual(got["work"], uae.working_days_between("2017-01-01", uae.known_until(), "public"))
        self.assertEqual(got["until"], uae.known_until().isoformat())
        self.assertEqual(got["next"], {"days": 1, **uae.next_holiday("2026-12-24")})
        for key, ask in (("error", lambda: uae.holidays(2031)), ("early", lambda: uae.is_holiday("2016-05-05"))):
            with self.assertRaises(uae.NotAnnounced) as e:
                ask()
            self.assertEqual(got[key], str(e.exception))


if __name__ == "__main__":
    unittest.main()
