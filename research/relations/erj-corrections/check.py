"""Reconcile four ERJ correction references without network access."""
import argparse
import csv
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parents[1] / "clinical/correction-trials"


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, strict=True))


def normalized(value):
    return re.sub("[^a-z0-9]", "", value.lower())


LATER = {
    "CT-064": ("60028305", "38", "2", "491-491", [2011, 8], "2005; 26: 819–828"),
    "CT-072": ("60095906", "32", "3", "822.1-822", [2008, 9], "2007; 29: 682–689"),
}


def check():
    cases = []
    rows = read(HERE / "notices.csv")
    assert [r["source_row"] for r in rows] == ["268", "269", "333", "334"]
    assert [r["publisher_response"] for r in rows] == ["403 retained"] + ["403 reported only"] * 3
    refs = read(HERE.parent / "unkeyed/references.csv")
    audit = read(AUDIT / "corrections_audit.csv")
    for i, ct, k in [(2, "CT-064", "16264042"), (3, "CT-072", "17107988")]:
        trial, = [r for r in audit if r["candidate_id"] == ct]
        prior, = [r for r in read(AUDIT / f"shard{i}_audit.csv") if r["candidate_id"] == ct]
        assert all(trial[key] == value for key, value in prior.items())
        assert trial["pmid"] == k and trial["material_category"] == "access_limited_content_unverified"
        assert trial["clinical_impact_priority"] == "unverified"
        notes = (AUDIT / f"shard{i}_notes.md").read_text()
        if i == 2:
            assert trial["access_status"] == "publisher_http_403_cloudflare_both_notices"
            assert any(ct in line and "public search index" in line for line in notes.splitlines())
        else:
            assert "HTTP 403 for both" in trial["original_vs_corrected_summary"]
            assert "ERJ HTTP 403 (both errata)" in notes and "Unverified Search-Index Lead" in notes
        pair = [r for r in rows if r["candidate_id"] == ct]
        old = [r for r in refs if r["target"] == "MED:"+k]
        assert len(pair) == len(old) == 2
        assert [r["candidate_notice_doi"] for r in pair] == [
            trial["erratum_pmid_or_doi"], "10.1183/09031936." + LATER[ct][0]]
        assert [r["pubmed_reference"] for r in pair] == trial["erratum_reference"].split(" | ")
        for r, x in zip(pair, old):
            assert r["source_row"] == x["source_row"] and r["pubmed_reference"] == x["reference"]
            assert r["trial_pmid"] == k and r["notice_content"] == "unverified"
            assert x["target_doi"] == trial["doi"] and not x["correction_pmid"] and not x["correction_doi"]
        cases.append((i, trial))
    print("Verified four references and both unverified classifications")
    return cases


def replay(folder, group):
    for i, trial in group:
        shard = folder / f"shard{i}"
        article, = [a for a in ET.parse(shard / "targets_pubmed.xml").findall("PubmedArticle")
                    if a.findtext("MedlineCitation/PMID") == trial["pmid"]]
        assert article.findtext('PubmedData/ArticleIdList/ArticleId[@IdType="doi"]') == trial["doi"]
        c = article.find("MedlineCitation")
        title = normalized(c.findtext("Article/ArticleTitle"))
        assert title == normalized(trial["title"])
        rel = c.findall('CommentsCorrectionsList/CommentsCorrections[@RefType="ErratumIn"]')
        citations = trial["erratum_reference"].split(" | ")
        assert [v.findtext("RefSource") for v in rel] == citations and all(v.find("PMID") is None for v in rel)
        doi = trial["erratum_pmid_or_doi"]
        if i == 2:
            hits = json.loads((shard / "crossref_issn_hits.json").read_bytes())
            assert len(hits["CT-064a"]) == 2 and all(v[2].startswith("1191") for v in hits["CT-064a"])
            hit, = [v for v in hits["CT-064a"] if title.startswith(normalized(v[1]))]
            assert hit[0] == doi and hit[2] == "1191.2-1191-a" and len(hit[1]) >= 80
            assert "429" in hits["CT-064b"][0][1]
            log = json.loads((shard / "fetch_log.json").read_bytes())
            assert {k for k in log if k.startswith("CT-064")} == {"CT-064a"}
            entry = log["CT-064a"]
            assert entry["doi"] == doi and entry["eff_url"].endswith(doi) and entry["code"] == "403"
            page = (shard / "pages/CT-064a.html").read_bytes()
            assert len(page) == int(entry["size"]) == 5233 and b"Just a moment" in page
        else:
            ep = json.loads((shard / "epmc_pm_discovery.json").read_bytes())["CT-072"]
            assert [x["reference"] for x in ep["epmc_cc"]] == citations and not ep["epmc_erratum_hits"]
            hit = json.loads((shard / "openalex_errata.json").read_bytes())["CT-072a"]
            assert hit["doi"] == doi and hit["id"].endswith("/W4236566740")
            assert normalized(hit["title"]).startswith(title) and "682–689" in hit["title"]
            assert not hit["abstract"]
            assert hit["pub_date"] == "2007-05-31" and hit["is_oa"] and "/29/6/1286.2." in hit["pdf_url"]
            assert not json.loads((shard / "openalex_remaining.json").read_bytes())["CT-072"]["hits"]
    print("Verified PubMed references, metadata locators and the saved CT-064 response")


def crossref(folder, group):
    for _, trial in group:
        suffix, volume, issue, page, date, original = LATER[trial["candidate_id"]]
        record = json.loads((folder / (suffix + ".json")).read_bytes())["message"]
        assert record["DOI"] == "10.1183/09031936." + suffix
        assert record["container-title"] == ["European Respiratory Journal"]
        assert (record["volume"], record["issue"], record["page"]) == (volume, issue, page)
        assert record["published-print"]["date-parts"][0] == date
        title = re.sub(r"<[^>]+>", "", record["title"][0])
        assert normalized(title).startswith(normalized(trial["title"])) and original in title
        assert not any(record.get(key) for key in ("abstract", "relation", "update-to"))
    print("Verified both later DOI records against the trial citations")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--crossref", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    group = check()
    if args.cache:
        replay(args.cache, group)
    if args.crossref:
        crossref(args.crossref, group)
