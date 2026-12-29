"""Verify the PMC correction crosswalk with optional retained XML."""
import argparse
import csv
import hashlib
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_manifest(cache):
    tables, xml = {}, {}
    for s in rows(HERE / "sources.csv"):
        k = s["key"]
        if k.startswith("X") and not cache:
            xml[k] = None
            continue
        path = (cache if k.startswith("X") else ROOT) / s["path"]
        assert digest(path.read_bytes()) == s["sha256"], path
        if k.startswith("X"):
            xml[k] = path
        else:
            tables[k] = rows(path)
    return tables, xml


def ledgers(tables, links):
    sources, notices, trials = defaultdict(set), defaultdict(set), {}
    for k, data in tables.items():
        if k.startswith("A"):
            for r in data:
                code = next(iter(r.values()))
                notices[r["pmcid"]].add(code)
                p = r.get("record_id") if r.get("source") == "MED" else r.get("pmid")
                sources[p].add(code)
        if k.startswith("T"):
            for r in data:
                trials[r["pmid"], r["erratum_reference"]] = r["candidate_id"]
    refs = {}
    for r in tables["R71"]:
        refs["direct", r["source_row"]] = (r["target"][4:], "ErratumIn", r["status"], digest(r["reference"].encode()))
    for scope, k in (("pm", "R72"), ("med", "R73")):
        for n, r in enumerate(tables[k], 1):
            if r["relation"] in ("ErratumFor", "ErratumIn"):
                h = r["ref_sha256"] if scope == "pm" else digest(r["reference"].encode())
                refs[scope, str(n)] = (r.get("source_pmid") or r["pmid"], r["relation"], "", h)
    assert Counter(k[0] for k in refs) == {"direct": 1029, "pm": 1197, "med": 53}
    assert len({r[0] for r in refs.values()}) == 2212
    for a in links:
        p, ref, n = a["source_pmid"], a["reference"], a["notice_pmcid"]
        assert refs[a["inventory"], a["row"]] == (p, a["relation"], a["direct_status"], digest(ref.encode()))
        assert a["notice_ledger_ids"] == "|".join(sorted(notices[n]))
        assert a["source_ledger_ids"] == "|".join(sorted(sources[p]))
        assert a["trial_audit_id"] == trials.get((p, ref), "")
        assert a["partner_pmcid"] == (n if a["relation"] == "ErratumIn" else "")
        assert bool(int(a["doi_in_reference"])) == bool(a["partner_doi"] and a["partner_doi"] in ref.lower())
    assert len(links) == len({(a["inventory"], a["row"]) for a in links}) == 114
    assert Counter(a["inventory"] for a in links) == {"direct": 63, "pm": 36, "med": 15}
    assert len({a["source_pmid"] for a in links}) == 108 and len({a["notice_pmcid"] for a in links}) == 111
    assert sum(bool(a["notice_ledger_ids"]) for a in links) == 103
    assert sum(bool(a["trial_audit_id"]) for a in links) == 8
    print("Verified 114 of 2,279 references against the frozen ledgers")


def norm(s):
    return re.sub("[^a-z0-9]", "", s.lower())


def locator(ref, m, journal, years):
    pattern = (r"(.*?)\s*((?:19|20)\d\d)[^;]*;\s*(\d+)(?:\s*\(([^)]*)\))?\s*"
               r"(?::\s*([A-Za-z0-9]+)(?:[-–][A-Za-z0-9]+)?\.?|\. doi:\s*(10\..+))")
    hit = re.fullmatch(pattern, ref)
    assert hit and norm(hit[1]) == norm(journal) and hit[2] in years
    assert hit[3] == m.findtext("volume")
    assert not hit[4] or norm(hit[4]) == norm(m.findtext("issue"))
    page = m.findtext("fpage") or m.findtext("elocation-id")
    assert (hit[5] or hit[6]).lower() == page.lower()


def partner(a, article, direction):
    m = article.find("front/article-meta")
    p, ref, n = a["source_pmid"], a["reference"], a["notice_pmcid"]
    for link in m.findall(f'related-article[@related-article-type="{direction}"]'):
        if direction == "correction-forward":
            if m.findtext('article-id[@pub-id-type="pmid"]') != p or link.findtext('pub-id[@pub-id-type="pmcid"]') != n:
                continue
            assert a["relation"] == "ErratumIn"
            locator(ref, link, link.get("journal-id"), [link.findtext("date/year")])
            eloc = link.findtext("elocation-id", "")
            return link.findtext('pub-id[@pub-id-type="doi"]') or (eloc if eloc.startswith("10.") else "")
        if m.findtext('article-id[@pub-id-type="pmcid"]') != n:
            continue
        assert article.get("article-type") == "correction"
        if a["relation"] == "ErratumIn":
            if link.findtext('pub-id[@pub-id-type="pmid"]') != p:
                continue
            journal = article.findtext('front/journal-meta/journal-id[@journal-id-type="nlm-ta"]')
            locator(ref, m, journal, [x.text for x in m.findall("pub-date/year")])
            return m.findtext('article-id[@pub-id-type="doi"]', "")
        doi = link.findtext('pub-id[@pub-id-type="doi"]', "").lower()
        if m.findtext('article-id[@pub-id-type="pmid"]') == p and ref.lower() == "doi: " + doi:
            return doi


def check_links(xml, links, replay):
    counts = Counter()
    used = set()
    for a in links:
        tags = [t for t in ("correction_forward", "corrected_article") if a[t]]
        counts[tuple(tags)] += 1
        dois = set()
        for tag in tags:
            used.add(a[tag])
            if replay:
                root = ET.parse(xml[a[tag]])
                values = [partner(a, x, tag.replace("_", "-")) for x in root.iter("article")]
                doi, = (v for v in values if v is not None)
                if doi:
                    dois.add(doi.lower())
        if replay:
            assert dois == {a["partner_doi"]} - {""}
    assert used == set(xml) and len(xml) == 58
    assert counts == {("correction_forward",): 11, ("corrected_article",): 90,
                      ("correction_forward", "corrected_article"): 13}
    if replay:
        print("Verified both roles, locators and partner identifiers against 58 retained XML files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Root containing the research tree with archived XML")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    records = rows(HERE / "links.csv")
    public, retained = load_manifest(args.cache)
    ledgers(public, records)
    check_links(retained, records, args.cache)
