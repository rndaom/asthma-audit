"""Count unique roster members by disclosure field from the page-coded forms."""
import csv
from pathlib import Path
import sys

with Path(__file__).with_name("forms.csv").open(encoding="utf-8") as f:
  rows = list(csv.DictReader(f))
if len({(r["year"], r["member"]) for r in rows}) != len(rows):
  raise ValueError("Duplicate member-year")

out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["year", "body", "unique_members", "forms", "unlocated", "blank", "no_mark", "marked_without_institution_note", "marked_institution", "fees_text", "role", "marked_total", "marked_chairs"])
for year in sorted({r["year"] for r in rows}):
  for group in ("union", "B", "S", "off"):
    records = [r for r in rows if r["year"] == year and
               (r["body"] != "off" if group == "union" else group in r["body"])]
    if not records:
      continue
    marks = [r for r in records if r["az_fee_field"] in ("marked", "marked_institution")]
    categories = ["unlocated", "blank", "no_mark", "marked", "marked_institution", "fees_text", "role"]
    counts = [sum(r["az_fee_field"] == key for r in records) for key in categories]
    located = sum(bool(r["pages"]) for r in records)
    if sum(counts) != len(records) or located + counts[0] != len(records):
      raise ValueError("Check categories and page references")
    out.writerow([year, group, len(records), located, *counts, len(marks),
                  sum(bool(r["chair"]) and group in ("union", r["chair"]) for r in marks)])
