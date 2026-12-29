"""Collect and reconcile the additional Europe PMC core search."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time
import urllib.parse
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from inventory import BASE, TERMS

QUERY = TERMS + " AND NOT TITLE_ABS:asthma*"
FIELDS = ("source", "id", "pmid", "pmcid", "doi", "title", "pubYear", "abstractText",
          "pubTypeList", "language", "commentCorrectionList", "isOpenAccess",
          "hasSuppl", "hasPDF", "hasData", "citedByCount")


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def key(record):
    src, ident = record["source"], record["id"]
    check(src and ident and ":" not in src, "Missing record key")
    return f"{src}:{ident}"


def collect(cursor):
    params = dict(query=QUERY, resultType="core", pageSize=1000, cursorMark=cursor,
                  format="json")
    req = urllib.request.Request(
        BASE + "?" + urllib.parse.urlencode(params),
        headers={"User-Agent": "AsthmaLiteratureAudit/1.0", "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=110) as response:
        raw = response.read()
        if response.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
    page = json.loads(raw)
    check(page["request"]["queryString"] == QUERY and
          page["request"]["cursorMark"] == cursor, "Unexpected response")
    rows = [{k: row[k] for k in FIELDS if k in row} for row in page["resultList"]["result"]]
    check(len(rows) <= 1000 and all(key(row) for row in rows), "Invalid page")
    print("Response", sha(raw), len(rows), flush=True)
    time.sleep(1.1)
    return rows, dict(query=QUERY, cursor=cursor, next=page.get("nextCursorMark"),
                      total=page["hitCount"], observed=datetime.now(timezone.utc).isoformat(),
                      n=len(rows))


def page_data(folder, i, cursor, fetch):
    data = folder / f"{i:05d}.json.gz"
    receipt = data.with_suffix(".meta")
    if fetch and not receipt.exists():
        check(not data.exists(), f"Unpaired data file {data}")
        rows, meta = collect(cursor)
        with gzip.open(data.with_suffix(".part"), "wt", compresslevel=2,
                       encoding="utf-8") as handle:
            json.dump(rows, handle, ensure_ascii=False)
        data.with_suffix(".part").replace(data)
        receipt.with_suffix(".tmp").write_text(json.dumps(meta), encoding="utf-8")
        receipt.with_suffix(".tmp").replace(receipt)
    raw, info = data.read_bytes(), receipt.read_bytes()
    meta = json.loads(info)
    rows = json.loads(gzip.decompress(raw))
    check(meta["query"] == QUERY and meta["cursor"] == cursor, f"Wrong cursor at {i}")
    check(len(rows) == meta["n"] <= 1000, f"Wrong record count at {i}")
    check(all(set(row).issubset(FIELDS) for row in rows), f"Unexpected fields at {i}")
    return rows, meta, sha(raw), sha(info)


def index_keys(name):
    result = set()
    for path in sorted((ROOT / "data" / name).glob("index-*.csv")):
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                ident = key(row)
                check(ident not in result, f"Duplicate index key {ident}")
                result.add(ident)
    check(result, f"No index files for {name}")
    return result


def write_csv(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(columns.split())
        writer.writerows(rows)


def reconcile(folder, limit, out, fetch=False, stop=None):
    if fetch:
        folder.mkdir(parents=True, exist_ok=True)
    direct = index_keys("direct")
    broad = index_keys("broad") - direct
    delta = ROOT / "research/discovery/date-check/differences.csv"
    with delta.open(encoding="utf-8", newline="") as handle:
        added = {key(r) for r in csv.DictReader(handle)
                 if r["direct"] == r["broad"] == "0" and r["final_date_window"] == "1"}
    seen, repeats, manifest, extras = {}, [], [], []
    counts, sources = Counter(), Counter()
    cursor, cursors = "*", set()
    exhausted = False
    for i in range(limit):
        if stop and stop.exists():
            raise SystemExit("Stopped before page " + str(i))
        check(cursor not in cursors, f"Cursor loop at {i}")
        cursors.add(cursor)
        rows, meta, data_sha, meta_sha = page_data(folder, i, cursor, fetch)
        for offset, row in enumerate(rows, 1):
            ident = key(row)
            digest = sha(canonical(row))
            if ident in seen:
                page, position, first = seen[ident]
                repeats.append((ident, page, position, i, offset, int(first == digest)))
                continue
            seen[ident] = (i, offset, digest)
            origin = ("direct" if ident in direct else "broad_only" if ident in broad
                      else "date_addition" if ident in added else "outside")
            has_text = bool((row.get("abstractText") or "").strip())
            counts[origin] += 1
            counts[origin + "_with_text"] += has_text
            sources[row["source"]] += 1
            if origin != "broad_only":
                extras.append((ident, i, offset, origin, row.get("pmcid", ""),
                               row.get("doi", ""), int(has_text)))
        manifest.append((i, meta["observed"], len(rows), len(seen),
                         sum(bool(r.get("abstractText")) for r in rows), data_sha, meta_sha,
                         sha(canonical(rows)), meta["total"]))
        if rows and meta["next"] == cursor:
            raise ValueError(f"Unchanged cursor on nonempty page {i}")
        if not rows or not meta["next"]:
            exhausted = True
            break
        cursor = meta["next"]

    if stop and stop.exists():
        raise SystemExit("Stopped before export")
    check(len(seen) + len(repeats) == sum(r[2] for r in manifest), "Incomplete accounting")
    summary = dict(query=QUERY, cursor_exhausted=exhausted, pages=len(manifest),
                   returned_rows=len(seen)+len(repeats), unique_keys=len(seen),
                   repeat_rows=len(repeats), changed_repeats=sum(1-x[-1] for x in repeats),
                   initial_broad_only=len(broad),
                   initial_broad_only_not_in_snapshot=len(broad)-counts["broad_only"],
                   first_occurrences=dict(counts), sources=dict(sources))
    check(exhausted or not (out / "missing.csv").exists(),
          "Use a fresh output directory for a partial snapshot")
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "pages.csv",
              "page utc count cumulative abstract_rows gzip_sha256 meta_sha256 content_sha256 hit_count",
              manifest)
    write_csv(out / "repeats.csv",
              "record first_page first_row repeated_page repeated_row same_retained_fields", repeats)
    write_csv(out / "other-keys.csv", "record page row origin pmcid doi abstract", extras)
    if exhausted:
        write_csv(out / "missing.csv", "record", ((k,) for k in sorted(broad.difference(seen))))
    (out / "summary.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n",
                                      encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=int, required=True)
    parser.add_argument("--cache", type=Path, default=ROOT / ".local/broad-extra")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--fetch", action="store_true", help="Request uncached pages from Europe PMC")
    parser.add_argument("--stop", type=Path, help="Stop before the next page if this file exists")
    args = parser.parse_args()
    if not 1 <= args.pages <= 10000:
        parser.error("Choose a positive page limit up to 10000")
    if args.out.resolve() == HERE:
        parser.error("Use a separate output directory to preserve the published snapshot")
    if args.fetch:
        import fcntl
        args.cache.mkdir(exist_ok=True, parents=True)
        with (args.cache / "lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            result = reconcile(args.cache, args.pages, args.out, True, args.stop)
    else:
        result = reconcile(args.cache, args.pages, args.out, False, args.stop)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
