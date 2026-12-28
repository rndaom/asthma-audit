"""Fetch only positively allowlisted safe aggregate batch6000 workbooks from PMC OA S3."""
import csv
import hashlib
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / "scratch"
FILES = SCRATCH / "files"
BUCKET = "https://pmc-oa-opendata.s3.amazonaws.com/"
DELAY_SECONDS = 1.25
MAX_WORKBOOK_BYTES = 150_000
ALLOWED_EXTS = {".xls", ".xlsx", ".csv", ".tsv"}


def main():
  FILES.mkdir(parents=True, exist_ok=True)
  status_rows = list(csv.DictReader((HERE / "status.csv").open(newline="", encoding="utf-8")))
  selected = [r for r in status_rows if r["triage_status"] == "selected_safe_aggregate"]
  assert selected, "No selected_safe_aggregate rows in status.csv"

  digest_rows = []
  fetched = 0
  cached = 0
  for r in selected:
    item = int(r["item"])
    pmcid = r["pmcid"]
    key = r["key"]
    expected_bytes = int(r["bytes"])
    ext = Path(key).suffix.lower()
    assert ext in ALLOWED_EXTS, f"Disallowed extension for item {item}: {ext}"
    assert expected_bytes <= MAX_WORKBOOK_BYTES, f"Oversized item {item}: {expected_bytes}"

    dest = FILES / f"{item:03d}_{pmcid}_{Path(key).name}"
    if dest.exists() and dest.stat().st_size == expected_bytes:
      blob = dest.read_bytes()
      http_status = "cached"
      cached += 1
    else:
      url = BUCKET + key
      req = urllib.request.Request(url, headers={"User-Agent": "asthma-supplement-check/1.0"})
      blob = b""
      http_status = ""
      try:
        with urllib.request.urlopen(req, timeout=45) as resp:
          http_status = str(resp.status)
          blob = resp.read(MAX_WORKBOOK_BYTES + 1)
      except urllib.error.HTTPError as e:
        http_status = str(e.code)
      except Exception as e:
        http_status = f"err:{type(e).__name__}"
      time.sleep(DELAY_SECONDS)

      if http_status == "200":
        if len(blob) != expected_bytes or len(blob) > MAX_WORKBOOK_BYTES:
          raise RuntimeError(f"Byte mismatch for item {item} {key}: got {len(blob)}, expected {expected_bytes}")
        dest.write_bytes(blob)
        fetched += 1

    sha256 = hashlib.sha256(blob).hexdigest() if blob else ""
    digest_rows.append([item, pmcid, key, expected_bytes, len(blob), http_status, sha256])
    print(f"[{item:3d}] {pmcid} {Path(key).name:32s} {http_status:6s} {len(blob):6d} B {sha256[:12]}", flush=True)

  with (HERE / "digests.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["item", "pmcid", "key", "expected_bytes", "bytes_read", "http_status", "sha256"])
    w.writerows(digest_rows)

  print(f"DONE: selected={len(selected)} fetched={fetched} cached={cached} ok={sum(1 for r in digest_rows if r[5] in ('200','cached'))}")


if __name__ == "__main__":
  main()
