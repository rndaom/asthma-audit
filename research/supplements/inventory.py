"""Inventory publicly listed objects. No article or attachment requests."""
import argparse
from collections import Counter, defaultdict
import csv
import datetime
import fcntl
import gzip
import json
from pathlib import Path
import re
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = HERE / "scratch"
BASE = "https://pmc-oa-opendata.s3.amazonaws.com/"
SHEETS = {"xls", "xlsx", "xlsb", "xlsm", "ods", "csv", "tsv", "tab", "numbers"}
ARCHIVES = {"zip", "gz", "tar", "tgz", "rar", "7z", "bz2", "xz"}
IMAGES = {"jpg", "jpeg", "png", "gif", "webp", "svg", "tif", "tiff", "bmp"}


def write_csv(name, fields, rows):
    path = HERE / name
    tmp = path.with_suffix(".part")
    with tmp.open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)
    tmp.replace(path)


def articles():
    result = {}
    for f in sorted((ROOT / "data/direct").glob("index-*.csv")):
        with f.open() as stream:
            for row in csv.DictReader(stream):
                if row["open_access"] == "Y":
                    key = row["source"] + ":" + row["id"]
                    result[key] = (row["pmcid"], row["supplement"], row["match"], row["notice"], row["doi"])
    if not result:
        raise RuntimeError("No open access index rows found")
    return result


def journal_links(data):
    # Only read relationship metadata from the existing local index cache.
    # Preserve previously exported relationships on machines without the cache.
    related = set()
    path = HERE / "journal-links.csv"
    if path.exists():
        with path.open() as stream:
            related.update(tuple(r) for r in list(csv.reader(stream))[1:] if r[0] in data)
    seen = set()
    for page in sorted((ROOT / ".local/direct").glob("*.json.gz")):
        with gzip.open(page) as stream:
            for r in json.load(stream):
                src = r["source"] + ":" + r["id"]
                for x in r.get("commentCorrectionList", {}).get("commentCorrection", []):
                    kind = x.get("type", "")
                    if not re.search(r"errat|corrig|correct|retract|concern|withdraw", kind, re.I):
                        continue
                    if not x.get("source") or not x.get("id"):
                        continue
                    other = x["source"] + ":" + x["id"]
                    if src in data:
                        seen.add((src, kind, other, "direct"))
                    elif other in data:
                        seen.add((other, kind, src, "reverse"))
    related.update(seen)
    write_csv("journal-links.csv", "record relationship other direction", sorted(related))
    by_key = defaultdict(set)
    for src, kind, other, direction in related:
        by_key[src].add(other)
        if other in data:
            by_key[other].add(src)
    return by_key


def notice_refs(data):
    aliases = defaultdict(set)
    with (HERE / "../notices/master_notices_audit.csv").open() as stream:
        for row in csv.DictReader(stream):
            ref = row["source_row_id"]
            for field in ("doi", "linked_notice_or_target_doi"):
                value = row[field].lower().strip()
                if value.startswith("10."):
                    aliases[value].add(ref)
            for field in ("pmid", "linked_notice_or_target_id"):
                value = row[field].strip()
                if re.fullmatch(r"(?:PMID:|MED:)?[0-9]{5,10}", value):
                    aliases["MED:" + value.split(":")[-1]].add(ref)
            if row["pmcid"].startswith("PMC"):
                aliases[row["pmcid"]].add(ref)
    return {key: "|".join(sorted(aliases.get(key, set()) | aliases.get(rec[4].lower(), set()) |
                                 aliases.get(rec[0], set()))) for key, rec in data.items()}


def classify(key, pmcid):
    parent, sep, name = key.partition("/")
    if not sep or not re.fullmatch(re.escape(pmcid) + r"\.\d+", parent):
        raise ValueError("Unexpected object key")
    if name in {parent + "." + ext for ext in ("xml", "txt", "json", "pdf")}:
        return "primary"
    ext = name.rsplit(".", 1)[-1].lower()
    if ext in SHEETS:
        return "table"
    if ext in ARCHIVES:
        return "archive"
    if ext in IMAGES:
        return "image"
    return "other"


def listing(pmcid, request):
    objects = []
    counts = Counter()
    token = None
    while True:
        params = {"list-type": "2", "prefix": pmcid + "."}
        if token:
            params["continuation-token"] = token
        page = ET.fromstring(request(BASE + "?" + urllib.parse.urlencode(params)))
        if page.findtext("{*}Prefix") != pmcid + "." or page.findtext("{*}IsTruncated") not in ("true", "false"):
            raise ValueError("Invalid listing")
        for obj in page.findall("{*}Contents"):
            key = obj.findtext("{*}Key")
            kind = classify(key, pmcid)
            counts[kind] += 1
            if kind not in ("primary", "image"):
                objects.append((kind, key, int(obj.findtext("{*}Size")), obj.findtext("{*}LastModified")))
        if page.findtext("{*}IsTruncated") == "false":
            break
        nxt = page.findtext("{*}NextContinuationToken")
        if not nxt or nxt == token:
            raise ValueError("Invalid continuation token")
        token = nxt
    status = "listed" if counts else "empty_prefix"
    return status, counts, objects


class Request:
    def __init__(self):
        self.next = 0

    def __call__(self, url):
        time.sleep(max(0, self.next - time.monotonic()))
        self.next = time.monotonic() + 0.8
        req = urllib.request.Request(url, headers={"User-Agent": "AsthmaLiteratureAudit/1.0"})
        with urllib.request.urlopen(req, timeout=30) as response:
            return response.read()


def fetch(pmcid, request):
    for attempt in range(3):
        try:
            return listing(pmcid, request)
        except (OSError, ValueError, ET.ParseError) as exc:
            code = getattr(exc, "code", 0)
            label = "http_" + str(code) if code else type(exc).__name__
            if code and code < 500 and code not in (408, 429):
                break
            if attempt < 2:
                delay = getattr(exc, "headers", {}).get("Retry-After", "0")
                time.sleep(max(4 ** (attempt + 1), int(delay) if delay.isdigit() else 0))
    return "error_" + label, {}, []


def export(db, data, links, refs):
    done = {pid: (status, day, json.loads(counts))
            for pid, status, day, counts in db.execute("SELECT pmcid,status,day,counts FROM checks")}
    tally = Counter()
    active = set()
    def statuses():
        for key, (pid, supp, match, notice, doi) in data.items():
            if not re.fullmatch(r"PMC\d+", pid):
                status, day, counts = "no_valid_pmcid", "", {}
            else:
                active.add(pid)
                status, day, counts = done.get(pid, ("queued", "", {}))
            tally[status] += 1
            numbers = [counts.get(k, 0) for k in ("table", "archive", "other", "image")] if status == "listed" else [""]*4
            yield (key, pid, supp, notice, len(links.get(key, ())), refs[key], status, day, *numbers)
    write_csv("article-status.csv", "record pmcid supplement notice linked_records notice_refs status checked_utc table_files archives other_objects images", statuses())
    def objects():
        for pid, raw in db.execute("SELECT pmcid,files FROM checks WHERE status='listed' ORDER BY pmcid"):
            if pid in active:
                for kind, key, size, modified in json.loads(raw):
                    yield (pid, kind, key, size, modified)
    write_csv("objects.csv", "pmcid type key bytes modified_utc", objects())
    print("Open records", len(data), "unique PMCIDs", len(active), dict(tally), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=100, help="Maximum new or retried PMCIDs. Zero exports only.")
    parser.add_argument("--retry", action="store_true", help="Revisit errors and empty prefixes once.")
    opt = parser.parse_args()
    CACHE.mkdir(exist_ok=True)
    lock = (CACHE / "lock").open("w")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    db = sqlite3.connect(CACHE / "inventory.sqlite")
    db.execute("CREATE TABLE IF NOT EXISTS checks(pmcid TEXT PRIMARY KEY,status TEXT,day TEXT,counts TEXT,files TEXT)")
    request = Request()
    remaining = opt.limit
    attempted = set()
    errors = 0
    while True:
        data = articles()
        links = journal_links(data)
        refs = notice_refs(data)
        export(db, data, links, refs)
        done = {pid for pid, status in db.execute("SELECT pmcid,status FROM checks")
                if not opt.retry or status == "listed"}
        priority = {}
        for key, (pid, supp, match, notice, doi) in data.items():
            if not re.fullmatch(r"PMC\d+", pid) or pid in done or pid in attempted:
                continue
            rank = (not (links.get(key) or refs[key]), supp != "Y", notice == "1", match != "title")
            priority[pid] = min(rank, priority.get(pid, rank))
        size = 60 if len(done) < 60 else (500 if len(done) < 500 else 2000)
        batch = sorted(priority, key=priority.get)[:min(size, max(remaining, 0))]
        if not batch:
            break
        for pid in batch:
            if (ROOT / ".local/stop").exists() or (CACHE / "stop").exists():
                export(db, data, links, refs)
                return
            status, counts, files = fetch(pid, request)
            date = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
            with db:
                db.execute("INSERT OR REPLACE INTO checks VALUES(?,?,?,?,?)",
                           (pid, status, date, json.dumps(counts), json.dumps(files, separators=(",", ":"))))
            attempted.add(pid)
            remaining -= 1
            errors = errors+1 if status.startswith("error_") else 0
            if errors >= 4:
                export(db, data, links, refs)
                raise SystemExit("Four consecutive errors. Check service availability before continuing.")
        if remaining <= 0:
            export(db, data, links, refs)
            break


if __name__ == "__main__":
    main()
