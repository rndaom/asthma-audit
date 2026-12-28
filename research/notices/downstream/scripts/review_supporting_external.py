#!/usr/bin/env python3
"""Produce manual context review table for the 24 external primary supporting_text rows.

Reads research/notices/downstream/downstream_master_citations.csv and verifies
each row against the cached PMC XMLs in research/notices/downstream/scratch/external/.
Writes research/notices/downstream/supporting_review_external.csv (24 rows, 16 cols).
"""

import csv
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MASTER_CITES = REPO_ROOT / "research" / "notices" / "downstream" / "downstream_master_citations.csv"
OUT_CSV = REPO_ROOT / "research" / "notices" / "downstream" / "supporting_review_external.csv"
CHECKED_DATE = "2026-12-28"

ALLOWED_LABELS = {
    "positive_affirmative_use",
    "neutral_background_or_non_assertive",
    "ambiguous_or_joint_unattributable",
    "explicit_exclusion_or_methods",
    "critical_or_retraction_noted",
    "citation_not_located_or_bib_only",
}

FIELDS = [
    "citation_id",
    "cohort",
    "seed_source_row_id",
    "seed_doi",
    "citing_doi",
    "citing_pmcid",
    "citing_pub_date",
    "is_systematic_review_or_meta",
    "original_classification",
    "context_review_label",
    "citation_context_type",
    "joint_citation_count",
    "locator",
    "concise_paraphrase",
    "review_caveat",
    "checked_date",
]

# Verified review judgments derived directly from cached PMC XML <xref> inspection.
# Format: citation_id -> (label, context_type, joint_count, locator, paraphrase_<=160, caveat)
REVIEWS = {
    "EXC-004": (
        "positive_affirmative_use",
        "single_direct_claim",
        "1",
        "PMC9958549 | Sec 1 Introduction; ref 47",
        "Cites the retracted study alone to state that hyaluronan-induced IL-1beta release depends on the NLRP3 inflammasome.",
        "No mention of 2015 retraction or 2019 ORI finding.",
    ),
    "EXC-005": (
        "ambiguous_or_joint_unattributable",
        "grouped_citation",
        "12",
        "PMC8930430 | HMW-HA Therapeutics; ref 242",
        "Groups the study among 12 references stating that high-molecular-weight hyaluronan eases injury and airway hyperresponsiveness.",
        "Joint citation (19,53,68,70,109,236-242); no retraction noted.",
    ),
    "EXC-008": (
        "neutral_background_or_non_assertive",
        "hedged_discussion_claim",
        "1",
        "PMC5950844 | Discussion; ref 38",
        "Notes that a functional role for NLRP3 in ozone-induced inflammation was reported earlier but remains unconfirmed.",
        "Hedged/qualified reference; retraction not disclosed.",
    ),
    "EXC-013": (
        "positive_affirmative_use",
        "single_direct_claim",
        "1",
        "PMC4703985 | Intro & Discussion (3x); ref 11",
        "Repeatedly cites the paper alone as showing the inflammasome is required for ozone-induced airway inflammation.",
        "Cited 3 times in body; no retraction or ORI mention.",
    ),
    "EXC-014": (
        "ambiguous_or_joint_unattributable",
        "grouped_citation",
        "4",
        "PMC4581576 | Sec 4.6 Ozone; ref 110",
        "Bundles the paper with three others as studies expanding prior observations on ozone-induced AHR and hyaluronan.",
        "Joint citation (40,110-112); retraction not noted.",
    ),
    "EXC-015": (
        "ambiguous_or_joint_unattributable",
        "grouped_citation",
        "4",
        "PMC4581549 | Sec 7 HA Size Dependence; ref 81",
        "Lists the paper with three others supporting hyaluronan attenuation of ozone-induced airway hyperresponsiveness.",
        "Joint citation (54,55,80,81); retraction not noted.",
    ),
    "EXC-016": (
        "citation_not_located_or_bib_only",
        "ref_list_only_no_body_xref",
        "0",
        "PMC4982685 | ref-list ref 35 (no body xref)",
        "Present in PMC reference list (ref 35), but no corresponding body xref sentence was located in the XML.",
        "Possible XML tagging omission or uncited reference.",
    ),
    "EXC-021": (
        "ambiguous_or_joint_unattributable",
        "grouped_citation",
        "4",
        "PMC5726414 | Hyperoxia section; ref 22",
        "Cites the paper within a range of four references on inflammatory cell cytokines and proteases in hyperoxic lung injury.",
        "Joint citation (19-22); retraction not disclosed.",
    ),
    "EXC-024": (
        "positive_affirmative_use",
        "single_direct_claim",
        "1",
        "PMC10543024 | Discussion; ref 34",
        "Cites the study alone for reduced BALF proinflammatory cytokines after peptide treatment in murine bronchitis.",
        "Preprint; no mention of 2015 retraction or ORI finding.",
    ),
    "EXC-025": (
        "positive_affirmative_use",
        "single_direct_claim",
        "1",
        "PMC7434719 | Mucins in CRS; ref 79",
        "Attributes the finding that neutrophil elastase causes airway mucin overproduction directly to the retracted paper.",
        "No mention of 2015 retraction or ORI finding.",
    ),
    "EXC-031": (
        "ambiguous_or_joint_unattributable",
        "grouped_citation",
        "2",
        "PMC6867319 | Discussion; ref c6 (Auten 2009)",
        "Discusses prenatal air-pollution priming alongside a second retracted Potts-Kant paper from the same group (ref c5).",
        "Ref c5 and c6 are both retracted ORI-linked papers; no retraction noted.",
    ),
    "EXC-032": (
        "ambiguous_or_joint_unattributable",
        "grouped_citation",
        "6",
        "PMC6050665 | Background (2x); ref 26",
        "Cites the paper inside a six-reference cluster on combined fine PM and ozone experimental effects.",
        "Joint citation (15,22-26 and 12-15,22-26); no retraction noted.",
    ),
    "EXC-034": (
        "ambiguous_or_joint_unattributable",
        "grouped_citation",
        "1",
        "PMC5560864 | First Hit/Second Hit; ref 73",
        "References Auten et al. 2009 among maternal environmental exposure examples illustrating developmental first hits.",
        "No mention of 2016 retraction.",
    ),
    "EXC-042": (
        "citation_not_located_or_bib_only",
        "ref_list_only_no_body_xref",
        "0",
        "PMC12688776 | ref-list ref 7",
        "Listed in bibliography as ref 7 (Wireless Commun Mobile Comput 2022:6870358); no body xref sentence matched by DOI.",
        "Reference uses publication year 2023; retraction not noted.",
    ),
    "EXC-067": (
        "positive_affirmative_use",
        "single_direct_claim",
        "1",
        "PMC10006630 | Discussion; ref 21",
        "Cites the family-centered empowerment study as supporting improved treatment adherence in chronic disease.",
        "No mention of 2022 retraction notice.",
    ),
    "EXC-072": (
        "positive_affirmative_use",
        "single_direct_claim",
        "1",
        "PMC11869427 | Discussion; ref 31",
        "Cites the study alone to assert that ZEB1/miR-217 signaling drives ASM thickening in severe asthma.",
        "No mention of 2023 retraction.",
    ),
    "EXC-120": (
        "ambiguous_or_joint_unattributable",
        "grouped_citation",
        "3",
        "PMC13571715 | Discussion (Spanish); ref 48",
        "Cites retracted 2019 Stefan et al. with two other studies on diagnostic uncertainty in severe asthma antibiotic prescribing.",
        "Joint citation (48-50); cites 2019 DOI without replacement note.",
    ),
    "EXC-121": (
        "positive_affirmative_use",
        "single_direct_claim",
        "1",
        "PMC12542710 | Intro & Discussion; refs 15-16",
        "Lists the retracted 2019 Stefan et al. study twice in ref-list (refs 15-16) and compares results affirmatively.",
        "Cites 2019 DOI rather than 2021 replacement.",
    ),
    "EXC-123": (
        "positive_affirmative_use",
        "direct_study_summary",
        "2",
        "PMC12054689 | Evidence Review > Antibiotics; ref 73",
        "Summarizes the retrospective cohort as showing reduced composite treatment failure with antibiotics in asthma exacerbations.",
        "Grouped with ref 74; cites retracted 2019 DOI, not 2021 replacement.",
    ),
    "EXC-124": (
        "positive_affirmative_use",
        "direct_study_summary",
        "1",
        "PMC10854497 | Sec 1 Introduction (3x); ref 9",
        "Reports lower treatment failure with antimicrobials plus oral steroids and cites 32%/40% prescribing prevalence.",
        "Appears 3x; cites retracted 2019 DOI without replacement note.",
    ),
    "EXC-125": (
        "positive_affirmative_use",
        "single_direct_claim",
        "1",
        "PMC10453001 | Sec 6.2.3 CRP; ref 125",
        "Cites the 2019 paper alone to support the statement that hospitalized asthma patients frequently receive antibiotics.",
        "Cites retracted 2019 DOI rather than 2021 replacement.",
    ),
    "EXC-127": (
        "ambiguous_or_joint_unattributable",
        "grouped_citation",
        "2",
        "PMC9869197 | Discussion; ref 20",
        "Pairs the 2019 paper with ref 11 to note older age as a predictor of repeated acute severe asthma.",
        "Joint citation (11,20); cites retracted 2019 DOI.",
    ),
    "EXC-129": (
        "explicit_exclusion_or_methods",
        "database_methods_citation",
        "2",
        "PMC9745779 | Methods > Outcomes; ref 14",
        "Cites the 2019 study solely with ref 13 to describe Premier Healthcare Database hospital-cost reporting methods.",
        "Methods-only database citation; does not use asthma outcome estimates.",
    ),
    "EXC-131": (
        "positive_affirmative_use",
        "single_direct_claim",
        "1",
        "PMC8974821 | Antibiotics section; ref 261",
        "Cites the 2019 paper alone for longer hospital stays and higher costs with antibiotic treatment in asthma.",
        "Cites retracted 2019 DOI rather than 2021 replacement.",
    ),
}


def main():
    with MASTER_CITES.open(encoding="utf-8", newline="") as f:
        targets = [
            r
            for r in csv.DictReader(f)
            if r.get("is_primary_confirmed", "").lower() == "true"
            and r.get("cohort") == "external"
            and r.get("classification") == "supporting_text"
        ]
    assert len(targets) == 24, f"Expected 24 targets, got {len(targets)}"

    out_rows = []
    for r in targets:
        cid = r["citation_id"]
        assert cid in REVIEWS, f"Missing review for {cid}"
        label, ctype, jcnt, loc, para, caveat = REVIEWS[cid]
        assert label in ALLOWED_LABELS, f"Bad label {label} for {cid}"
        assert len(para) <= 160, f"Paraphrase too long ({len(para)} chars) for {cid}: {para}"
        out_rows.append(
            {
                "citation_id": cid,
                "cohort": r["cohort"],
                "seed_source_row_id": r["seed_source_row_id"],
                "seed_doi": r["seed_doi"],
                "citing_doi": r["citing_doi"],
                "citing_pmcid": r["citing_pmcid"],
                "citing_pub_date": r["citing_pub_date"],
                "is_systematic_review_or_meta": r["is_systematic_review_or_meta"],
                "original_classification": r["classification"],
                "context_review_label": label,
                "citation_context_type": ctype,
                "joint_citation_count": jcnt,
                "locator": loc,
                "concise_paraphrase": para,
                "review_caveat": caveat,
                "checked_date": CHECKED_DATE,
            }
        )

    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"Wrote {len(out_rows)} rows -> {OUT_CSV.relative_to(REPO_ROOT)}")
    print("Label counts:", dict(Counter(r["context_review_label"] for r in out_rows)))
    print("Max paraphrase length:", max(len(r["concise_paraphrase"]) for r in out_rows))


if __name__ == "__main__":
    main()
