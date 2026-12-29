"""Check abstract order and denominator alternatives for PMID 21586508 offline."""
import argparse
import csv
import gzip
import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
PMID = "21586508"
NCT = "NCT00463866"
ABSTRACT = ["0.268", "0.172", "0.094", "0.232", "0.138", "0.764"]
EXCERPT = ["0.094", "0.172", "0.268", "0.076", "0.138", "0.232"]


def rows(name):
    with (HERE.parent / name).open(newline="") as f:
        return list(csv.DictReader(f))


def arithmetic():
    a = list(map(Decimal, ABSTRACT))
    differences = [x - y for x, y in zip(a[:3], a[3:])]
    assert differences == list(map(Decimal, ["0.036", "0.034", "-0.670"]))
    assert min(map(abs, differences)) > Decimal("0.001")
    reordered = EXCERPT[2::-1] + EXCERPT[:2:-1]
    assert reordered[:5] == ABSTRACT[:5] and reordered[5] != ABSTRACT[5]
    assert 4203 + 4221 == 8424 and (4203 - 195, 4221 - 176) == (4008, 4045)
    assert 4008 + 4045 == 8053
    for n, percent in [(8424, "15.90"), (8053, "16.63")]:
        assert f"{133900 / n:.2f}" == percent
    print("Rate differences", *differences)
    print("High stratum as a percentage of 8424 and 8053", "15.90", "16.63")


def sources(args, entry):
    with gzip.open(args.direct / f'{int(entry["page"]):05}.json.gz') as f:
        record, = [x for x in json.load(f) if x["source"] == "MED" and x["id"] == PMID]
    with gzip.open(args.registry / "541cff9781a0e8f88460.xml.gz") as f:
        paper = ET.parse(f).find(f".//MedlineCitation[PMID='{PMID}']")
    assert paper.findtext("CommentsCorrectionsList/CommentsCorrections[@RefType='ErratumIn']/RefSource") == entry["reference"]
    methods = paper.findtext("Article/Abstract/AbstractText[@Label='METHODS']")
    assert "8424 asthma patients" in methods and "1339 (17%)" in methods
    results = paper.findtext("Article/Abstract/AbstractText[@Label='RESULTS']")
    sentence = results.split(". ")[0]
    assert "In no stratum was the difference between the treatment groups statistically significant." in results
    assert sentence.startswith("In all three strata there were fewer exacerbations in the 2 × 2")
    assert "than in the 1 × 2" in sentence and re.findall(r"0[.]\d{3}", sentence) == ABSTRACT
    data = {}
    for r in rows("crossref.csv"):
        if r["file"] in {"cr-1753465811407236.json", "cr-1753465812453517.json"}:
            raw = (args.crossref / r["file"]).read_bytes()
            assert hashlib.sha256(raw).hexdigest() == r["sha256"]
            obj = json.loads(raw)["message"]
            data[obj["DOI"]] = obj
    article, notice = data["10.1177/1753465811407236"], data["10.1177/1753465812453517"]
    for a, field, b in [(article, "updated-by", notice), (notice, "update-to", article)]:
        event, = a[field]
        assert (event["source"], event["type"], event["DOI"]) == ("publisher", "correction", b["DOI"])
    assert NCT in article["abstract"]
    for value in [record["abstractText"], article["abstract"]]:
        assert sentence in " ".join(html.unescape(re.sub("<[^>]+>", " ", value)).split())

    text = (args.registry / "condition1").read_text()
    start = text.rindex('{"protocolSection"', 0, text.index(f'"{NCT}"'))
    study = json.JSONDecoder().raw_decode(text, start)[0]
    assert study["protocolSection"]["identificationModule"]["nctId"] == NCT
    results = study["resultsSection"]
    flow = results["participantFlowModule"]["periods"][0]["milestones"][0]
    assert flow["type"] == "STARTED"
    for j, (x, counts) in enumerate(zip(flow["achievements"], [(4203, 195), (4221, 176)], strict=True)):
        assert x["groupId"] == f"FG00{j}" and "had no efficacy data" in x["comment"]
        assert tuple(map(int, re.findall(r"\d+", x["comment"]))) == counts
        assert int(x["numSubjects"]) == counts[0] - counts[1]
    overall = results["outcomeMeasuresModule"]["outcomeMeasures"][0]
    assert (overall["type"], overall["paramType"], overall["timeFrame"]) == ("PRIMARY", "MEAN", "6 months")
    assert overall["title"] == "Number of Severe Asthma Exacerbations Per Participant."
    assert [int(x["value"]) for x in overall["denoms"][0]["counts"]] == [4008, 4045]
    print("Verified abstract sequence, correction link and registry denominators")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["direct", "crossref", "registry", "excerpt"]:
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    if not __debug__ or sum(bool(x) for x in [args.direct, args.crossref, args.registry]) not in (0, 3):
        parser.error("Enable assertions and supply all three source directories or none")
    entry, = [x for x in rows("screen.csv") if x["source_row"] == "625"]
    assert entry["pmid"] == PMID
    assert any(x["pmid"] == PMID and x["nct"] == NCT for x in rows("registry.csv"))
    arithmetic()
    if args.direct:
        sources(args, entry)
    if args.excerpt:
        raw = args.excerpt.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == "b4fa452873fffe7e7644799e9595c37fb1215d8ad5cf1ad086c2e93cf039d739"
        assert re.findall(r"0[.]\d{3}", raw.decode().split("L266@P3:")[1].split("Figure 2")[0]) == EXCERPT
        print("Verified numbers in partial transcription only")
