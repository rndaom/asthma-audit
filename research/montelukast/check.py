"""Check aggregate ages in FDA's public appendix and the arithmetic in Tables 22–23."""
import hashlib
import re
import subprocess
import urllib.request

url = "https://www.fda.gov/media/131035/download"
with urllib.request.urlopen(url, timeout=45) as response:
  pdf = response.read()
if hashlib.sha256(pdf).hexdigest() != "4ce1a14ca7885c6609690abe54ddcb0ac8fb0e930e0164fd34fec224821e5ed5":
  raise ValueError("FDA source changed. Check page numbers and columns before reuse.")
pages = subprocess.run(["pdftotext", "-layout", "-f", "73", "-l", "76", "-", "-"],
                       input=pdf, stdout=subprocess.PIPE, check=True).stdout.decode()
listing = pages.split("4.5.4. FAERS Line Listing")[0]
rows = re.findall(r"^\s*(\d+) +\d+/[^\n]+", listing, re.M)
if list(map(int, rows)) != list(range(1, 83)):
  raise ValueError("Appendix row sequence changed")
counts = dict(under17=0, age17=0, over17=0, blank=0)
for line in listing.splitlines():
  if not re.match(r"^\s*\d+ +\d+/", line):
    continue
  fields = re.search(r"(?:Direct|Expedited|Non-)\s+(?:(\d+(?:\.\d+)?)\s+)?(?:MALE|FEMALE|NR)\s+USA", line)
  if not fields:
    raise ValueError("Unrecognized appendix format")
  if not fields[1]:
    counts["blank"] += 1
  else:
    age = float(fields[1])
    counts["under17" if age < 17 else "age17" if age == 17 else "over17"] += 1
print("Appendix 4.5.3", counts)
print("Table 22 gaps by row", [total - no - yes for total, no, yes in
      [(647, 58, 581), (37740, 2178, 35182), (219, 11, 205), (264, 19, 242)]])
print("Table 23 and p. 93, per 10,000 matched montelukast users", 2 * 10000 / 49800)
