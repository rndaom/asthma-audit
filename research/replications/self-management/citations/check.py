"""Verify citation counts and optionally replay references against local XML."""
import argparse
from collections import Counter
import csv
import hashlib
from pathlib import Path
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
DOIS = {
    "24626265": "10.1590/s1806-37132014000100003",
    "39525398": "10.3389/falgy.2024.1483897",
    "34339438": "10.1371/journal.pone.0255261",
}
RANGES = {"26369589": (21, 22, 27), "39998876": (23, 24, 62),
          "39441784": (48, 49, 50), "38670745": (30, 34, 37)}


def replay(row, path):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == row["xml_sha256"], path
    article = ET.fromstring(data)
    citing = row["citing_pmid"]
    article_ids = article.findall("./front/article-meta/article-id")
    assert [x.text for x in article_ids if x.get("pub-id-type") == "pmid"] == [citing]
    refs = list(article.iter("ref"))
    rid = row["reference_id"]
    ref, = [element for element in refs if element.get("id") == rid]
    text = ET.tostring(ref, encoding="unicode").lower()
    target = row["source_pmid"]
    assert target in text or DOIS[target] in text, citing
    if row["target_use"] == "indirect_endpoint":
        note = list(article.iter("p"))[47]
        assert "follow-up timeliness" in " ".join("".join(note.itertext()).split())
        assert all(rid not in x.get("rid", "").split() for x in note.iter("xref"))
    for loc in row["locator"].split():
        tag, pos = re.fullmatch(r"(p|tr)([1-9][0-9]*)", loc).groups()
        node = list(article.iter(tag))[int(pos) - 1]
        if citing in RANGES:
            low, number, high = RANGES[citing]
            assert refs.index(ref) + 1 == number and low < number < high
            assert re.search(rf"{low}[-–]{high}", "".join(node.itertext())), citing
        else:
            assert any(rid in x.get("rid", "").split() for x in node.iter("xref")), (citing, loc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml", type=Path, help="Directory of versioned PMC XML files")
    parser.add_argument("--elink", type=Path, help="PubMed cited-in XML with separate LinkSets")
    args = parser.parse_args()
    with (HERE / "uses.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    links = {pmid: set() for pmid in DOIS}
    for row in rows:
        citing = row["citing_pmid"]
        links[row["source_pmid"]].add(citing)
        assert row["context"].strip() and re.fullmatch(r"[0-9]+", citing)
        if row["evidence"] == "abstract":
            assert row["target_use"] == "unknown" and not row["reference_id"] and not row["xml_sha256"]
            assert row["source"] == f"https://pubmed.ncbi.nlm.nih.gov/{citing}/"
            continue
        assert row["evidence"] == ("range" if citing in RANGES else "direct")
        assert row["reference_id"] and row["locator"] and row["target_use"] != "unknown"
        assert re.fullmatch("[0-9a-f]{64}", row["xml_sha256"])
        name = row["source"].split("/")[-1]
        assert re.fullmatch(r"PMC[0-9]+\.[0-9]+\.xml", name) and name.split(".")[0] == row["pmcid"]
        assert row["source"] == f"https://pmc-oa-opendata.s3.amazonaws.com/{name[:-4]}/{name}"
        if args.xml:
            replay(row, args.xml / name)
    assert len(rows) == len(set.union(*links.values())) == 68
    assert {key: len(value) for key, value in links.items()} == {"24626265": 18, "39525398": 0, "34339438": 50}
    assert sum(bool(row["pmcid"]) for row in rows) == 66
    assert Counter(row["evidence"] for row in rows) == {"abstract": 9, "direct": 55, "range": 4}
    assert [row["citing_pmid"] for row in rows if row["target_use"] == "estimate"] == ["38534906"]
    if args.elink:
        received = {node.findtext("IdList/Id"): {x.text for x in node.findall(
            './LinkSetDb[LinkName="pubmed_pubmed_citedin"]/Link/Id')}
            for node in ET.parse(args.elink).findall("LinkSet")}
        assert received == links
    for pmid in links:
        print(pmid, len(links[pmid]), dict(Counter(
            row["target_use"] for row in rows if row["source_pmid"] == pmid)))


if __name__ == "__main__":
    main()
