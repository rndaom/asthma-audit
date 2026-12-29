"""Check notice roles, historical counts and optional retained evidence."""
import argparse
from collections import Counter
import csv
import hashlib
import html
from pathlib import Path
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
N = HERE.parent


def rows(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def one(path, value):
    r, = (r for r in rows(N / path) if next(iter(r.values())) == value)
    return r


def extension():
    records = rows(N / "extension/extension_dispositions.csv")
    entry, = (r for r in records if r["ext_id"] == "EXTB1-020")
    old = one("extension/ext_broad_part1_audit.csv", "EXTB1-020")
    assert all(entry[k] == old[k] for k in old)
    assert (entry["record_id"], entry["pmcid"], entry["audit_slice"]) == ("33464280", "PMC7816113", "broad_p1")
    assert entry["asthma_relevance"] == "non_asthma_broad_hit"
    false, unknown = "false_positive_notice_flag", "unknown_or_access_limited"
    genuine, duplicate = "genuine_previously_missed_action", "linked_or_duplicate_of_covered"
    assert entry["disposition_group"] == false and entry["notice_subtype"] == "not_a_notice"
    prior = {r["ext_id"] for r in rows(N / "extension/extension_genuine_missed.csv")}
    for delta in (0, 1):
        if delta:
            entry.update(disposition_group=unknown, notice_subtype="unknown_erratum_or_notice")
        counts = Counter(r["disposition_group"] for r in records)
        assert counts == {false: 56-delta, unknown: 56+delta, genuine: 164, duplicate: 1}
        part = Counter(r["disposition_group"] for r in records if r["audit_slice"] == "broad_p1")
        assert part == {false: 4-delta, unknown: 8+delta, genuine: 55}
        sub = Counter(r["notice_subtype"] for r in records)
        assert (sub["not_a_notice"], sub["unknown_erratum_or_notice"]) == (54-delta, 67+delta)
        assert {r["ext_id"] for r in records if r["disposition_group"] == genuine} == prior
    print("Verified the single role amendment within 277 records")


def ledger():
    links = rows(N.parent / "relations/pmc-crosswalk/links.csv")
    trials = {"CT-002": ("1547419", "PMC1881921", "EXTND-032"),
              "CT-037": ("10731173", "PMC56373", "EXTD-074"),
              "CT-054": ("15373934", "PMC1884626", "B400-P4-019")}
    for code, (pmid, notice, old) in trials.items():
        r = one("../clinical/correction-trials/corrections_audit.csv", code)
        link, = (a for a in links if a["trial_audit_id"] == code)
        assert r["pmid"] == pmid == link["source_pmid"]
        assert link["notice_pmcid"] == notice and link["notice_ledger_ids"] == old
        assert r["erratum_reference"] == link["reference"]
        assert r["material_category"].startswith("access_limited") == (code == "CT-002")
    hist = one("historical/historical_recovery.csv", "HIST-S2-04")
    assert hist["pmcid"] == "PMC1881921" and hist["recovery_status"] == "recovered_full_text_verified"
    assert "transposed" in hist["concise_correction_summary"]
    for path, code in (("extension/extension_dispositions.csv", "EXTD-074"),
                       ("broad-0400/broad_0400_dispositions.csv", "B400-P4-019")):
        assert one(path, code)["notice_subtype"] == "unknown_erratum_or_notice"
    targets = {}
    for code, pmid, n in (("EXTB1-020", "33464280", 1), ("RECON-B2-111", "42703602", 4)):
        ds = {r["partner_doi"] for r in links if r["notice_ledger_ids"] == code
              and r["source_pmid"] == pmid and r["relation"] == "ErratumFor"}
        assert len(ds) == n
        targets[pmid] = ds
    assert targets["33464280"] == {"10.1001/jamainternmed.2019.0254"}
    r = one("reconciliation/reconciliation_master.csv", "RECON-B2-111")
    assert r["target_or_related_doi"] in targets["42703602"] and r["notice_subtype"] == "substantive_erratum"
    assert all(d in r["evidence_summary"] for d in targets["42703602"])
    print("Verified the three trial references and both notice target sets")
    return targets


def evidence(cache, targets):
    files = []
    for r in rows(HERE / "sources.csv"):
        raw = (cache / r["path"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == r["sha256"], r["path"]
        files.append(raw)
    for (pub, pmc), (pmid, ds) in zip((files[:2], files[2:4]), targets.items()):
        citation = ET.fromstring(pub).find(f".//MedlineCitation[PMID='{pmid}']")
        refs = citation.findall('CommentsCorrectionsList/CommentsCorrections[@RefType="ErratumFor"]')
        assert {r.findtext("RefSource").removeprefix("doi: ") for r in refs} == ds
        a, = (a for a in ET.fromstring(pmc).iter("article")
              if a.findtext('front/article-meta/article-id[@pub-id-type="pmid"]') == pmid)
        assert a.get("article-type") == "correction" and a.find("body") is None
        meta = a.find("front/article-meta")
        back = meta.findall('related-article[@related-article-type="corrected-article"]')
        assert {r.findtext('pub-id[@pub-id-type="doi"]') for r in back} == ds
        if pmid == "33464280":
            assert citation.findtext("Article/PublicationTypeList/PublicationType") == "Journal Article"
            assert "Quiz Answer Option" in meta.findtext("title-group/article-title")
        else:
            assert "Declaration of Competing Interest" in meta.findtext("title-group/article-title")
            abstract = citation.findtext("Article/Abstract/AbstractText")
            assert all(d in abstract for d in ds)
    image, bmj, pmc = files[4:]
    assert image.startswith(b"\x89PNG")
    text = " ".join(bmj.decode().lower().split())
    assert all(v in text for v in ("error bars", "caption to figure 1", "graphs in the figure are correct", "endocrinology"))
    text = " ".join(html.unescape(re.sub("<[^>]*>", " ", pmc.decode())).lower().split())
    assert all(v in text for v in ("pmc1884626", "table 1", "dose unit", "table 2", "not have been in bold", "reference 10"))
    print("Verified retained XML, text markers and the page image checksum")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Root containing the archived research tree")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    extension()
    links = ledger()
    if args.cache:
        evidence(args.cache, links)
