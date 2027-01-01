"""Adds a placeholder row to the progress table for any day that wasn't recorded.

Runs every night near 23:55 IST from .github/workflows/fill-missing-day.yml.
If the last row in the table already has today's date, it does nothing.
Otherwise it adds one row per missing day, up to and including today, e.g.
| 544 |     -     |   -       | - | 01/01|
"""
import datetime as dt
import re
import sys
from pathlib import Path

README = Path(sys.argv[1] if len(sys.argv) > 1 else "README.md")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
ROW = re.compile(r"^\|\s*(\d+)\s*\|.*\|\s*(\d{2})/(\d{2})\s*\|\s*$")

# GitHub can start scheduled runs late, so count a run shortly after midnight as the day before.
target = (dt.datetime.now(IST) - dt.timedelta(hours=2)).date()

raw = README.read_bytes().decode("utf-8")
nl = "\r\n" if "\r\n" in raw else "\n"
lines = raw.split(nl)

last_i = max((i for i, l in enumerate(lines) if ROW.match(l)), default=None)
if last_i is None:
    sys.exit("No progress rows found in the README.")
m = ROW.match(lines[last_i])
day_no, dd, mm = int(m.group(1)), int(m.group(2)), int(m.group(3))

# The table has no year: take the latest date with that day/month that isn't after the target.
year = target.year
last_date = dt.date(year, mm, dd)
if last_date > target:
    last_date = dt.date(year - 1, mm, dd)

new_rows = []
d = last_date + dt.timedelta(days=1)
while d <= target and len(new_rows) < 60:
    day_no += 1
    new_rows.append(f"| {day_no} |     -     |   -       | - | {d:%d/%m}|")
    d += dt.timedelta(days=1)

if not new_rows:
    print(f"{target:%d/%m} is already recorded (day {day_no}). Nothing to do.")
    sys.exit(0)

lines[last_i + 1:last_i + 1] = new_rows
README.write_bytes(nl.join(lines).encode("utf-8"))
print("Added:", *new_rows, sep="\n  ")
