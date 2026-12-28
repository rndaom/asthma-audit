"""Fetch PMC OA S3 XML captions/abstracts sequentially (<= 1 req/sec)."""
import csv
import json
import re
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / "scratch"
META_DIR = SCRATCH / "xml_meta"
BASE = "https://pmc-oa-opendata.s3.amazonaws.com/"
MAX_XML_BYTES = 4_000_000
SLEEP_SEC = 1.15
XLINK = "{http://www.w3.org/1999/xlink}href"


def clean_text(el):
  if el is None:
    return ""
  return " ".join("".join(el.itertext()).split())


def parse_xml(blob):
  if b"<!ENTITY" in blob:
    raise ValueError("unsupported_entity")
  if b"\x00" in blob:
    raise ValueError("nul_byte")
  root = ET.fromstring(blob)
  title = clean_text(root.find(".//article-meta/title-group/article-title"))
  journal = clean_text(root.find(".//journal-meta/journal-title-group/journal-title"))
  pub_year = ""
  for pd in root.findall(".//article-meta/pub-date"):
    y = pd.findtext("year", "").strip()
    if y.isdigit():
      pub_year = y
      break
  abstract = " ".join(clean_text(a) for a in root.findall(".//article-meta/abstract"))[:1800]
  supps = []
  for tag in list(root.findall(".//supplementary-material")) + list(root.findall(".//media")):
    hrefs = []
    if tag.get(XLINK):
      hrefs.append(tag.get(XLINK))
    for e in tag.iter():
      h = e.get(XLINK, "")
      if h and h not in hrefs:
        hrefs.append(h)
    lbl = clean_text(tag.find("label"))
    cap = clean_text(tag.find("caption"))
    full = clean_text(tag)[:500]
    if hrefs or cap or lbl:
      supps.append({"tag": tag.tag, "hrefs": hrefs, "label": lbl[:120], "caption": cap[:500], "text": full})
  return {
      "title": title[:400],
      "journal": journal[:200],
      "pub_year": pub_year,
      "abstract": abstract,
      "supplements": supps,
  }


def main():
  SCRATCH.mkdir(exist_ok=True)
  META_DIR.mkdir(exist_ok=True)
  rows = list(csv.DictReader((HERE / "batch.csv").open(newline="", encoding="utf-8")))
  prefixes = list(dict.fromkeys(r["key"].split("/")[0] for r in rows))
  print(f"Total rows={len(rows)}, unique S3 prefixes={len(prefixes)}", flush=True)

  index = {}
  counts = {}
  for idx, prefix in enumerate(prefixes, 1):
    mp = META_DIR / f"{prefix}.json"
    if mp.exists():
      info = json.loads(mp.read_text(encoding="utf-8"))
      index[prefix] = info
      st = str(info.get("http_status", "err"))
      counts[st] = counts.get(st, 0) + 1
      continue
    time.sleep(SLEEP_SEC)
    url = f"{BASE}{prefix}/{prefix}.xml"
    info = {"prefix": prefix, "url": url, "access_date": "2026-12-28"}
    try:
      req = urllib.request.Request(url, headers={"User-Agent": "asthma-audit-research/1.0"})
      with urllib.request.urlopen(req, timeout=20) as resp:
        blob = resp.read(MAX_XML_BYTES + 1)
        info["http_status"] = resp.status
        info["bytes"] = len(blob)
        if len(blob) > MAX_XML_BYTES:
          info["parse_error"] = "xml_exceeds_4mb"
        else:
          try:
            info.update(parse_xml(blob))
          except Exception as pe:
            info["parse_error"] = f"{type(pe).__name__}:{pe}"
    except urllib.error.HTTPError as e:
      info["http_status"] = e.code
    except Exception as e:
      info["http_status"] = 0
      info["fetch_error"] = f"{type(e).__name__}:{e}"
    mp.write_text(json.dumps(info, indent=1), encoding="utf-8")
    index[prefix] = info
    st = str(info.get("http_status", "err"))
    counts[st] = counts.get(st, 0) + 1
    if idx % 25 == 0 or idx == len(prefixes):
      print(f"  [{idx}/{len(prefixes)}] status_counts={counts}", flush=True)

  (SCRATCH / "xml_index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
  print(f"DONE: {len(index)} prefixes, status_counts={counts}", flush=True)


if __name__ == "__main__":
  main()
