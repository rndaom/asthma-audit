"""Compare the 24 December 2026 Crossref Retraction Watch edition with local identifiers."""
import argparse
import csv
import gzip
import hashlib
import html
import io
import json
import re
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REV = "fd02de51641b7a45082217e496bbc7122b53c9c9"
URL = f"https://gitlab.com/crossref/retraction-watch-data/-/raw/{REV}/retraction_watch.csv"
SOURCE = "b1e799f76def4fc7ccc2df3ba4e1e10060a439d5"
NOTICES = [
    "master_notices_audit.csv", "reconciliation/reconciliation_master.csv",
    "extension/extension_dispositions.csv", "extension-next/extension_next_dispositions.csv",
    "broad-0250/broad_0250_dispositions.csv", "historical/historical_recovery.csv",
]
RELATIONS = [
    "actions.csv", "versions.csv", "markers.csv", "withdrawn_updates.csv", "watch.csv",
    "paired/notices.csv", "paired/pairs.csv", "paired/targets.csv", "paired-followup/review.csv",
    "paired-followup/metadata.csv", "unkeyed/references.csv",
]
CITED_BY = {"17103": "19587"}
RECOVERED = {"28222": "10.25005/2074-0581-2016-18-3-90-94"}
TERMS = re.compile(r"asthma|\basma\b|asthme|астм|哮喘", re.I)


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def doi(value):
    value = re.sub(r"^(?:https?://(?:dx\.)?doi.org/|doi:\s*)", "", value.strip().lower())
    return value if value.startswith("10.") else ""


def pmid(value):
    return "MED:" + value if value.isdigit() and int(value) else ""


def title(value):
    value = unicodedata.normalize("NFKC", html.unescape(value)).casefold()
    value = re.sub(r"^(?:withdrawn|retracted|withdrawal|retraction)\s*:\s*", "", value)
    return "".join(c for c in value if c.isalnum())


def history(include_extensions=False):
    known = defaultdict(set)
    notices = list(NOTICES)
    if include_extensions:
        notices.extend(f"broad-{n:04}/broad_{n:04}_dispositions.csv" for n in range(300,701,100))
    for group, files in [("notices", notices), ("relations", RELATIONS)]:
        for filename in files:
            for row in records(ROOT / "research" / group / filename):
                rid = next((row[k] for k in ("source_row_id", "recon_id", "ext_id", "ext_next_id",
                           "b250_id", "hist_id", "b300_id", "b400_id", "b500_id", "b600_id", "b700_id") if row.get(k)), group)
                for k in ("doi", "linked_notice_or_target_doi", "target_or_related_doi",
                          "notice_doi", "target_doi", "checked_doi", "correction_doi"):
                    for value in re.split(r"[;,|\s]+", row.get(k, "")):
                        if doi(value):
                            known[doi(value)].add(rid)
                if row.get("source") and row.get("record_id"):
                    known[row["source"] + ":" + row["record_id"]].add(rid)
                if pmid(row.get("pmid", "")):
                    known[pmid(row["pmid"])].add(rid)
                for k in ("target", "linked_record", "record", "linked_notice_or_target_id",
                          "target_or_related_id", "notice", "article", "correction_pmid"):
                    if pmid(row.get(k, "")):
                        known[pmid(row[k])].add(rid)
                    for key in re.findall(r"\b[A-Z]+:[A-Za-z0-9_.-]+", row.get(k, "")):
                        known[key].add(rid)
    return known


def scan():
    with urllib.request.urlopen(URL, timeout=90) as response:
        raw = response.read()
    if hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() != SOURCE:
        raise ValueError("Unexpected source revision")
    source = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    identifiers, titles = set(RECOVERED.values()), set()
    for row in source:
        for side in ("OriginalPaper", "Retraction"):
            identifiers.update((doi(row[side+"DOI"]), pmid(row[side+"PubMedID"])))
        if TERMS.search(row["Title"]):
            titles.add(title(row["Title"]))
    identifiers.discard("")
    return source, identifiers, titles


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--broad", type=int, default=275, help="Last broad shard number, or -1 for all")
    parser.add_argument("--out", type=Path, default=HERE)
    parser.add_argument("--include-extensions", action="store_true",
                        help="Include broad notice decisions from the remaining segments, 0300 to 0725")
    args = parser.parse_args()
    if args.include_extensions and args.out.resolve() == HERE:
        parser.error("Choose a new --out directory to preserve the initial comparison")
    args.out.mkdir(parents=True, exist_ok=True)
    source, identifiers, titles = scan()
    known = history(args.include_extensions)
    matches, labels = defaultdict(set), defaultdict(set)
    summary = {"all_rows":len(source), "source_counts":dict(Counter(r["RetractionNature"] for r in source))}
    for feed, limit in [("direct", 200), ("broad", args.broad)]:
        files = sorted((ROOT / "data" / feed).glob("index-*.csv"))
        if limit < 0:
            limit = int(files[-1].stem.split("-")[1])
        total = 0
        for shard in range(0, limit+1, 25):
            for row in records(ROOT / "data" / feed / f"index-{shard:04}.csv"):
                total += 1
                rec = row["source"] + ":" + row["id"]
                for key in (rec, doi(row["doi"])):
                    if key in identifiers:
                        matches[key].add((feed,rec))
        summary[feed] = {"last_shard":limit, "rows":total}
        pages = [ROOT / ".local" / feed / f"{n:05}.json.gz" for n in range(limit+25)]
        pages = [path for path in pages if path.is_file()]
        for path in pages:
            with gzip.open(path) as f:
                for row in json.load(f):
                    if TERMS.search(row.get("title","")):
                        text = title(row["title"])
                        if text in titles and len(text) >= 24:
                            labels[text].add((feed,row["source"]+":"+row["id"]))
        summary[feed]["title_pages"] = len(pages)
    output = []
    join = lambda a: "|".join(sorted(set(a)))
    for row in source:
        keys = [doi(row[side+"DOI"]) for side in ("OriginalPaper", "Retraction")]
        keys += [pmid(row[side+"PubMedID"]) for side in ("OriginalPaper", "Retraction")]
        recovered = RECOVERED.get(row["Record ID"], "")
        original = matches[keys[0]] | matches[keys[2]] | matches[recovered]
        notice = matches[keys[1]] | matches[keys[3]]
        text = title(row["Title"])
        if not (original or notice or text in titles or row["Record ID"] in CITED_BY):
            continue
        hints = labels[text] if not original else set()
        old = known[keys[0]] | known[keys[2]] | known[recovered]
        new = known[keys[1]] | known[keys[3]]
        for _, rec in original:
            old |= known[rec]
        for _, rec in notice:
            new |= known[rec]
        result = [row["Record ID"],row["RetractionNature"],*keys,
                  join(r for f,r in original if f=="direct"),join(r for f,r in original if f=="broad"),
                  join(r for f,r in notice),join(r for f,r in hints),int(text in titles),join(old),join(new),recovered,CITED_BY.get(row["Record ID"], "")]
        output.append(result)
    fields = "rw_id event original_doi notice_doi original_pmid notice_pmid direct_original broad_original notice_records title_candidates title_signal original_history notice_history recovered_doi cited_by_rw".split()
    with (args.out/"matches.csv").open("w",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(output)
    summary["matched"] = dict(Counter(r[1] for r in output))
    summary["history_endpoints"] = dict(Counter(
        ("original" if r[11] else "-") + "/" + ("notice" if r[12] else "-") for r in output))
    if args.include_extensions:
        summary["notice_segments_through"] = "0725"
    summary["source_revision"] = REV
    (args.out/"counts.json").write_text(json.dumps(summary,indent=2)+"\n")


if __name__ == "__main__":
    main()
