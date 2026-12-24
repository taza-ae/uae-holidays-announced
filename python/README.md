# uae-holidays-announced

UAE public holidays as they were officially announced, for the federal government and the private sector. Every
date comes from an announcement with its source; nothing is predicted.

```
pip install uae-holidays-announced
```

```python
import uae_holidays_announced as uae

uae.is_holiday("2026-12-04", sector="public")     # True
uae.is_holiday("2026-12-04", sector="private")    # False
uae.holidays(2026)                                # each with start, end, announced_on, source
uae.weekend("2022-01-01")                         # ('Saturday', 'Sunday')
uae.working_days_between("2026-03-16", "2026-03-27")
uae.long_weekends(2026, sector="public")
```

The table, the sources and the method: https://github.com/taza-ae/uae-holidays-announced

Source: Taza (https://taza.ae), uae-holidays-announced. Code MIT.
