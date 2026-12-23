# %% [markdown]
# # UAE public holidays as announced: starter notebook
#
# Public holidays of the United Arab Emirates on the days that were officially declared, for the federal government
# ("public") and the private sector, each with its source. Made by [Taza](https://taza.ae/).
#
# GitHub: [taza-ae/uae-holidays-announced](https://github.com/taza-ae/uae-holidays-announced)
#
# *A record of announcements, not a forecast: the table ends with the last announcement.*

# %%
import glob

import matplotlib.pyplot as plt
import pandas as pd

RAW = "https://raw.githubusercontent.com/taza-ae/uae-holidays-announced/v1.0.0/data/"


def find(name):
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    return hits[0] if hits else RAW + name


days = pd.read_csv(find("days_off.csv"), parse_dates=["date"])
days[(days.sector == "private") & (days.date.dt.year == days.date.dt.year.max())][["date", "weekday", "name", "weekend"]]

# %% [markdown]
# ## Working days off by year

# %%
by_year = pd.read_csv(find("by_year.csv"))
full = by_year[by_year.complete == "yes"]
wide = full.pivot(index="year", columns="sector", values="working_days_off")
ax = wide.plot.bar(figsize=(8, 4), color=["#f07a2a", "#1757ac"], width=0.75)
ax.set_ylabel("Holiday days that are not on a weekend")
ax.set_title("Source: Taza (https://taza.ae), uae-holidays-announced")
plt.tight_layout()
plt.show()
wide

# %% [markdown]
# ## The calendar date and the day off
#
# For a one-day Hijri holiday, `shift_days` is the day off minus the date on the Umm al-Qura calendar.

# %%
hol = pd.read_csv(find("holidays.csv"))
one = hol[(hol.sector == "private") & hol.shift_days.notna() & hol.holiday.isin(["islamic_new_year", "prophets_birthday"])]
one.pivot(index="year", columns="name", values="shift_days")

# %% [markdown]
# ## How much notice

# %%
lunar = hol[(hol.sector == "private") & hol.hijri_date.notna()]
ax = lunar.boxplot(column="notice_days", by="name", vert=False, figsize=(8, 4))
ax.set_xlabel("Days from the announcement to the first day off")
ax.set_title("")
plt.suptitle("")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## Where the two sectors differed

# %%
pair = pd.read_csv(find("public_vs_private.csv"))
pair[pair.same == "no"][["year", "name", "public_start", "public_end", "private_start", "private_end", "public_only_working_days"]]

# %% [markdown]
# Credit: Source: Taza (https://taza.ae), uae-holidays-announced. Each row of `announcements.csv` links to the
# official announcement it comes from.
