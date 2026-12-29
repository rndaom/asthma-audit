"""Check the two correction references offline."""
import argparse
import csv
import gzip
import json
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PMID, PMC = "21357889", "PMC9487720"
SOURCES = {
    "607": ("extension/extension_dispositions.csv", "ext_id", "extension/scratch/broad-3"),
    "608": ("broad-0400/broad_0400_dispositions.csv", "b400_id", "broad-0400/scratch/p4"),
}


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def record(path, key, value):
    item, = (r for r in rows(path) if r[key] == value)
    return item


def ledgers(items):
    target = record(ROOT / "data/direct/index-0100.csv", "id", PMID)
    assert (target["source"], target["pmcid"], target["notice"]) == ("MED", PMC, "0")
    refs = [r for r in rows(HERE.parent / "unkeyed/references.csv") if r["target"] == "MED:" + PMID]
    assert [i["source_row"] for i in items] == [r["source_row"] for r in refs] == list(SOURCES)
    for r, i in zip(refs, items):
        assert (i["target_pmid"], i["target_pmcid"]) == (PMID, PMC)
        assert r["target_doi"] == target["doi"] and r["reference"] == i["reference"]
        assert r["status"] == i["prior_status"] and not r["correction_doi"] and not r["correction_pmid"]
        assert r["candidates"] == ("PMC:" + i["notice_pmcid"] if r["source_row"] == "607" else "")
        path, key, _ = SOURCES[i["source_row"]]
        old = record(ROOT / "research/notices" / path, key, i["prior_id"])
        assert old["disposition_group"] == i["prior_group"]
        assert old["notice_subtype"] == "unknown_erratum_or_notice" and old["target_or_related_id"] == PMC
        assert old["pmcid"] == i["notice_pmcid"] and old["title"] == i["notice_title"]
        notice = record(ROOT / old["snapshot_file"], "id", i["notice_pmcid"])
        assert (notice["source"], notice["notice"]) == ("PMC", "1")
    print("Verified two reference rows and both earlier notice assessments")


def sources(items, direct, notices):
    with gzip.open(direct / "00106.json.gz") as f:
        review, = (r for r in json.load(f) if r["source"] == "MED" and r["id"] == PMID)
    assert review["pmcid"] == PMC and "Review" in review["pubTypeList"]["pubType"]
    refs = [r for r in review["commentCorrectionList"]["commentCorrection"] if r["type"] == "Erratum in"]
    assert len(refs) == len(items)
    for r, i in zip(refs, items):
        assert not r.get("id") and r["reference"] == i["reference"] and r.get("note", "") == i["index_note"]
        batch = ET.parse(notices / SOURCES[i["source_row"]][2] / "pmc_efetch.xml")
        a, = (a for a in batch.findall("article") if
              a.findtext('front/article-meta/article-id[@pub-id-type="pmcid"]') == i["notice_pmcid"])
        assert a.get("article-type") == "correction" and a.find("body") is None and i["xml_body"] == "absent"
        m = a.find("front/article-meta")
        assert m.findtext('article-id[@pub-id-type="doi"]') == i["notice_doi"]
        assert m.findtext("title-group/article-title") == i["notice_title"]
        assert m.findtext("volume") == "20" and m.findtext("issue") == "120"
        assert m.findtext("fpage") == m.findtext("lpage") == r["reference"].split(":")[-1]
        link, = m.findall('related-article[@related-article-type="corrected-article"]')
        assert link.get("{http://www.w3.org/1999/xlink}href") == link.findtext('pub-id[@pub-id-type="pmcid"]') == PMC
        assert link.findtext('pub-id[@pub-id-type="pmid"]') == PMID
        assert link.findtext("article-title") == review["title"].rstrip(".")
        assert [link.findtext(k) for k in ("volume", "issue", "fpage", "lpage")] == ["20", "119", "23", "33"]
    print("Verified citation metadata, notice DOIs and both corrected-article links")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", type=Path)
    parser.add_argument("--notices", type=Path)
    args = parser.parse_args()
    if not __debug__ or bool(args.direct) != bool(args.notices):
        parser.error("Enable assertions and provide both cache paths or neither")
    items = rows(HERE / "notices.csv")
    ledgers(items)
    if args.direct:
        sources(items, args.direct, args.notices)
