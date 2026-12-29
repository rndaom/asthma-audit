"""Verify three record roles and compute changes without editing the original ledgers."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
N = HERE.parent
AB = N.parent / "abstracts"
BATCH = N / "broad-0600"
KEY = "B600-P2-036"
UPDATE = {
    "disposition_group": "unknown_or_access_limited",
    "notice_subtype": "unknown_erratum_or_notice",
    "primary_publication_status": "published_erratum_front_only_xml",
    "access_status_detail": "xml_body_absent_pdf_unchecked_or_unavailable",
    "error_pertains_to_asthma": "unknown_unrecovered",
}


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, strict=True))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def check_counts():
    rows = read(BATCH / "broad_0600_dispositions.csv")
    part = read(BATCH / "broad_0600_part2_audit.csv")
    assert len(rows) == 150 and len(part) == 50
    old, = [r for r in rows if r["b600_id"] == KEY]
    assert old["target_or_related_doi"] == "pmc2127964" and not old["target_or_related_id"]
    assert old["asthma_relevance"] == "non_asthma_broad_hit"
    assert old["record_id"] == "9522785" and old["pmcid"] == "PMC56723"
    assert old["doi"] == "10.1136/bmj.316.7132.656p"
    assert old["title"].lower().startswith("commentary:") and old["pub_types"] == "Journal Article"
    same, = [r for r in part if r["b600_id"] == KEY]
    assert all(old[k] == v for k, v in same.items())
    counts = read(HERE / "counts.csv")
    for table, scope in [(rows, "b600"), (part, "part2")]:
        amended = [dict(r, **UPDATE) if r["b600_id"] == KEY else r for r in table]
        actual = {}
        for field in UPDATE:
            pre, post = [Counter(r[field] for r in group) for group in (table, amended)]
            for key in pre.keys() | post.keys():
                if pre[key] != post[key]:
                    actual[field, key] = pre[key], post[key]
        expected = {(r["field"], r["category"]): (int(r[scope+"_before"]), int(r[scope+"_amended"]))
                    for r in counts}
        assert len(expected) == len(counts) == 10 and expected == actual
        if scope == "part2":
            continue
        for name, size, test in [
            ("genuine_missed", 50, lambda r: r["disposition_group"] == "genuine_previously_missed_action"),
            ("substantive_errata_and_asthma", 3, lambda r:
             r["erratum_error_category"] in {"explicit_primary_endpoint_error", "dose_reporting_error",
                                             "secondary_or_other_result_error", "figure_or_display_error",
                                             "narrative_or_methods_or_discussion_error"}
             or r["error_pertains_to_asthma"].startswith("yes_")
             or r["asthma_in_outcome_definition"].startswith("yes_")),
        ]:
            frozen = read(BATCH / ("broad_0600_"+name+".csv"))
            assert len(frozen) == size and frozen == [r for r in amended if test(r)]
        hist = {r["origin_row_id"] for r in read(N / "historical-broad/historical_broad_recovery.csv")
                if r["origin_batch"] == "broad-0600"}
        assert len(hist) == 11 and hist == {r["b600_id"] for r in amended
            if r["asthma_relevance"] == "direct_asthma" and r["notice_subtype"] == "unknown_erratum_or_notice"}
    print("Verified B600 and part 2 counts, both published subsets and 11 historical entries")


def check_roles():
    rows = read(HERE / "records.csv")
    assert [r["pmid"] for r in rows] == ["12376451", "19463210", "9522785"]
    links = read(AB / "pubmed-coverage/links.csv")
    unkeyed = read(AB / "pubmed-unkeyed/references.csv")
    hashes = {}
    for r, n in zip(rows, (500, 400, 600)):
        k = r["pmid"]
        prior, = [v for v in read(N / f"broad-{n:04}/broad_{n:04}_dispositions.csv")
                  if v[f"b{n}_id"] == r["prior_row"]]
        assert prior["notice_subtype"] == r["prior_subtype"]
        assert r["archive_subtype"] == UPDATE["notice_subtype"]
        assert r["role"] == ("correction" if n == 600 else "corrected letter")
        if n == 500:
            assert prior["pmcid"] == r["notice_pmcid"] and prior["target_or_related_id"] == r["corrected_pmcid"]
            assert r["indexed_partner_pmid"] == "11991916" and r["relation"] == "CommentOn"
            assert r["corrected_pmid"] == k
        else:
            assert prior["record_id"] == k and not r["indexed_partner_pmid"]
            if n == 600:
                assert prior["pmcid"] == r["notice_pmcid"]
                assert prior["target_or_related_doi"].upper() == r["corrected_pmcid"]
                assert r["corrected_pmid"] == "9437273"
            else:
                assert r["corrected_pmid"] == k and not r["notice_pmcid"] and not r["corrected_pmcid"]
            assert r["relation"] == ("ErratumFor" if n == 600 else "ErratumIn")
            for table, field in [(links, "pmid"), (unkeyed, "source_pmid")]:
                x, = [v for v in table if v[field] == k]
                assert (x["page"], x["relation"]) == (r["pubmed_page"], r["relation"])
                assert not x.get("other_pmid")
            reference = "BMJ. 315:1565." if n == 600 else "Allergy Asthma Proc. 2009 Jul-Aug;30(4):462"
            assert x["ref_sha256"] == sha(reference.encode())
            hashes[k] = x["ref_sha256"]
    print("Verified historical classifications and both unkeyed reference hashes")
    return rows, hashes


def replay(rows, hashes, pages, notices):
    manifest = {r["page"]: r["xml_sha256"] for r in read(AB / "pubmed-coverage/pages.csv")}
    for r in rows:
        k, i = r["pmid"], r["pubmed_page"]
        raw = gzip.decompress((pages / f"{int(i):05}.xml.gz").read_bytes())
        assert sha(raw) == manifest[i] and b"<!ENTITY" not in raw
        article, = [v for v in ET.fromstring(raw).findall("PubmedArticle")
                    if v.findtext("MedlineCitation/PMID") == k]
        c = article.find("MedlineCitation")
        relation, = c.findall("CommentsCorrectionsList/CommentsCorrections")
        assert relation.get("RefType") == r["relation"]
        assert (relation.findtext("PMID") or "") == r["indexed_partner_pmid"]
        if k in hashes:
            assert sha(relation.findtext("RefSource").encode()) == hashes[k]
        if r["role"] == "corrected letter":
            assert "Letter" in {v.text for v in c.findall("Article/PublicationTypeList/PublicationType")}
        if k == "19463210":
            assert "[corrected]" in c.findtext("Article/ArticleTitle")
            assert r["corrected_pmid"] == k and not r["notice_pmcid"] and not r["corrected_pmcid"]
            continue
        source = ("broad-0500/scratch/p4/pmc_efetch.xml" if k == "12376451"
                  else "broad-0600/scratch/p2/pmc_chunk_02.xml")
        raw = (notices / source).read_bytes()
        assert b"<!ENTITY" not in raw
        a, = [v for v in ET.fromstring(raw).findall("article")
              if v.findtext('front/article-meta/article-id[@pub-id-type="pmcid"]') == r["notice_pmcid"]]
        assert a.get("article-type") == "correction" and a.find("body") is None
        m = a.find("front/article-meta")
        link, = m.findall('related-article[@related-article-type="corrected-article"]')
        assert link.get("{http://www.w3.org/1999/xlink}href") == r["corrected_pmcid"]
        for name in ("pmcid", "pmid"):
            assert link.findtext(f'pub-id[@pub-id-type="{name}"]') == r["corrected_"+name]
        if k == "9522785":
            assert m.findtext('article-id[@pub-id-type="pmid"]') == k
            doi = article.findtext('PubmedData/ArticleIdList/ArticleId[@IdType="doi"]')
            assert doi == m.findtext('article-id[@pub-id-type="doi"]') == "10.1136/bmj.316.7132.656p"
            assert c.findtext("Article/ArticleTitle").lower().startswith("commentary:")
            assert "co-proxamol" in "".join(m.find("title-group").itertext()).lower()
            assert (link.get("vol"), link.get("page")) == ("315", "1565")
    print("Verified three PubMed relationships and two corrected-article links")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=Path)
    parser.add_argument("--notices", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    if bool(args.pages) != bool(args.notices):
        parser.error("Supply both source directories")
    check_counts()
    rows, hashes = check_roles()
    if args.pages:
        replay(rows, hashes, args.pages, args.notices)
