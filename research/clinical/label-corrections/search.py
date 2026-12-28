"""Europe PMC citation and phrase screen. Writes CSV to standard output."""
import csv
import json
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

def search(query):
  url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urlencode(
    {"query": query, "format": "json", "pageSize": 1000, "resultType": "idlist"})
  with urlopen(url, timeout=40) as response:
    data = json.load(response)
  records = data["resultList"]["result"]
  return data["hitCount"], " ".join(r["source"] + "/" + r["id"] for r in records)

out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["pmid", "query", "hits", "matching_ids_if_filtered"])
for pmid, terms in [
    ("28719697", ['"1 puff daily"', '"2 inhalations once daily"']),
    ("40691008", ['"leukotriene receptor agonist" OR "leucotriene receptor agonist"',
                  '"leukotriene receptor antagonist" OR "leucotriene receptor antagonist"'])]:
  for term in [""] + terms:
    query = f"CITES:{pmid}_MED" + (f" AND ({term})" if term else "")
    try:
      count, ids = search(query)
      out.writerow([pmid, query, count, ids if term else ""])
    except (OSError, ValueError, KeyError) as error:
      out.writerow([pmid, query, "failed", str(error)])
    sys.stdout.flush()
