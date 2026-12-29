"""Reconcile the three citation lists and optional published document checks."""
import argparse
from collections import Counter
import csv
from decimal import Decimal as D
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream, strict=True):
            if None in row or None in row.values():
                raise ValueError(f"Malformed {name} row")
            yield row


def confirmed(row, path):
    if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError(f"Different source file for {row['doi']}")
    if row["source_type"] == "xml":
        article = ET.parse(path)
        doi = article.findtext('./front/article-meta/article-id[@pub-id-type="doi"]')
        refs = ["".join(n.itertext()).lower() for n in article.findall(".//ref")]
        if doi.lower() != row["doi"] or not any("babar" in r for r in refs):
            raise ValueError(f"Check DOI or citation in {path.name}")
    elif row["source_type"] == "bibliography":
        refs = json.loads(path.read_bytes())["message"]["reference"]
        ref = next(r for r in refs if r["key"].endswith("_bib150"))
        if ref.get("author") != "Babar" or "FEV1" not in ref.get("article-title", ""):
            raise ValueError("Check reference 150")


def check(folder):
    records = list(read("citations.csv"))
    dois, pmids, citations = set(), set(), set()
    feeds = {name: set() for name in ["pubmed_citedin", "europe_pmc", "oc"]}
    for row in records:
        doi = row["doi"]
        if doi != doi.strip().lower() or not doi.startswith("10.") or doi in dois:
            raise ValueError(f"Check DOI {doi}")
        dois.add(doi)
        if row["pmid"]:
            if not row["pmid"].isdigit() or row["pmid"] in pmids:
                raise ValueError("Check PMID")
            pmids.add(row["pmid"])
        for name in ["pubmed_citedin", "europe_pmc"]:
            if row[name] == "1" and row["pmid"]:
                feeds[name].add(doi)
            elif row[name] != "0":
                raise ValueError(f"Check {name} linkage")
        if row["oci"]:
            if row["oci"] in citations or not row["oci"].endswith("-06304214736"):
                raise ValueError("Check OpenCitations identifier")
            citations.add(row["oci"])
            feeds["oc"].add(doi)
        if not re.fullmatch("[a-f0-9]{64}", row["sha256"]) or not row["source"].startswith("https://"):
            raise ValueError("Check file information")
        if folder:
            confirmed(row, folder / row["sha256"])
    if set.union(*feeds.values()) != dois:
        raise ValueError("Citing work outside the recorded sources")
    print({key: len(items) for key, items in feeds.items()})
    print("Europe PMC and OpenCitations overlap", len(feeds["europe_pmc"] & feeds["oc"]))
    print("Distinct citing works", len(dois), dict(Counter(r["source_type"] for r in records)))
    print(dict(Counter(r["use"] for r in records)))
    end = next(r for r in read("comparisons.csv") if r["measure"] == "fev1_month3")
    group_a, group_b = (D(end[f"{g}_mean_2017"]) for g in ("a", "b"))
    print(f"Month 3 relative difference  {100*(group_b/group_a - 1):.4f}%")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="Directory of optional source copies named by SHA-256")
    check(parser.parse_args().sources)
