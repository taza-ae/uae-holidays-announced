# Facts

Each line below is written by `tools/facts.py` from the tables in `data/`. Quote any of them with the credit line
"Source: Taza (https://taza.ae), uae-holidays-announced".

1. The table holds 137 announced holidays for 2017 to 2026 and the first of 2027, one row for each holiday, year and sector. 130 rest on an official page (the state news agency, the sites of the two bodies that issue the circulars, the legislation portal) and 7 on a press report of the announcement.
2. 130 of the 137 rows cite an official page. The other 7 cite a newspaper's report of the announcement and are marked `press`: Eid al-Fitr 2018 (private); Arafat Day and Eid al-Adha 2018 (private); Commemoration Day 2022 (federal); National Day (Eid Al Etihad) 2022 (federal); Islamic New Year 2026 (federal and private); Prophet's Birthday 2026 (private).
3. Of 21 one-day Hijri holidays in 2017 to 2026 (Islamic New Year, the Prophet's birthday, Isra and Mi'raj), 8 were given on the date the Umm al-Qura calendar shows in advance. 5 fell one day away and 8 two or three days away.
4. The day off was three days after the calendar date 4 times: Islamic New Year 2020 (calendar 20 Aug, day off Sunday 23 Aug); Islamic New Year 2021 (calendar 9 Aug, day off Thursday 12 Aug); Prophet's Birthday 2021 (calendar 18 Oct, day off Thursday 21 Oct); Prophet's Birthday 2026 (calendar 25 Aug, day off Friday 28 Aug).
5. Taking every Hijri holiday with the rule of its year, the announced days were exactly the days a calendar computed in advance gives in 28 of 41 cases for the private sector and 22 of 41 for the federal government.
6. A Hijri holiday was announced a median of 8 days before its first day off (private sector, 41 holidays); the shortest notice was 2 days and the longest 37.
7. 22 of 137 announcements left the start or the end of the holiday to the moon sighting: they named Hijri days, or added a day if Ramadan ran to 30.
8. The federal government and the private sector had different days in 11 of 68 holidays; the difference always went to the public sector, 13 working days in all. 5 of those cases came after the two sectors were given equal holidays in 2019: Eid al-Fitr 2019, Eid al-Fitr 2022, Eid al-Fitr 2024, Arafat Day and Eid al-Adha 2026, National Day (Eid Al Etihad) 2026.
9. Holidays took between 7 (2017) and 11 (2019) working days out of a private-sector year, and between 9 and 13 out of a federal one.
10. 41 of 136 private-sector holiday days in 2017 to 2026 fell on the weekend of the time (30%). Under the rule in force since 2025 such a day is not carried over.
11. The longest unbroken break was 9 days, 5 times for the federal government (2018, 2019, 2022, 2024, 2026) and 1 for the private sector (2024).
12. Commemoration Day was a day off for the last time in 2022. It is not on the Cabinet's list from 2023, and Isra and Mi'raj was a holiday for the last time in 2018.
13. Set against the Python `holidays` library, version 0.111, the announced days are the same for 7 of 10 private-sector years and 4 of 10 federal years; over the ten years 12 federal days off are not in it and 7 of its days were not days off.

"Calendar date" means the Umm al-Qura calendar as built into ICU, the calendar most software uses to place a Hijri day ahead of time.
The UAE fixes its own Hijri months by moon sighting, so a one-day gap can be the moon; a gap of two or three days is a decision to move the day off.
