"""Index the frozen direct reviews by article using only local, published data."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
FULL = RESEARCH / "fulltext"
BASE = "https://github.com/rndaom/asthma-audit/blob/main/research/"
TYPES = {
    "confirmed_numerical_or_table_error": "discrepancies",
    "parser_false_positive_column_or_unit_mismatch": "parser",
    "benign_explanation_weighted_or_denominator_or_rounding": "explained",
    "indeterminate_requires_raw_data_or_source": "indeterminate",
}
SCOPES = {
    "direct_asthma": "Direct asthma",
    "adjacent_respiratory_or_allergy": "Adjacent respiratory or allergy",
    "adjacent_respiratory": "Adjacent respiratory",
    "adjacent_allergy": "Adjacent allergy",
    "incidental_mention": "Incidental mention",
    "non_asthma_broad": "Non-asthma broad",
    "non_asthma": "Non-asthma",
}
IMPACT = ["yes", "unclear", "no", "none"]


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def load_reviews():
    papers = defaultdict(list)
    ids = set()
    ledger = list(read(FULL / "direct/reviewed.csv"))
    require(len(ledger) == 17 and ledger[-1]["last"] == "41432", "Unexpected review inventory")
    for i, entry in enumerate(ledger):
        folder = entry["folder"]
        require(folder == f"review-{i*2500:04d}", folder)
        rows = list(read(FULL / folder / "adjudications.csv"))
        counts = Counter(TYPES[r["verdict"]] for r in rows)
        confirmed = [r for r in rows if TYPES[r["verdict"]] == "discrepancies"]
        totals = {
            "flags": len(rows), "flagged_articles": len({r["pmcid"] for r in rows}),
            "discrepancy": counts["discrepancies"], "parser": counts["parser"],
            "explanation": counts["explained"], "unresolved": counts["indeterminate"],
            "articles_with_discrepancies": len({r["pmcid"] for r in confirmed}),
            "direct_asthma_with_discrepancies": len({r["pmcid"] for r in confirmed
                                                     if r["asthma_relevance"] == "direct_asthma"}),
        }
        require(all(int(entry[k]) == n for k, n in totals.items()), folder)
        for row in rows:
            key = row["review_id"]
            require(key not in ids and row["version"] == "1", key)
            ids.add(key)
            papers[row["pmcid"]].append(dict(row, folder=folder))
    require((len(ids), len(papers)) == (1093, 399), "Unexpected review totals")
    for pmc, rows in papers.items():
        for field in ("folder", "sha256", "doi", "year", "journal", "asthma_relevance"):
            require(len({r[field] for r in rows}) == 1, f"{pmc} inconsistent {field}")
    return papers


# Short subject labels where a title needs editorial abbreviation.
SHORT = {
    "PMC12399449": "Chronic sinusitis with nasal polyps and clinical risk prediction",
    "PMC10600848": "Online nursing and asthma management in preschool children",
    "PMC9419339": "Asthma control among adults in northwestern Ethiopia",
    "PMC9408379": "Risk factors for tuberculosis transmission in South Africa",
    "PMC7244973": "Asthma diagnosis using routine blood biomarkers",
    "PMC7383769": "Identification of a cohort with NSAID-exacerbated respiratory disease",
    "PMC4807945": "Predicting failed inhaled corticosteroid step-down in adults",
    "PMC4425915": "Microbial exposure in dust and respiratory health in the ECRHS",
}


def citation_from_xml(pmc, r):
    path = FULL / r["folder"] / "scratch/xml" / (pmc+".1.xml")
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == r["sha256"], pmc)
    meta = ET.fromstring(raw).find("./front/article-meta")
    title = " ".join("".join(meta.find("title-group/article-title").itertext()).split())
    title = SHORT.get(pmc, title)
    if len(title) > 105:
        title = title[:105].rsplit(" ", 1)[0].rstrip(".,;: –-") + "…"
    pmid = next((a.text for a in meta.findall("article-id") if a.get("pub-id-type") == "pmid"), "")
    return [pmc, pmid, title]


def citations(papers, check_xml):
    data = list(read(HERE / "citations.csv"))
    entries = {r["pmcid"]: r for r in data}
    require(entries.keys() == papers.keys() and len(data) == len(papers), "Citation mismatch")
    if check_xml:
        for pmc, r in entries.items():
            require(citation_from_xml(pmc, papers[pmc][0]) == list(r.values()), pmc)
    return entries


def analyses(papers, refs):
    follow = defaultdict(list)
    other = defaultdict(list)
    by_report = defaultdict(list)
    for row in read(HERE / "followups.csv"):
        by_report[row["report"]].append(row)
    for path, rows in by_report.items():
        report = RESEARCH / path
        require(report.is_file() and RESEARCH in report.resolve().parents, path)
        if path == "replications/direct-followup/README.md":
            targets = {r["pmcid"] for r in read(report.with_name("papers.csv"))}
        elif path == "replications/direct-citations/README.md":
            targets = {r["pmcid"] for r in read(report.with_name("sources.csv"))}
        elif path == "replications/direct-citation-access/README.md":
            targets = {r["target"] for r in read(report.with_name("access.csv"))}
        elif path.startswith("replications/direct-asthma-") and report.name == "README.md":
            targets = {r.get("pmcid", r.get("source_id", "")).split(".")[0]
                       for r in read(report.with_name("table_checks.csv"))}
        elif path == "replications/rounding-followup/README.md":
            targets = {r["pmcid"] for r in read(report.with_name("dispositions.csv"))}
        else:
            targets = None
            content = report.read_text(encoding="utf-8").lower()
        for row in rows:
            pmc = row["pmcid"]
            target = {"replication_reports": follow, "related_analyses": other}[row["kind"]]
            require(pmc in papers and path not in follow[pmc] + other[pmc], path+" "+pmc)
            if targets is None:
                ids = [pmc, refs[pmc]["pmid"], papers[pmc][0]["doi"]]
                require(any(v and v.lower() in content for v in ids), path+" "+pmc)
            else:
                require(pmc in targets, path+" "+pmc)
            target[pmc].append(path)
    return follow, other


def publication_notes(refs):
    med = {"MED:"+r["pmid"]: pmc for pmc, r in refs.items() if r["pmid"]}
    notes = {}
    for link in read(RESEARCH / "supplements/journal-links.csv"):
        if link["record"] in med and link["relationship"] in ("Retraction in", "Erratum in"):
            pmc = med[link["record"]]
            require(pmc not in notes and link["other"].startswith("MED:"), pmc)
            label = "Retracted" if link["relationship"] == "Retraction in" else "Correction"
            notes[pmc] = (label, f"https://pubmed.ncbi.nlm.nih.gov/{link['other'][4:]}/")
    retracted = {r["pmcid"]: r["linked_notice_or_target_id"][4:]
                 for r in read(RESEARCH / "notices/master_notices_audit.csv")
                 if r["index_status"] == "Retracted publication" and r["pmcid"] in refs}
    require(retracted == {k: url.split("/")[-2] for k, (label, url) in notes.items()
                          if label == "Retracted"}, "Retraction links differ")
    # The extension records the erratum by PMCID rather than PMID.
    erratum, = (r for r in read(RESEARCH / "notices/extension/ext_direct_audit.csv")
                if r["ext_id"] == "EXTD-069")
    require(erratum["pmcid"] == "PMC3388664" and erratum["target_or_related_id"] == "PMC:PMC3219397",
            "Check EXTD-069")
    notes["PMC3219397"] = ("Correction", "https://pmc.ncbi.nlm.nih.gov/articles/PMC3388664/")
    versions = {}
    for row in read(FULL / "direct-versions/v1_vs_v2_diffs.csv"):
        pmc = row["pmcid"]
        if pmc in refs:
            label = {"persisted_unchanged": "Flag retained", "later_version_unavailable": "Skipped"}[row["diff_category"]]
            require(row["later_version"] == "2" and versions.setdefault(pmc, label) == label, pmc)
    return notes, versions


def effect(row):
    value = row["affects_conclusion"].split("_")[0]
    require(value in {"yes", "no", "possible", "unclear"}, row["review_id"])
    return value


def group(papers, refs):
    follow, other = analyses(papers, refs)
    notices, versions = publication_notes(refs)
    records = []
    for pmc, flags in papers.items():
        r = flags[0]
        counts = Counter(TYPES[v["verdict"]] for v in flags)
        impacts = Counter(effect(v) for v in flags if TYPES[v["verdict"]] == "discrepancies")
        impact = next((x for x in IMPACT if impacts[x] or x == "unclear" and impacts["possible"]), "none")
        scope = r["asthma_relevance"]
        notes, url = notices.get(pmc, ("", ""))
        reports = sorted(set(follow[pmc]))
        related = sorted(set(other[pmc]))
        links = reports + related
        gaps = ""
        if scope == "direct_asthma" and not links:
            if impact in ("yes", "unclear") or counts["discrepancies"] >= 3:
                gaps = "priority"
            elif counts["discrepancies"] == 2:
                gaps = "two discrepancies"
            elif counts["discrepancies"] == 1:
                gaps = "single discrepancy"
        review = f"fulltext/{r['folder']}/adjudications.csv"
        records.append({
            "pmcid": pmc, "year": r["year"], "article_label": refs[pmc]["article_label"],
            "scope": scope, "flags": len(flags), **{k: counts[k] for k in TYPES.values()},
            "discrepancy_impact": impact,
            **{"discrepancy_"+k: impacts[k] for k in ("yes", "possible", "unclear", "no")},
            "indeterminate_unclear": sum(TYPES[v["verdict"]] == "indeterminate" and
                                         effect(v) in ("possible", "unclear") for v in flags),
            "followup_gap": gaps, "notice": notes, "notice_link": url,
            "version_2": versions.get(pmc, ""),
            "review_ids": " ".join(v["review_id"] for v in flags), "review": BASE+review,
            "replication_reports": " ".join(BASE+p for p in reports),
            "related_analyses": " ".join(BASE+p for p in related),
            "journal": r["journal"], "doi": r["doi"], "pmid": refs[pmc]["pmid"],
            "source_v1": r["source_xml_url"],
        })
    return sorted(records, key=lambda r: (list(SCOPES).index(r["scope"]),
                  IMPACT.index(r["discrepancy_impact"]), -r["discrepancies"],
                  -r["indeterminate"], -int(r["year"]), r["pmcid"]))


def csv_text(records):
    out = StringIO()
    w = csv.DictWriter(out, fieldnames=list(records[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(records)
    return out.getvalue()


def report_links(urls):
    links = []
    for url in urls.split():
        path = Path(url.removeprefix(BASE))
        label = path.parent.name if path.stem in ("README", "report") else path.stem
        links.append(f"[{label.replace('_', ' ')}](../../{path})")
    return ", ".join(links)


def markdown(records):
    lines = ["# Flagged papers by scope", "",
             "[How to read this index](README.md) · [All fields as CSV](papers.csv)", "",
             "Counts run in this order **discrepancies / parser errors / explained / indeterminate**. "
             "Impact summarizes discrepancy rows only. A dash means there was no discrepancy row. "
             "Open the review and search the PMCID for all individual decisions.", ""]
    for scope, label in SCOPES.items():
        lines.append(f"- [{label}](#{label.lower().replace(' ', '-')})")
    for scope, label in SCOPES.items():
        lines.extend(["", f"## {label}", "",
                      "| Paper | Counts | Impact | Frozen review | Further checks | Notices and versions |",
                      "|---|---|---|---|---|---|"])
        for r in records:
            if r["scope"] != scope:
                continue
            pmc = r["pmcid"]
            title = re.sub(r"([|*\[\]_])", r"\\\1", r["article_label"])
            paper = f"[{pmc}](https://pmc.ncbi.nlm.nih.gov/articles/{pmc}/) ({r['year']}) {title}"
            counts = " / ".join(str(r[c]) for c in TYPES.values())
            impact = r["discrepancy_impact"]
            if impact == "none":
                impact = "—"
            if r["discrepancy_possible"]:
                impact += " (possible)"
            if r["indeterminate_unclear"]:
                impact += " (unclear on indeterminate rows)"
            raw = r["review"].removeprefix(BASE)
            review = f"[{r['review_ids'].split()[0]}](../../{raw})"
            if r["flags"] > 1:
                review += f" + {r['flags']-1}"
            links = report_links(r["replication_reports"])
            if r["related_analyses"]:
                links += (" · " if links else "")+"Related "+report_links(r["related_analyses"])
            info = []
            if r["notice"]:
                info.append(f"[{r['notice']}]({r['notice_link']})")
            if r["version_2"]:
                info.append(f"[v2 {r['version_2'].lower()}](../../fulltext/direct-versions/README.md)")
            lines.append(f"| {paper} | {counts} | {impact} | {review} | {links} | {', '.join(info)} |")
    return "\n".join(lines)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Refresh papers.csv and papers.md")
    parser.add_argument("--check-xml", action="store_true", help="Verify citation labels against cached v1 XML")
    args = parser.parse_args()
    papers = load_reviews()
    records = group(papers, citations(papers, args.check_xml))
    for name, text in [("papers.csv", csv_text(records)), ("papers.md", markdown(records))]:
        path = HERE / name
        if args.write:
            path.write_bytes(text.encode())
        require(path.read_bytes() == text.encode(), f"Out of date {name}")
    for scope in ("all", "direct_asthma"):
        subset = [r for r in records if scope == "all" or r["scope"] == scope]
        print(scope, len(subset), "papers", sum(r["flags"] for r in subset), "flags")
        print("Discrepancy impact", dict(Counter(r["discrepancy_impact"] for r in subset)))
        print("With follow-up", sum(bool(r["replication_reports"] or r["related_analyses"]) for r in subset))
    print("Direct follow-up gaps", dict(Counter(r["followup_gap"] for r in records if r["followup_gap"])))


if __name__ == "__main__":
    main()
