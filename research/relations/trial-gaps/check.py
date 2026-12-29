"""Replay trial and registry membership, with optional checks against saved metadata."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import unicodedata

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
TOP = {"71", "150", "157", "172", "625", "895", "935", "974"}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def counts(rows):
    return len(rows), len({r["target"] for r in rows})


def registry(refs, articles):
    pmids = {r["target"][4:] for r in refs}
    inv = {r["NCT"]: r for r in read(R / "registries/inventory.csv")}
    expected = []
    reported = defaultdict(set)
    for r in read(R / "registries/links.csv"):
        p, n = r["paper"], r["NCT"]
        if p not in pmids:
            continue
        year = articles[p]["year"]
        start = inv[n]["start"]
        expected.append(dict(pmid=p, nct=n, source=r["source"], disposition=r["disposition"],
                             publication_year=year, study_start=start, earlier_year=str(int(year < start[:4])),
                             has_results=inv[n]["has_results"]))
        if r["disposition"] == "reported result link":
            reported[p].add(n)
    actual = list(read(HERE / "registry.csv"))
    assert Counter(tuple(x.items()) for x in expected) == Counter(tuple(x.items()) for x in actual)
    assert (len(actual), len({r["pmid"] for r in actual}), len({r["nct"] for r in actual})) == (144, 78, 125)
    assert Counter(x["disposition"] for x in actual) == {
        "background only": 108, "candidate only": 17, "reported result link": 16, "no abstract": 3}
    trial, = [x for x in actual if x["pmid"] == "21586508" and x["nct"] == "NCT00463866"]
    assert trial["disposition"] == "candidate only" and trial["source"].startswith("DERIVED#")
    earlier = [x for x in actual if x["disposition"] == "reported result link" and x["earlier_year"] == "1"]
    assert len(earlier) == 9 and len({x["pmid"] for x in earlier}) == 6
    assert sum(x["source"].startswith("RESULT#") for x in actual) == 19
    for r in refs:
        assert set(filter(None, r["result_links"].split("|"))) == reported[r["target"][4:]]
    print("Verified 144 registry associations across 78 papers")


def ledger(screen):
    refs = list(read(HERE.parent / "unkeyed/references.csv"))
    assert counts(refs) == (1029, 994)
    targets = {r["target"][4:] for r in refs}
    articles = {a["id"]: a for f in sorted((R.parent / "data/direct").glob("index-*.csv"))
                for a in read(f) if a["source"] == "MED" and a["id"] in targets}
    assert articles.keys() == targets
    registry(refs, articles)
    checked = {(r["record"], citation) for r in read(R / "clinical/correction-trials/corrections_audit.csv")
               for citation in r["erratum_reference"].split(" | ")}
    assert len(checked) == 126 and checked <= {(r["target"], r["reference"]) for r in refs}
    selected = [r for r in refs if r["trial_types"] or r["result_links"]]
    assert counts(selected) == (166, 161)
    seen = [r for r in selected if (r["target"], r["reference"]) in checked]
    assert counts(seen) == (108, 106)
    pending = [r for r in selected if r not in seen]
    assert counts(pending) == (58, 55)
    assert counts([r for r in pending if "Randomized Controlled Trial" in r["trial_types"]]) == (28, 27)
    assert counts([r for r in pending if r["priority"] == "asthma_title_trial"]) == (22, 21)
    locations = {r["record"]: r["page"] for r in read(R / "abstracts/number-overlap/coverage.csv")
                 if r["record"][4:] in targets and r["record"].startswith("MED:")}
    for a, r in zip(screen, pending, strict=True):
        p = r["target"][4:]
        assert a["pmid"] == p and a["page"] == locations[r["target"]]
        assert all(a[k] == r[k] for k in ("source_row", "trial_types", "result_links", "reference"))
        assert a["frozen_status"] == r["status"] and a["article_pmcid"] == articles[p]["pmcid"]
        if a["source_row"] in TOP:
            assert r["status"] == "no_local_match" and r["priority"] == "other_trial"
    assert {a["source_row"] for a in screen if a["role"] in
            ("asthma_treatment", "acute_or_challenge", "allocation_unclear", "dose_subgroup")} == TOP
    print("Verified 166 screened references, 108 earlier trial checks and 58 remaining")


def direct_cache(screen, path):
    wanted = {a["pmid"]: a["page"] for a in screen}
    source = {}
    for page in set(wanted.values()):
        with gzip.open(path / f"{int(page):05d}.json.gz") as f:
            for x in json.load(f):
                if x["source"] == "MED" and wanted.get(x["id"]) == page:
                    source[x["id"]] = x
    for a in screen:
        x = source[a["pmid"]]
        assert (x.get("pmcid", ""), x["isOpenAccess"], x["hasPDF"]) == (
            a["article_pmcid"], a["article_oa"], a["article_pdf"])
        types = {p for p in x["pubTypeList"]["pubType"] if re.search(r"\bclinical trial\b|randomized controlled trial", p, re.I)}
        assert types == set(filter(None, a["trial_types"].split("|")))
        link, = [c for c in x["commentCorrectionList"]["commentCorrection"]
                 if c["type"] == "Erratum in" and c["reference"] == a["reference"]]
        assert not link.get("id") and bool(link.get("note")) == bool(a["index_note"])
    assert any(c["type"] == "Comment in" and c.get("id") == "15311734" and
               "10.1111/j.1368-5031.2004.00279.x" in c["reference"]
               for c in source["14712884"]["commentCorrectionList"]["commentCorrection"])
    print("Verified the 55 source records and their 58 unkeyed citations")
    return source


def crossref(path, source):
    def norm(s):
        return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", s.lower()))

    data = {}
    for r in read(HERE / "crossref.csv"):
        raw = (path / r["file"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == r["sha256"]
        data[r["file"][3:-5]] = json.loads(raw)["message"]
    for key, n, v, i, page, dois in [
        ("0954-6111-2001", 206, "95", "9", "769", {"10.1053/rmed.2001.1183"}),
        ("1368-5031-2004", 373, "58", "7", "728", {"10.1111/j.1368-5031.2004.00277.x", "10.1111/j.1368-5031.2004.00279.x"}),
        ("1753-4666-2012", 40, "6", "4", "247", {"10.1177/1753465812453517"})]:
        m = data[key]
        assert len(m["items"]) == m["total-results"] == n
        assert {r["DOI"] for r in m["items"] if (r.get("volume"), r.get("issue"),
                r.get("page", "").split("-")[0]) == (v, i, page)} == dois
    corr, letter = data["rmed.2001.1183"], data["j.1368-5031.2004.00279.x"]
    assert corr["title"] == ["Corrigendum"] and not corr["reference-count"]
    assert letter["title"] == ["Letter"] and letter["reference"][0]["first-page"] == "852"
    assert all(not m.get("update-to") and not m.get("relation") for m in (corr, letter))
    if source:
        authors = source["11421506"]["authorList"]["author"]
        assert len(authors) == len(corr["author"]) == 7
        assert all(norm(a["lastName"]) == norm(b["family"]) and norm(a["initials"])[0] == norm(b["given"])[0]
                   for a, b in zip(authors, corr["author"]))
        assert norm(letter["reference"][0]["article-title"]) == norm(source["14712884"]["title"])
    original, notice = data["1753465811407236"], data["1753465812453517"]
    for obj, field, partner in [(notice, "update-to", original), (original, "updated-by", notice)]:
        event, = obj[field]
        assert (event["source"], event["type"], event["DOI"]) == ("publisher", "correction", partner["DOI"])
    assert "NCT00463866" in original["abstract"]
    assert notice["reference"][0]["DOI"] == original["DOI"]
    print("Verified three page searches and the reciprocal publisher correction link")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", type=Path)
    parser.add_argument("--crossref", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    records = list(read(HERE / "screen.csv"))
    ledger(records)
    metadata = direct_cache(records, args.direct) if args.direct else None
    if args.crossref:
        crossref(args.crossref, metadata)
