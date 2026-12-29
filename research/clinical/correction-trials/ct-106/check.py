"""Reconcile CT-106 and EXTD-071 without modifying either source ledger."""
import argparse
from collections import Counter
import csv
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
R = HERE.parents[2]
STUDIES = [("I", "NCT00651651", 6), ("II", "NCT00652002", 5),
           ("III", "NCT00702325", 7), ("IV", "NCT00419757", 8)]
ARTICLE = "10.2165/11630600-000000000-00000"
NOTICE = "10.2165/11632060-000000000-00000"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def trials():
    records = list(rows(HERE.parent / "corrections_audit.csv"))
    assert len(records) == 121
    row, = [r for r in records if r["candidate_id"] == "CT-106"]
    assert (row["pmid"], row["pmcid"], row["doi"]) == ("22329608", "PMC3586061", ARTICLE)
    assert row["erratum_pmid_or_doi"] == "PMC3677271; " + NOTICE
    assert row["dedup_status"] == "dedup_prior_notice_audit"
    assert "EXTD-071" in row["original_vs_corrected_summary"]
    link, = [r for r in rows(R / "relations/unkeyed/references.csv") if r["target"] == row["record"]]
    assert (link["target_doi"], link["correction_doi"]) == (ARTICLE, NOTICE)
    assert {r["NCT"] for r in rows(R / "registries/links.csv") if r["paper"] == row["pmid"]
            and r["DOI"] == ARTICLE} == {s[1] for s in STUDIES}
    totals = {(r["dimension"], r["category"]): int(r["total_n"])
              for r in rows(HERE.parent / "summary_counts.csv")}
    for field, old, new, before in [
        ("material_category", "numerical_outcome_or_table_error", "minor_author_affiliation_funding_or_typo", (7, 8)),
        ("clinical_impact_priority", "moderate", "non_material", (13, 7)),
    ]:
        count = Counter(r[field] for r in records)
        assert row[field] == old and (count[old], count[new]) == before
        assert (totals[field, old], totals[field, new]) == before
        row[field] = new
        count = Counter(r[field] for r in records)
        assert (count[old], count[new]) == (before[0] - 1, before[1] + 1)


def extension():
    records = {r["ext_id"]: r for r in rows(R / "notices/extension/extension_dispositions.csv")}
    assert len(records) == 277
    row = records["EXTD-071"]
    assert (row["pmcid"], row["doi"], row["target_or_related_id"]) == ("PMC3677271", NOTICE, "PMC:PMC3586061")
    assert row["journal"] == "Drugs in R&D" and row["notice_subtype"] == "substantive_erratum"
    action = "genuine_previously_missed_action"
    records["EXTB1-020"]["disposition_group"] = "unknown_or_access_limited"
    records["EXB3-061"]["notice_subtype"] = "minor_erratum"
    records["EXTB2-067"].update(disposition_group=action, notice_subtype="substantive_erratum")
    for expected, direct in [((45, 15), (6, 4)), ((44, 16), (5, 5))]:
        actions = [r for r in records.values() if r["disposition_group"] == action]
        assert len(actions) == 165
        for subset, pair in [(actions, expected), ([r for r in actions if r["asthma_relevance"] == "direct_asthma"], direct)]:
            count = Counter(r["notice_subtype"] for r in subset)
            assert (count["substantive_erratum"], count["minor_erratum"]) == pair
        row["notice_subtype"] = "minor_erratum"


def inspect(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "33c0ed4f4a2524b8e3b6b1a44569aa189c3eb0f5ec7eb269e50c10064189c8c2"
    article, = ET.fromstring(raw).findall("article")
    assert article.get("article-type") == "correction"
    assert article.findtext(".//journal-title") == "Drugs in R&D"
    assert [article.findtext(".//" + t) for t in ("volume", "issue", "fpage")] == ["12", "1", "15"]
    assert article.findtext('.//article-id[@pub-id-type="doi"]') == NOTICE
    href = "{http://www.w3.org/1999/xlink}href"
    assert article.find('.//related-article[@related-article-type="corrected-article"]').get(href) == "PMC3586061"
    target, edits, note = article.findall("body/sec")
    assert ARTICLE in target.findtext("p") and edits.findtext("title") == "Corrections Made"
    heading, *changes = edits.findall("p")
    assert heading.findtext("bold") == "In Table 1, page 3:"
    for para, ordinal, (label, nct, ref) in zip(changes, ("first", "second", "third", "fourth"), STUDIES, strict=True):
        assert para.find("ext-link").get(href) == nct
        assert "".join(para.itertext()) == f"First column, {ordinal} row: {label} ({nct}) should be followed by reference number [{ref}]."
    assert "online versions of this article have been updated" in note.findtext("p")
    print("Verified four reference instructions in PMC3677271")


def versions(folder):
    href = "{http://www.w3.org/1999/xlink}href"
    for version, xml_hash, image_hash in [
        (1, "6ea778494e48b0ce302d345d5beb46d1e7a88e96e0c466171187ecdb44cb2095",
         "a28c43a02b14ab772bf735fad6575865f3b65eaa751de9570c190d62920b98fa"),
        (2, "faefe04a7b037150f56f69a72a24c006599a8374e90ee74ddc35cedf2b8f2954",
         "2f2ecdc9e4c81ebe66ea3875eb18b125b586ef9feebd4d7685cf062899e1f4bb"),
    ]:
        stem = f"PMC3586061.{version}"
        raw = (folder / f"{stem}.xml").read_bytes()
        assert hashlib.sha256(raw).hexdigest() == xml_hash
        article = ET.fromstring(raw)
        assert article.findtext('.//article-id[@pub-id-type="pmcid-ver"]') == stem
        assert article.findtext('.//article-id[@pub-id-type="doi"]') == ARTICLE
        table = article.find('.//fig[@id="Tab1"]')
        assert table.findtext("label") == "Table I"
        image = table.find("graphic").get(href)
        assert image == "40268_2012_12010009_Tab1.jpg"
        assert hashlib.sha256((folder / f"{stem}_{image}").read_bytes()).hexdigest() == image_hash
    print("Verified two XML files and their Table I image hashes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notice", type=Path)
    parser.add_argument("--versions", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    trials()
    extension()
    print("Verified CT-106, EXTD-071, the four registrations and both count adjustments")
    if args.notice:
        inspect(args.notice)
    if args.versions:
        versions(args.versions)
