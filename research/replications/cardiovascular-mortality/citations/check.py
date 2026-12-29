"""Reconcile the five incoming PubMed links and a separate secondary report."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCE = "40272211"
DOI = "10.1177/17534666251333965"
NUMBERS = ("1.30", "1.20", "1.42", "1.35", "1.27", "1.42", "1.48", "1.16", "1.89",
           "1.33", "1.25", "1.41", "1.53", "1.04", "2.23", "1.26", "1.05", "1.51")


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, strict=True))


def text(node):
    return " ".join("".join(node.itertext()).split())


def check_summary(s):
    assert "11,380,027" in s and re.search(r"\b29\b", s)
    assert tuple(re.findall(r"\b[12]\.\d\d\b", s)) == NUMBERS


def public(rows):
    assert len(rows) == 6 and rows[-1]["scope"] == "additional" and rows[-1]["disposition"] == "exact"
    assert rows[-1]["reference"] == "7" and rows[-1]["url"].endswith("256/407#page=9")
    assert all(r["scope"] == "pubmed" for r in rows[:-1])
    assert Counter(r["disposition"] for r in rows[:-1]) == {"qualitative": 2, "other": 3}
    ids = [r["pmid"] for r in rows[:-1]]
    assert len(set(ids)) == 5 and SOURCE not in ids
    assert sum(int(r["explicit_links"]) for r in rows[:-1]) == 8
    assert sum(int(r["range_links"]) for r in rows[:-1]) == 1
    index = {r["id"]: r for r in read(ROOT / "data/direct/index-0000.csv") if r["source"] == "MED"}
    assert index[SOURCE]["doi"] == DOI
    for r in rows[:-1]:
        item = index[r["pmid"]]
        assert (item["pmcid"], item["doi"], item["notice"]) == (r["pmcid"], r["doi"], "0")
        assert r["url"] == "https://pmc.ncbi.nlm.nih.gov/articles/" + r["pmcid"] + "/"
    return ids


def article(a, row):
    ids = {x.get("pub-id-type"): x.text for x in a.findall("front/article-meta/article-id")}
    assert all(ids[k] == row[k] for k in ("pmid", "pmcid", "doi"))
    assert not a.findall(".//related-article")
    date = a.find("front/article-meta/pub-date[@pub-type='epub']")
    assert "-".join(date.findtext(k).zfill(2) for k in ("year", "month", "day")) == row["published"]
    body = a.find("body")
    ref, = [r for r in a.findall(".//ref") if r.findtext(".//pub-id[@pub-id-type='pmid']") == SOURCE]
    assert ref.findtext(".//pub-id[@pub-id-type='doi']") == DOI
    assert ref.findtext("label").strip(".") == row["reference"]
    links = [x for x in body.iter("xref") if ref.get("id") in x.get("rid", "").split()]
    assert len(links) == int(row["explicit_links"])
    ranges = re.findall(r"\[(\d+)\s*[–-]\s*(\d+)\]", text(body))
    assert sum(int(lo) < int(row["reference"]) < int(hi) for lo, hi in ranges) == int(row["range_links"])
    if not links:
        assert row["reference"] == "31" and ("25", "32") in ranges
    paragraphs = [p for p in body.iter("p") if any(x in links for x in p.iter("xref"))]
    mortality = any("cardiovascular mortality" in text(p).lower() for p in paragraphs)
    assert mortality == (row["disposition"] == "qualitative")
    content = text(body) + " " + " ".join(text(z) for z in a.findall("front/article-meta/abstract"))
    assert not re.search(r"(?<!\d)1[.,]260*\b|\b26\s*(?:%|percent)|1[.,]05.{0,14}1[.,]51", content, re.I)


def replay(paths, rows, ids):
    links, = json.loads(paths["cvm-citing.json"].read_bytes())["linksets"]
    group, = links["linksetdbs"]
    assert links["ids"] == [SOURCE] and group["linkname"] == "pubmed_pubmed_citedin"
    assert group["links"] == ids
    source = ET.parse(paths["PMC12035221.1.xml"]).getroot()
    assert source.findtext("front/article-meta/article-id[@pub-id-type='pmid']") == SOURCE
    assert not source.findall(".//related-article")
    check_summary(text(source.find("front/article-meta/abstract")))
    assert re.search(r"1\.26.{0,20}1\.05.{0,8}1\.51.{0,32}Figure 4", text(source.find("body")))
    records = {x.findtext("MedlineCitation/PMID"): x for name in ("cvm-pub.xml", "pub.xml")
               for x in ET.parse(paths[name]).getroot()}
    assert not records[SOURCE].findall(".//CommentsCorrections")
    papers = {x.findtext("front/article-meta/article-id[@pub-id-type='pmid']"): x
              for x in ET.parse(paths["pmc.xml"]).getroot()}
    assert set(papers) == set(ids)
    for row in rows[:-1]:
        k = row["pmid"]
        assert not records[k].findall(".//CommentsCorrections")
        refs = records[k].findall(".//Reference/ArticleIdList/ArticleId[@IdType='pubmed']")
        assert [x.text for x in refs].count(SOURCE) == 1
        article(papers[k], row)
    pages = subprocess.check_output(["pdftotext", "-layout", str(paths["secondary.pdf"]), "-"],
                                    encoding="utf-8").split("\f")
    assert all(pages[i].strip().endswith(str(864+i)) for i in (7, 8, 11))
    assert "7. Jiang Y." in pages[11] and "Asthma and the risk of cardiovascular diseases" in pages[11]
    paragraph = " ".join((pages[7] + pages[8]).split()).split("In recent years,")[-1].split("[7]")[0]
    assert "cardiovascular mortality (RR 1.26" in paragraph and "[7]" in pages[8]
    check_summary(paragraph)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--raw", nargs="+", type=Path, help="Directories with the six files in sources.csv")
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    args = cli.parse_args()
    rows = read(HERE / "contexts.csv")
    ids = public(rows)
    sources = read(HERE / "sources.csv")
    assert len({s["file"] for s in sources}) == len(sources) == 6
    if args.raw:
        paths = {}
        for s in sources:
            name = s["file"]
            path, = [d / name for d in args.raw if (d / name).is_file()]
            assert hashlib.sha256(path.read_bytes()).hexdigest() == s["sha256"]
            paths[name] = path
        replay(paths, rows, ids)
    print("Five PubMed links, two qualitative and three other. One separate exact match.")
