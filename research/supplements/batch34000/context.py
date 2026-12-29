"""Fetch PMC OA S3 XML captions/abstracts for batch34000 (reusing cached XMLs read-only, <= 1 req/sec)."""
import csv
import datetime
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
SUP = HERE.parent
SCRATCH = HERE / "scratch"
META_DIR = SCRATCH / "xml_meta"
MAIN_XML_DIR = SCRATCH / "main_xml"
BASE = "https://pmc-oa-opendata.s3.amazonaws.com/"
MAX_XML_BYTES = 4_000_000
SLEEP_SEC = 1.25

sys.path.insert(0, str(SUP / "batch4000"))
from context import parse_xml  # noqa: E402

CACHE_XML_DIRS = [
    SUP / "batch4000" / "scratch" / "main_xml",
    SUP / "batch6000" / "scratch" / "main_xml",
    SUP / "batch8000" / "scratch" / "main_xml",
    SUP / "batch10000" / "scratch" / "main_xml",
    SUP / "batch12000" / "scratch" / "main_xml",
    SUP / "batch14000" / "scratch" / "main_xml",
    SUP / "batch16000" / "scratch" / "main_xml",
    SUP / "batch18000" / "scratch" / "main_xml",
    SUP / "batch20000" / "scratch" / "main_xml",
    SUP / "batch26000" / "scratch" / "main_xml",
    SUP / "batch32000" / "scratch" / "main_xml",
    SUP / "size-review" / "scratch",
    SUP / "content-next" / "scratch",
    SUP / "content" / "scratch",
]
CACHE_META_DIRS = [
    SUP / "batch4000" / "scratch" / "xml_meta",
    SUP / "batch6000" / "scratch" / "xml_meta",
    SUP / "batch8000" / "scratch" / "xml_meta",
    SUP / "batch10000" / "scratch" / "xml_meta",
    SUP / "batch12000" / "scratch" / "xml_meta",
    SUP / "batch14000" / "scratch" / "xml_meta",
    SUP / "batch16000" / "scratch" / "xml_meta",
    SUP / "batch18000" / "scratch" / "xml_meta",
    SUP / "batch20000" / "scratch" / "xml_meta",
    SUP / "batch26000" / "scratch" / "xml_meta",
    SUP / "batch32000" / "scratch" / "xml_meta",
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
        info = {
            "prefix": prefix,
            "url": f"{BASE}{prefix}/{prefix}.xml",
            "access_date": datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
            "http_status": 200,
            "bytes": len(blob),
        }
        info.update(parse_xml(blob))
        (MAIN_XML_DIR / f"{prefix}.xml").write_bytes(blob)
        return info, "reused_xml"
  return None, None


def fetch_url(url):
  req = urllib.request.Request(url, headers={"User-Agent": "asthma-audit-research/1.0"})
  with urllib.request.urlopen(req, timeout=25) as resp:
    return resp.status, resp.read(MAX_XML_BYTES + 1)


def main():
  SCRATCH.mkdir(exist_ok=True)
  META_DIR.mkdir(exist_ok=True)
  MAIN_XML_DIR.mkdir(exist_ok=True)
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
    info = {
        "prefix": prefix,
        "url": url,
        "access_date": datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
    }
    for attempt in range(2):
      try:
        status, blob = fetch_url(url)
        info["http_status"] = status
        info["bytes"] = len(blob)
        if status == 403:
          (META_DIR / f"{prefix}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
          raise RuntimeError(f"HTTP 403 on {url}; stopping immediately per rate-limit rule")
        if len(blob) > MAX_XML_BYTES:
          info["parse_error"] = "xml_exceeds_4mb"
        elif b"captcha" in blob[:2048].lower():
          raise RuntimeError(f"CAPTCHA detected on {url}; stopping immediately")
        else:
          (MAIN_XML_DIR / f"{prefix}.xml").write_bytes(blob)
          try:
            info.update(parse_xml(blob))
          except Exception as pe:
            info["parse_error"] = f"{type(pe).__name__}:{pe}"
        info.pop("fetch_error", None)
        break
      except urllib.error.HTTPError as e:
        info["http_status"] = e.code
        if e.code == 403:
          (META_DIR / f"{prefix}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
          raise RuntimeError(f"HTTP 403 on {url}; stopping immediately per rate-limit rule") from e
        break
      except Exception as e:
        info["http_status"] = 0
        info["fetch_error"] = f"{type(e).__name__}:{e}"
        if attempt == 0:
          time.sleep(SLEEP_SEC)
          continue
    (META_DIR / f"{prefix}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    index[prefix] = info
    fetched += 1
    st = str(info.get("http_status", "err"))
    counts[st] = counts.get(st, 0) + 1
    print(f"  [{idx}/{len(prefixes)}] {prefix}: http={st} bytes={info.get('bytes')}", flush=True)

  (SCRATCH / "xml_index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
  print(f"DONE: {len(index)} prefixes, fetched={fetched}, reused={reused}, status_counts={counts}", flush=True)


if __name__ == "__main__":
  main()
