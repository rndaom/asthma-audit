"""Verify four Thorax references, optionally against retained sources."""
import argparse
import csv
import html
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
BASE = "10.1136/thx.2005."
DOI = BASE + "040444"
EARLY = BASE + "047803"


def read(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f, strict=True)


def check():
    inventory = [x for x in read(HERE.parent / "unkeyed/references.csv")
                 if x["target"] == "MED:16055613"]
    rows = list(read(HERE / "notices.csv"))
    audit, = [x for x in read(HERE.parents[1] / "clinical/correction-trials/corrections_audit.csv")
              if x["candidate_id"] == "CT-059"]
    assert audit["pmcid"] == "PMC1747524" and audit["doi"] == DOI
    covered = {x["pmcid"] for x in read(HERE.parents[1] / "notices/broad-0500/broad_0500_already_covered.csv")
               if x["covered_ref"] == "CT-059"}
    assert covered == {"PMC2080723", "PMC2111191"}
    assert len(rows) == len(inventory) == 4
    assert [x["pubmed_reference"] for x in rows] == audit["erratum_reference"].split(" | ")
    for i, (r, x) in enumerate(zip(rows, inventory)):
        assert r["article_pmid"] == audit["pmid"] == "16055613"
        assert r["source_row"] == x["source_row"] == str(246+i)
        assert r["pubmed_reference"] == x["reference"] and x["target_doi"] == DOI
        assert not x["correction_pmid"] and not x["correction_doi"]
        b, d = r["notice_pmcid"], r["notice_doi"]
        if i < 2:
            assert b in covered and b == ("PMC2080723", "PMC2111191")[i]
            assert d == BASE + ("040444corr1", "47803corr1")[i]
            assert d in audit["erratum_pmid_or_doi"] and r["disposition"] == "Online First DOI"
            assert r["notice_url"] == f"https://pmc.ncbi.nlm.nih.gov/articles/{b}/"
        else:
            assert r["disposition"] == "unresolved" and not (b or d or r["notice_url"])
    print("Verified four references, two linked notices and two unresolved items")
    return rows


def replay(rows, shard, article, candidate):
    record, = [n for n in ET.parse(shard / "targets_pubmed.xml").findall("PubmedArticle/MedlineCitation")
               if n.findtext("PMID") == "16055613"]
    refs = record.findall('CommentsCorrectionsList/CommentsCorrections[@RefType="ErratumIn"]')
    assert [(x.findtext("RefSource"), x.findtext("PMID")) for x in refs] == [
        (r["pubmed_reference"], None) for r in rows]
    meta = ET.parse(article).find(".//front/article-meta")
    assert meta.findtext('article-id[@pub-id-type="doi"]') == DOI
    links = {x.get("{http://www.w3.org/1999/xlink}href"): x.findtext('pub-id[@pub-id-type="doi"]')
             for x in meta.findall('related-article[@related-article-type="correction-forward"]')}
    log = json.loads((shard / "fetch_log.json").read_bytes())
    assert {k for k in log if k.startswith("CT-059")} == {"CT-059a", "CT-059b"}
    for r, key in zip(rows, ("CT-059a", "CT-059b")):
        raw = (shard / (key + "_err.html")).read_text()
        fields = dict(re.findall(r'<meta name="citation_([^"]+)" content="([^"]+)"', raw))
        assert fields["doi"] == links[r["notice_pmcid"]] == r["notice_doi"] == log[key]["doi"]
        assert fields["fulltext_html_url"] == r["notice_url"] and fields["title"] == "Correction"
        assert log[key]["code"] == "403" and 'href="/articles/PMC1747524/"' in raw
        body = re.search(r"<article[^>]*>(.*?)</article>", raw, re.S)[1]
        text = " ".join(html.unescape(re.sub("<[^>]*>", " ", body)).split())
        assert record.findtext("Article/ArticleTitle").rstrip(".") in text
        assert "17 June 2005" in text and "("+DOI+")" in text and "incorrect DOI ("+EARLY+")" in text
    assert log["CT-059a"]["eff_url"].endswith("040881corr1")
    hits = json.loads((shard / "crossref_issn_hits.json").read_bytes())["CT-059c"]
    assert len({d for d, title, page in hits if page == "1029-1029" and title == "Corrections"}) == 4
    c = json.loads(candidate.read_bytes())["message"]
    assert [c["DOI"], c["title"][0], c["page"]] in hits and c["DOI"] == EARLY+"corr1"
    assert (c["volume"], c["issue"]) == ("63", "11") and not c.get("relation") and not c.get("update-to")
    print("Verified reciprocal links, DOI wording, access log and ambiguous page metadata")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("shard", "article", "candidate"):
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    data = check()
    paths = (args.shard, args.article, args.candidate)
    if any(paths):
        if not all(paths):
            parser.error("Supply all three source paths")
        replay(data, *paths)
