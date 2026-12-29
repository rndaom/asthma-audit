"""Reconcile the frozen citation edges, source counts and numerical checks offline."""
import csv
from collections import Counter
from hashlib import sha256
from math import exp, log, sqrt
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
KINDS = ("exact", "secondary", "qualitative", "different", "other", "notice", "unresolved")
INDEX_SHA = "b2b7339ca1129066bfaa09797c87c4c8ce15642f5a066a2bffebbdbef3b4b264"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source, strict=True))


def reconcile():
    papers = rows("sources.csv")
    edges = rows("citations.csv")
    index = HERE.parent / "direct-index/papers.csv"
    if sha256(index.read_bytes()).hexdigest() == INDEX_SHA:
        seeds = [r for r in rows(index) if r["scope"] == "direct_asthma"
                 and r["discrepancy_impact"] in ("yes", "unclear")]
        require([(r["pmcid"], r["discrepancy_impact"], r["pmid"], r["doi"]) for r in seeds]
                == [(r["pmcid"], r["initial_impact"], r["pmid"], r["doi"]) for r in papers],
                "Index selection")
    require(len(papers) == len({p["pmcid"] for p in papers}) == 25, "Target count")
    require(len(edges) == len({(r["target"], r["doi"]) for r in edges}) == 364, "Edge count")
    require(len({r["doi"] for r in edges}) == 363, "Distinct citing DOIs")
    identifiers = {}
    ocis = set()
    for i, p in enumerate(papers, 1):
        key = p["pmcid"]
        require(int(p["order"]) == i and p["initial_impact"] == ("yes" if i <= 15 else "unclear"), key)
        group = [r for r in edges if r["target"] == key]
        counts = Counter(r["use"] for r in group)
        require(sum(counts.values()) == int(p["links"]), key)
        require(all(counts[k] == int(p[k]) for k in KINDS) and set(counts) <= set(KINDS), key)
        for feed in ("pubmed", "pmc", "europe_pmc", "opencitations"):
            n = sum(len(r["ocis"].split()) if feed == "opencitations" else int(r[feed]) for r in group)
            self_link = (feed in ("pmc", "europe_pmc") and i in (15, 19)
                         or feed == "opencitations" and i in (12, 15, 20))
            require(n + self_link == int(p[feed + "_raw"]), (key, feed))
        for r in group:
            doi = r["doi"]
            require(doi.startswith("10.") and doi == doi.lower() != p["doi"].lower(), doi)
            require(r["pmid"] != p["pmid"] and r["pmcid"] != key, doi)
            for field, pattern in (("pmid", r"\d+"), ("pmcid", r"PMC\d+"), ("preprint_id", r"PPR\d+")):
                if r[field]:
                    require(re.fullmatch(pattern, r[field]), doi)
                    require(identifiers.setdefault((field, r[field]), doi) == doi, doi)
            for oci in r["ocis"].split():
                require(oci not in ocis and re.fullmatch(r"\d+-\d+", oci), oci)
                ocis.add(oci)
            require(any([int(r["pubmed"]), int(r["pmc"]), int(r["europe_pmc"]), r["ocis"]])
                    or (i == 17 and r["pmid"] == "43010545"), doi)
            checked = r["access"] in ("XML", "PDF")
            require(checked == (r["use"] != "unresolved"), doi)
            require(bool(r["context_or_limit"]) and r["source"].startswith("https://"), doi)
            if checked:
                require(r["locator"] and re.fullmatch(r"[a-f0-9]{64}", r["sha256"]), doi)
    require(sum(int(p["links"]) for p in papers) == len(edges), "Orphan link")
    print("Links by use", dict(Counter(r["use"] for r in edges)))
    print("Links by access", dict(Counter(r["access"] for r in edges)))
    print("Raw counts", {f: sum(int(p[f]) for p in papers) for f in papers[0] if f.endswith("_raw")})


def arithmetic():
    # PMC7651839 Table 4 and Results, PMC9724831 Table 1.
    require(2.29 < 4.35 < 6.66, "Order")
    print("Mortality OR from log-symmetric Results limits", sqrt(2.84 * 6.66))
    # PMC8695657 Table 4, PMC10803272 supplement S8 p. 136.
    print("Change in odds (%)", round(100 * (0.87 - 1), 2))
    se = log(14.80 / 1.78) / (2 * 1.96)
    print("Maternal log odds ratio and approximate SE", log(5.14), se)
    require(round(log(5.14), 3) == 1.637 and round(se, 3) == 0.540, "S8")
    print("S8 odds ratio", exp(1.637))
    # PMC8909487 Results and PMC10915074 Table 3.
    n = 54 - 2
    require(n == 31 + 9 + 12, "Category sum")
    for denominator in (54, n):
        print("Denominator", denominator, "percentages for 13, 19 and 31",
              [round(100 * x / denominator, 2) for x in (13, 19, 31)])


if __name__ == "__main__":
    reconcile()
    arithmetic()
