"""Check two historical Thorax corrections against frozen abstract records."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
HREF = "{http://www.w3.org/1999/xlink}href"
CASES = [
    ("HIST-S2-08", "8346490", 185, "PMC464582", "PMC464931", "611-614", "1188",
     "direct-0175/pmc_PMC464931.xml",
     "11e7f3bc5ec6a6942e6fe36085391785d936ae63c5e217ee10b5048bd98ff87c",
     "fde97c9e9156a93cff33cce5863c141559b49467d3146f443498384b49076505"),
    ("HIST-S4-09", "6344309", 204, "PMC459498", "PMC459574", "108-112", "400",
     "direct-0200/pmc_efetch.xml",
     "51bdefb73edad4569fb9d3ad2434da68a7a417d752a3aab2830086edf38c08b9",
     "48408413c8ef66cd01e8340a50553d1bf881b1682a0040c31f65471f6e3a23ce"),
]


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def name(text):
    return re.sub("[^a-z0-9]", "", text.lower())


def verified(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest


def check(args):
    rows = {x["hist_id"]: x for x in read(HERE.parent / "historical_recovery.csv")}
    pages = {r["record"]: int(r["page"]) for r in read(HERE.parents[2] / "abstracts/number-overlap/coverage.csv")
             if r["record"] in {"MED:8346490", "MED:6344309"}}
    for key, pmid, page, target, notice, span, locus, xml, source_hash, scan_hash in CASES:
        row = rows[key]
        assert row["pmcid"] == notice and row["journal"] == "Thorax"
        assert pages["MED:" + pmid] == page and locus in row["exact_page_and_locus"]
        summary = row["concise_correction_summary"]
        if pmid == "8346490":
            assert "6 hours and 16 minutes with salbutamol" in summary
            assert (9 * 60 + 16) - (6 * 60 + 16) == 180
        else:
            assert "87.4% +/- 13.2%" in summary and "12.6% +/- 1.6%" in summary
            assert 874 - 126 == 748 and 874 + 126 == 1000
        if args.direct:
            path = args.direct / f"{page:05d}.json.gz"
            verified(path, source_hash)
            with gzip.open(path) as f:
                a, = [x for x in json.load(f) if x["source"] == "MED" and x["id"] == pmid]
            assert a["pmcid"] == target and a["pageInfo"] == span
            assert name(a["title"]) == name(row["title"])
            assert "Randomized Controlled Trial" in a["pubTypeList"]["pubType"]
            links = a.get("commentCorrectionList", {}).get("commentCorrection", [])
            assert not any(x["type"] == "Erratum in" for x in links)
            text = a["abstractText"]
            if pmid == "8346490":
                assert "Fifteen patients" in text and "random order" in text
                assert "median time with 20% or more of the maximum achieved increase in FEV1" in text
                assert "9 hours and 16 minutes with salbutamol" in text
                assert any(x["type"] == "Comment in" and x["id"] == "7908764" for x in links)
            else:
                assert "11 asthmatic subjects" in text
                segment = text.split("After the administration of propranolol")[1].split("By contrast")[0]
                assert "PEFR and sGaw" in segment and "decreased by 87.4% +/- 13.2%" in segment
        if args.notices:
            tree = ET.parse(args.notices / "extension-next/scratch" / xml)
            article, = [a for a in tree.findall("article") if a.findtext('.//article-id[@pub-id-type="pmcid"]') == notice]
            assert article.get("article-type") == "correction"
            assert article.findtext(".//fpage") == locus
            assert article.find('.//related-article[@related-article-type="corrected-article"]').get(HREF) == target
            part = "slice2" if key == "HIST-S2-08" else "slice4"
            verified(args.notices / "historical/scratch" / part / (notice + "_p1.png"), scan_hash)
        print(key, pmid, notice, target)
    print("Verified historical entries and abstract page numbers")
    if args.direct:
        print("Verified saved abstract text and links")
    if args.notices:
        print("Verified PMC target links and scan hashes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", type=Path)
    parser.add_argument("--notices", type=Path)
    if not __debug__:
        parser.error("Enable assertions")
    check(parser.parse_args())
