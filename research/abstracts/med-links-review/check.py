"""Check notice roles against frozen ledgers and optionally replay retained source fields."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
AB = HERE.parent
N = AB.parent / "notices"
EOC = "ExpressionOfConcernIn"
REP = "RetractedandRepublishedFrom"
RET = "RetractionIn"
ERR = "ErratumIn"
BACK = {EOC: ("ExpressionOfConcernFor", "Expression of Concern"),
        RET: ("RetractionOf", "Retraction Notice"), ERR: ("ErratumFor", "Published Erratum")}
TYPES = {t.lower(): t for t in (*BACK, REP)}


def read(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f, strict=True)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def url(k):
    return f"https://pubmed.ncbi.nlm.nih.gov/{k}/" if k else ""


def previous():
    paths = ["master_notices_audit.csv", "reconciliation/reconciliation_master.csv",
             "extension/extension_dispositions.csv", "extension-next/extension_next_dispositions.csv"]
    paths.extend(f"broad-{i:04d}/broad_{i:04d}_dispositions.csv" for i in (250, 300, 400, 500, 600, 700))
    for path in paths:
        for r in read(N / path):
            if r.get("source", "MED") != "MED":
                continue
            k = r.get("record_id", r.get("pmid"))
            related = r.get("target_or_related_id", r.get("linked_notice_or_target_id", ""))
            doi = r.get("target_or_related_doi", r.get("linked_notice_or_target_doi", ""))
            yield k, next(iter(r.values())), related.split(":")[-1], doi, r


def ledger():
    assert digest((HERE / "fields.csv").read_bytes()) == (
        "68b42e06136757c33083fcc9b3768bb322718fc3c1bc9add87ab9a300aa3655b")
    assert digest((HERE / "priority.csv").read_bytes()) == (
        "8b3b152ed8d169dbc20b6c13c86fe966ec7a847fbf83da6cf0f9839265ab33d7")
    links = defaultdict(lambda: defaultdict(set))
    for x in read(AB / "med-links/links.csv"):
        links[x["pmid"]][x["relation"]].add(x["other_pmid"])
    old, ids = {}, defaultdict(set)
    for k, row, b, doi, r in previous():
        ids[k, b].add(row)
        if k in links and RET in links[k]:
            assert k not in old
            old[k] = row, b, doi, r
    assert set(old) == {k for k in links if RET in links[k]} and len(old) == 686
    assert sum(len(links[k][RET]) for k in old) == 688
    rw = {(r["original_pmid"], r["notice_pmid"]): r["rw_id"] for r in
          read(AB.parent / "discovery/withdrawn/complete/matches.csv") if r["event"] == "Expression of concern"}
    focus = list(read(HERE / "priority.csv"))
    indexed = {(k, t, b) for k, rel in links.items() for t in (EOC, REP) for b in rel.get(t, ())}
    assert len(indexed) == len(focus) == 38
    checks, partners = {}, set()
    for r in focus:
        k, t, b = r["pmid"], r["relation"], r["partner_pmid"]
        indexed.remove((k, t, b))
        assert r["source_url"] == url(k) and r["partner_url"] == url(b)
        assert r["withdrawal_match"] == rw.get(("MED:"+k, "MED:"+b), "")
        assert set(filter(None, r["prior_rows"].split("|"))) == ids[k, b] | ids[b, k]
        assert r["retraction_in"] == "|".join(sorted(links[k].get(RET, ())))
        checks[k, t, b] = r["reference_doi"], r["evidence"]
        if r["evidence"] == "reciprocal":
            partners.add(b)
    assert Counter((r["relation"], r["evidence"]) for r in focus) == {
        (EOC, "reciprocal"): 16, (EOC, "source only"): 20, (REP, "roles unresolved"): 2}
    assert len(partners) == 15
    concerns = [r for r in focus if r["relation"] == EOC]
    assert sum(bool(r["withdrawal_match"]) for r in concerns) == 25
    assert sum(bool(r["prior_rows"] or r["withdrawal_match"]) for r in concerns) == 28
    assert sum(bool(r["retraction_in"]) for r in concerns) == 25

    fields = list(read(HERE / "fields.csv"))
    special = {k for k, (_, b, d, _) in old.items()
               if not b or b not in links[k][RET] or (d and not d.startswith("10."))}
    assert len(special) == len(fields) == 45
    assert sum(bool(b) and b in links[k][RET] for k, (_, b, _, _) in old.items()) == 642
    blank_refs = {r["pmid"]: r["reference"] for r in read(AB / "med-links/unkeyed.csv")
                  if r["relation"] == RET}
    unnamed = set()
    for x in fields:
        k, t, z = x["pmid"], x["interpretation"], x["retraction_pmid"]
        special.remove(k)
        row, b, d, prior = old[k]
        assert (row, b, d) == (x["prior_row"], x["related_id_pmid"], x["related_doi_field"])
        assert (x["source_url"], x["related_url"], x["retraction_url"]) == (url(k), url(b), url(z))
        assert links[k][RET] - {""} == ({z} if z else set())
        s = prior.get("concise_summary", "")
        if t in (ERR, EOC):
            assert b in links[k][t] and b != z and d.startswith("10.")
            if b in s and "notice" in s.lower():
                unnamed.add(row)
            checks[k, t, b] = d, x["related_evidence"]
        elif k in blank_refs:
            assert not b and not x["retraction_reference_doi"]
            if z:
                assert k == "26339438" and z == "29874330" and "9(2):2753" in blank_refs[k]
            else:
                assert blank_refs[k].lower() == prior["doi"].lower()
            continue
        else:
            assert d.startswith("pmc") or d == z
            if not b:
                assert "MED:"+z in s and "MED:"+z in prior["evidence_locator"]
        checks[k, RET, z] = x["retraction_reference_doi"], x["retraction_evidence"]
    assert unnamed == {"B300-P2-048", "B300-P2-067", "B400-P2-007", "B400-P2-019",
                       "B400-P2-030", "B400-P2-032", "B400-P2-049"}
    assert Counter(x["interpretation"] for x in fields) == {
        EOC: 11, ERR: 10, "retraction PMCID": 15, "retraction PMID": 1, "companion PMCID": 1,
        "correction-forward PMCID": 1, "source DOI only": 5, "same page with and without PMID": 1}
    for t, n in ((EOC, 8), (ERR, 8)):
        assert sum(x["interpretation"] == t and x["related_evidence"] == "reciprocal" for x in fields) == n
    assert sum(x["interpretation"] in (EOC, ERR) and x["retraction_evidence"] == "reciprocal"
               for x in fields) == 17
    print("Verified 38 priority links, 686 source records, 45 distinctions and 7 summaries")
    return checks, fields


def replay(args, checks, fields):
    def stop():
        if args.stop and args.stop.exists():
            raise SystemExit("Stopped")

    refs, reverse, pmcs = defaultdict(set), set(), {}
    checks["24614103", ERR, "29608144"] = "10.1172/JCI120531", "reciprocal"
    checks["30419103", RET, "31593277"] = "10.1001/jama.2019.11954", "reciprocal"
    copies = {"30de80c9e64bf2d090050f2481edce66db844d2da5bd2d775704e5ebab631550",
              "1b748e80da5de07864d134ee2c7238066af39f3a4daf4ada147e92d25fe62170"}
    expected = Counter(r["sha256"] for r in read(AB / "broad-number-overlap/sources.csv")
                       if r["kind"] == "pubmed" or r["sha256"] in copies)
    assert sum(expected.values()) == 392
    fronts = {}
    for r in read(args.manifest):
        if r["kind"] != "pubmed" and r["sha256"] not in copies:
            continue
        stop()
        raw = Path(r["file"]).read_bytes()
        key = digest(raw)
        assert key == r["sha256"] and expected[key] and b"<!ENTITY" not in raw
        expected[key] -= 1
        if key in copies:
            for a in ET.fromstring(raw).findall("article/front/article-meta"):
                k = a.findtext('article-id[@pub-id-type="pmid"]')
                for z in a.findall("related-article"):
                    if z.get("ext-link-type") == "pmc":
                        fronts[k, z.get("{http://www.w3.org/1999/xlink}href").lower()] = z.get("related-article-type")
            continue
        for a in ET.fromstring(raw).findall("PubmedArticle"):
            c = a.find("MedlineCitation")
            k = c.findtext("PMID")
            for x in c.findall("CommentsCorrectionsList/CommentsCorrections"):
                t, b = x.get("RefType"), x.findtext("PMID") or ""
                if (k, t, b) in checks:
                    refs[k, t, b].add(x.findtext("RefSource") or "")
                for label, (back, pt) in BACK.items():
                    if t == back and (b, label, k) in checks:
                        assert pt in {v.text for v in c.findall("Article/PublicationTypeList/PublicationType")}
                        reverse.add((b, label, k))
                        pmcs[k] = a.findtext('PubmedData/ArticleIdList/ArticleId[@IdType="pmc"]', "").lower()
    assert not any(expected.values())
    for x in fields:
        k, b, v = x["pmid"], x["retraction_pmid"], x["related_doi_field"]
        if v.startswith("pmc"):
            if v != pmcs[b]:
                assert fronts[k, pmcs[b]] == "retraction-forward"
                assert x["interpretation"] == fronts[k, v] + " PMCID"
            else:
                assert x["interpretation"] == "retraction PMCID"
    pages = {int(r["page"]): r["gzip_sha256"] for r in read(AB / "broad-coverage/pages.csv")}
    for folder, indices in ((args.extra, [5, 19, 33, 38, 58, 61, 63, 65, 68, 74]), (args.trial, [8])):
        for i in indices:
            stop()
            data = (folder / f"{i:05d}.json.gz").read_bytes()
            raw = gzip.decompress(data)
            if folder == args.extra:
                assert digest(data) == pages[i]
            else:
                assert digest(raw) == "5c28fc01f590de0a869a9f0d7e3bfd03f59ba84c01932d12bab7412bf7eb5db7"
            for a in json.loads(raw):
                if a["source"] == "MED":
                    for x in a.get("commentCorrectionList", {}).get("commentCorrection", []):
                        t = TYPES.get(x["type"].lower().replace(" ", ""))
                        key = a["id"], t, x.get("id")
                        if key in checks:
                            assert x["source"] == "MED"
                            refs[key].add(x["reference"])
    for key, (doi, role) in checks.items():
        assert doi.startswith("10.") and any(v.lower().rstrip(".").endswith("doi: "+doi.lower())
                                             for v in refs[key]), key
        assert (key in reverse) == (role == "reciprocal"), key
    print("Verified source references, reverse links and the two distinct front-matter targets")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("manifest", "extra", "trial", "stop"):
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    data = ledger()
    if any((args.manifest, args.extra, args.trial)):
        if not all((args.manifest, args.extra, args.trial)):
            parser.error("Supply --manifest, --extra and --trial together")
        replay(args, *data)
