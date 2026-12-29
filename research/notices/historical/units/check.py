"""Compare saved unit labels with two previously reviewed historical notices."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
CASES = [
    ("HIST-003", "2910398", 195, "PMC1268585", "PMC1268803", "140", "153", "792",
     "direct-0175/pmc_PMC1268803.xml", "slice1",
     "bd4ba3f0bdcf48dda3a888a269d9ac659e525b84d4198dcbcc7739c2b552b9bf",
     "fbdf3bf9dc54f410ea800d6cd764f698e6bae019f5ed72ccf8d06c7e5d000d3e"),
    ("HIST-S3-06", "6812818", 204, "PMC1499780", "PMC1500475", "285", "1229", "1526",
     "direct-0200/pmc_efetch.xml", "slice3",
     "51bdefb73edad4569fb9d3ad2434da68a7a417d752a3aab2830086edf38c08b9",
     "910421ea287a5b9dd427a171e40b1a36604f4edb7dfb7def2bc2aaf52a9299fc"),
]


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def title(text):
    return re.sub("[^a-z0-9]", "", text.lower().removeprefix("correction:"))


def check(args):
    rows = {r["hist_id"]: r for r in read(HERE.parent / "historical_recovery.csv")}
    coverage = read(HERE.parents[2] / "abstracts/number-overlap/coverage.csv")
    pages = {r["record"]: int(r["page"]) for r in coverage
             if r["record"] in {"MED:2910398", "MED:6812818"} and r["abstract"] == "1"}
    for key, pmid, page, target, notice, volume, first, locus, xml, part, raw_hash, scan_hash in CASES:
        row = rows[key]
        assert row["pmcid"] == notice and locus in row["exact_page_and_locus"]
        assert pages["MED:" + pmid] == page
        summary = row["concise_correction_summary"]
        if key == "HIST-003":
            assert "litres rather than litres per minute" in summary
        else:
            assert "x10^6/l" in summary and "x10^9/l" in summary and "significance unchanged" in summary
            assert 10**9 // 10**6 == 1000
        if args.direct:
            path = args.direct / f"{page:05d}.json.gz"
            assert hashlib.sha256(path.read_bytes()).hexdigest() == raw_hash
            with gzip.open(path) as f:
                record, = [x for x in json.load(f) if x["source"] == "MED" and x["id"] == pmid]
            assert record["pmcid"] == target and title(record["title"]) == title(row["title"])
            assert record["journalInfo"]["volume"] == volume and record["pageInfo"].split("-")[0] == first
            links = record.get("commentCorrectionList", {}).get("commentCorrection", [])
            assert not any(x["type"] == "Erratum in" for x in links)
            text = record["abstractText"]
            if key == "HIST-003":
                assert "FEV1" in text and text.count("L/min") == 3
            else:
                assert text.count("x 10(9)/l") == 6 and "x 10(6)/l" not in text
                assert len(re.findall(r"SD [0-9]+ x 10\(9\)/l", text)) == 3
        if args.notices:
            tree = ET.parse(args.notices / "extension-next/scratch" / xml)
            item, = [x for x in tree.findall("article") if x.findtext('.//article-id[@pub-id-type="pmcid"]') == notice]
            assert item.get("article-type") == "correction" and item.findtext(".//fpage") == locus
            assert item.findtext(".//volume") == volume and title(item.findtext(".//article-title")) == title(row["title"])
            link = item.find('.//related-article[@related-article-type="corrected-article"]')
            assert link.get("{http://www.w3.org/1999/xlink}href") == target
            assert link.get("vol") == volume and link.get("page") == first
            scan = args.notices / "historical/scratch" / part / f"{notice}_p1.png"
            assert hashlib.sha256(scan.read_bytes()).hexdigest() == scan_hash
        print(key, pmid, notice)
    print("Verified two ledger entries and page numbers")
    if args.direct:
        print("Verified three FEV1 unit labels and six count multipliers")
    if args.notices:
        print("Verified two PMC targets and scan hashes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", type=Path)
    parser.add_argument("--notices", type=Path)
    if not __debug__:
        parser.error("Enable assertions")
    check(parser.parse_args())
