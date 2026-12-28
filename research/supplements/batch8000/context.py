"""Fetch PMC OA S3 XML captions/abstracts for batch8000 (reusing cached XMLs read-only, <= 1 req/sec)."""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUP = HERE.parent
SCRATCH = HERE / "scratch"
META_DIR = SCRATCH / "xml_meta"
BASE = "https://pmc-oa-opendata.s3.amazonaws.com/"
MAX_XML_BYTES = 4_000_000
SLEEP_SEC = 1.2

sys.path.insert(0, str(SUP / "batch4000"))
from context import parse_xml  # noqa: E402

CACHE_XML_DIRS = [
    SUP / "batch4000" / "scratch" / "main_xml",
    SUP / "batch6000" / "scratch" / "main_xml",
    SUP / "content-next" / "scratch",
    SUP / "content" / "scratch",
]
CACHE_META_DIRS = [
    SUP / "batch4000" / "scratch" / "xml_meta",
    SUP / "batch6000" / "scratch" / "xml_meta",
]


def find_cached_meta(prefix):
  local = META_DIR / f"{prefix}.json"
  if local.exists():
    return json.loads(local.read_text(encoding="utf-8")), "local"
  for d in CACHE_META_DIRS:
    cand = d / f"{prefix}.json"
    if cand.exists():
      info = json.loads(cand.read_text(encoding="utf-8"))
      if info.get("http_status") == 200 and not info.get("parse_error"):
        return info, "reused_meta"
  for d in CACHE_XML_DIRS:
    cand = d / f"{prefix}.xml"
    if cand.exists():
      blob = cand.read_bytes()
      if len(blob) <= MAX_XML_BYTES:
        info = {"prefix": prefix, "url": f"{BASE}{prefix}/{prefix}.xml", "access_date": "2026-12-28", "http_status": 200, "bytes": len(blob)}
        info.update(parse_xml(blob))
        return info, "reused_xml"
  return None, None


def main():
  SCRATCH.mkdir(exist_ok=True)
  META_DIR.mkdir(exist_ok=True)
  rows = list(csv.DictReader((HERE / "batch.csv").open(newline="", encoding="utf-8")))
  prefixes = list(dict.fromkeys(r["key"].split("/")[0] for r in rows))
  print(f"Total rows={len(rows)}, unique S3 prefixes={len(prefixes)}", flush=True)

  index = {}
  counts = {}
  reused = 0
  fetched = 0
  for idx, prefix in enumerate(prefixes, 1):
    info, src = find_cached_meta(prefix)
    if info is not None:
      index[prefix] = info
      if src != "local":
        (META_DIR / f"{prefix}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
        reused += 1
      st = str(info.get("http_status", "err"))
      counts[st] = counts.get(st, 0) + 1
      continue

    time.sleep(SLEEP_SEC)
    url = f"{BASE}{prefix}/{prefix}.xml"
    info = {"prefix": prefix, "url": url, "access_date": "2026-12-28"}
    try:
      req = urllib.request.Request(url, headers={"User-Agent": "asthma-audit-research/1.0"})
      with urllib.request.urlopen(req, timeout=25) as resp:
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
    (META_DIR / f"{prefix}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    index[prefix] = info
    fetched += 1
    st = str(info.get("http_status", "err"))
    counts[st] = counts.get(st, 0) + 1
    if fetched % 25 == 0 or idx == len(prefixes):
      print(f"  [{idx}/{len(prefixes)}] fetched={fetched} reused={reused} status_counts={counts}", flush=True)

  (SCRATCH / "xml_index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
  print(f"DONE: {len(index)} prefixes, fetched={fetched}, reused={reused}, status_counts={counts}", flush=True)


if __name__ == "__main__":
  main()
