#!/usr/bin/env python3
"""Context review of all 50 epi_review primary confirmed supporting_text citations."""

import csv
import re
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MASTER_CIT = REPO_ROOT / "research" / "notices" / "downstream" / "downstream_master_citations.csv"
PMC_DIR = REPO_ROOT / "research" / "notices" / "downstream" / "scratch" / "epi-review" / "pmc"
OUT_CSV = REPO_ROOT / "research" / "notices" / "downstream" / "supporting_review_epi_review.csv"
CHECKED_DATE = "2026-12-28"

EXACT_COLS = [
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

# Manually audited classifications for all 50 epi_review primary supporting_text rows.
# Tuple: (context_review_label, citation_context_type, joint_citation_count, concise_paraphrase, review_caveat)
REVIEWS: dict[str, tuple[str, str, int, str, str]] = {
    "EPI-C0001": ("positive_affirmative_use", "discussion_case_link", 1, "Case report cites retracted MR study as supporting an IL-33 link between asthma and alopecia areata.", ""),
    "EPI-C0004": ("positive_affirmative_use", "intro_and_discussion", 2, "Case report cites retracted MR study supporting genetic association between asthma and alopecia areata.", ""),
    "EPI-C0006": ("explicit_exclusion_or_methods", "systematic_review_table_inclusion", 1, "Included in Table 1 of a 2026 narrative COPD systematic review without meta-analysis; search ended before retraction.", "Search cutoff 2025-10-07 preceded 2026-05-27 retraction; not pooled."),
    "EPI-C0008": ("ambiguous_or_joint_unattributable", "intro_grouped_citation", 3, "Grouped citation (refs 12-14) in introduction claiming TCM efficacy for pediatric cough-variant asthma.", "Claim attributed jointly across 3 references."),
    "EPI-C0009": ("ambiguous_or_joint_unattributable", "intro_grouped_citation", 2, "Grouped citation (refs 9-10) in introduction framing TCM benefit in postoperative recovery.", "Claim attributed jointly across 2 references."),
    "EPI-C0010": ("neutral_background_or_non_assertive", "intro_background", 1, "General background citation on holistic TCM principles in an ulcerative colitis study.", "Off-topic background citation."),
    "EPI-C0015": ("positive_affirmative_use", "discussion_comparison", 1, "Discussion cites this meta-analysis singly for its null subgroup result on IL-4-590C>T and asthma.", ""),
    "EPI-C0017": ("neutral_background_or_non_assertive", "discussion_comparison", 1, "Discussion cites study alongside global observations showing no significant IL-4 SNP association.", "Minor comparative citation."),
    "EPI-C0018": ("ambiguous_or_joint_unattributable", "intro_grouped_citation", 4, "Grouped citation (refs 25-28) listing prior studies of IL-4/IL-4R polymorphisms in asthma.", "Attributed jointly across 4 references."),
    "EPI-C0028": ("neutral_background_or_non_assertive", "discussion_comparison", 1, "Discussion cites study as background context on medical and psychosocial multimorbidity links.", ""),
    "EPI-C0030": ("positive_affirmative_use", "intro_epidemiology", 1, "Introduction cites NSCH-based findings on poverty and trends in common childhood chronic disorders.", ""),
    "EPI-C0031": ("positive_affirmative_use", "intro_disparities", 1, "Introduction cites study supporting persistent care disparities for low-income and minority U.S. children.", ""),
    "EPI-C0032": ("ambiguous_or_joint_unattributable", "intro_grouped_citation", 2, "Grouped citation supporting socioeconomic disparities in pediatric ADHD prevalence.", "Jointly cited with Brown et al. 2017."),
    "EPI-C0034": ("positive_affirmative_use", "intro_disparities", 1, "Introduction cites study supporting links between childhood poverty and adverse health outcomes.", ""),
    "EPI-C0035": ("neutral_background_or_non_assertive", "essay_background", 1, "Brief background reference in a theoretical section on biologism and cognitive neuroscience.", ""),
    "EPI-C0056": ("neutral_background_or_non_assertive", "review_background", 1, "Background mention of inflammation links between periodontitis and respiratory disease in a COPD section.", ""),
    "EPI-C0057": ("positive_affirmative_use", "intro_definition", 1, "Introduction cites retracted ABPA review for basic clinical definition of Aspergillus hypersensitivity.", ""),
    "EPI-C0058": ("ambiguous_or_joint_unattributable", "discussion_grouped_citation", 2, "Grouped citation (refs 20-21) defining ABPA as hypersensitivity to Aspergillus antigens.", "Jointly cited across 2 references."),
    "EPI-C0059": ("positive_affirmative_use", "background_definition", 1, "Background cites retracted review for standard definition of ABPA in asthma and cystic fibrosis.", ""),
    "EPI-C0060": ("positive_affirmative_use", "review_pathogenesis", 1, "ABPA review cites retracted paper across pathogenesis paragraphs on IgE, IgG, and cellular immunity.", ""),
    "EPI-C0061": ("positive_affirmative_use", "review_pathobiology", 1, "Pathobiology section cites retracted review on Aspergillus proteases and mycotoxins disrupting airway epithelium.", ""),
    "EPI-C0068": ("neutral_background_or_non_assertive", "discussion_incidental", 1, "Brief incidental citation in a metabolomics/microbiome ketogenic-diet discussion.", "Incidental mention."),
    "EPI-C0069": ("neutral_background_or_non_assertive", "intro_background", 1, "General background citation in a psoriasis introduction mentioning related immune disorders.", "Incidental mention."),
    "EPI-C0073": ("ambiguous_or_joint_unattributable", "background_grouped_citation", 2, "Grouped citation (refs 1-2/8) in background stating ICS is first-line asthma maintenance therapy.", "Standard guideline statement."),
    "EPI-C0074": ("neutral_background_or_non_assertive", "intro_background", 1, "Brief background citation in an atypical-asthma introduction discussing ICS/LABA context.", ""),
    "EPI-C0075": ("neutral_background_or_non_assertive", "review_background", 1, "Dental-health review cites retracted ICS/LABA review as general background on asthma therapy goals.", ""),
    "EPI-C0088": ("neutral_background_or_non_assertive", "discussion_background", 1, "Discussion cites paper as background regarding antenatal glucocorticoids and later childhood outcomes.", ""),
    "EPI-C0089": ("ambiguous_or_joint_unattributable", "background_and_discussion", 4, "Grouped citation ([1,5-7,9]) stating diesel particulates increase allergic disease and respiratory morbidity.", "Attributed jointly across 4+ references."),
    "EPI-C0091": ("ambiguous_or_joint_unattributable", "intro_grouped_citation", 3, "Grouped citation with Brook 2010 and Franchini 2012 stating air pollution exacerbates asthma.", "Jointly cited across 3 references."),
    "EPI-C0093": ("ambiguous_or_joint_unattributable", "intro_grouped_citation", 3, "Grouped citation ([7,8,9]) stating some studies link urban air pollution to increased asthma burden.", "Jointly cited across 3 references."),
    "EPI-C0094": ("neutral_background_or_non_assertive", "intro_background", 1, "Brief introductory reference noting air quality affects sensitive individuals and quality of life.", ""),
    "EPI-C0095": ("neutral_background_or_non_assertive", "intro_background", 1, "General atmospheric-chemistry modeling introduction citing review as broad air-quality context.", "Off-topic background mention."),
    "EPI-C0096": ("positive_affirmative_use", "discussion_epidemiology", 1, "COPD systematic review cites retracted ORI-linked SHS study supporting passive-smoking association.", "No retraction disclosure."),
    "EPI-C0103": ("positive_affirmative_use", "body_epidemiology", 1, "Body cites retracted ORI-linked study supporting secondhand smoke as an adult respiratory risk factor.", "No retraction disclosure."),
    "EPI-C0106": ("positive_affirmative_use", "discussion_comparison", 1, "Discussion cites retracted ORI-linked study for prior asthma-severity associations.", "No retraction disclosure."),
    "EPI-C0107": ("ambiguous_or_joint_unattributable", "intro_and_discussion", 5, "Grouped citation ([1-5]) on airway inflammation mechanisms and ATS severe-asthma discussion.", "Primary sentence jointly cites 5 references."),
    "EPI-C0108": ("ambiguous_or_joint_unattributable", "intro_grouped_citation", 6, "Grouped citation ([1-6]) stating secondhand smoke increases lung, cardiac, and asthma risks.", "Attributed jointly across 6 references."),
    "EPI-C0110": ("positive_affirmative_use", "body_epidemiology", 1, "Body cites retracted ORI-linked study on passive and active tobacco smoke worsening asthma symptoms.", "No retraction disclosure."),
    "EPI-C0155": ("neutral_background_or_non_assertive", "discussion_comparison", 1, "Asthma-control validation review briefly references PCAQ in discussing composite control instruments.", "No retraction disclosure."),
    "EPI-C0160": ("explicit_exclusion_or_methods", "methods_instrument_adaptation", 1, "Methods note telephone interview adapted five perceived asthma-control items from retracted PCAQ paper.", "No retraction disclosure."),
    "EPI-C0161": ("explicit_exclusion_or_methods", "methods_outcomes_review", 1, "Review of standardized asthma monitoring tools lists PCAQ among self-report impairment questionnaires.", "No retraction disclosure."),
    "EPI-C0162": ("explicit_exclusion_or_methods", "methods_trial_protocol", 1, "Trial protocol uses PCAQ-derived baseline asthma assessment at trial entry and follow-up.", "No retraction disclosure."),
    "EPI-C0163": ("explicit_exclusion_or_methods", "methods_patient_outcomes", 1, "Study methods describe patient-reported asthma control evaluated alongside ACQ and PCAQ reference.", "No retraction disclosure."),
    "EPI-C0164": ("explicit_exclusion_or_methods", "methods_data_collection", 1, "Data-collection section cites PCAQ paper for patient-perceived asthma control outcome measure.", "No retraction disclosure."),
    "EPI-C0196": ("ambiguous_or_joint_unattributable", "review_pathway_background", 2, "Grouped citation ([25,26]) in epigenetics systematic review stating NF-kB is active in asthma forms.", "Jointly cited with 1 other ref; no retraction noted."),
    "EPI-C0197": ("positive_affirmative_use", "results_pathway_context", 1, "Cites retracted kinase-inhibitor review to frame intracellular kinase regulation of airway inflammation.", ""),
    "EPI-C0198": ("positive_affirmative_use", "discussion_pathway_context", 1, "COPD sputum study cites retracted review supporting p38 MAPK role in airway inflammation.", ""),
    "EPI-C0199": ("ambiguous_or_joint_unattributable", "intro_grouped_citation", 4, "Grouped citation ([8-11]) stating MAPK signaling controls chemokine expression via selective inhibitors.", "Attributed jointly across 4 references."),
    "EPI-C0203": ("neutral_background_or_non_assertive", "results_mechanistic_context", 1, "Brief mechanistic citation referencing kinase signaling in glucocorticoid receptor enhancement.", ""),
    "EPI-C0205": ("neutral_background_or_non_assertive", "intro_background", 1, "Disc-degeneration introduction cites retracted airway review as generic background on MAPK signaling.", "Off-topic background mention."),
}


def main() -> None:
    with MASTER_CIT.open(encoding="utf-8", newline="") as f:
        rows = [
            r for r in csv.DictReader(f)
            if r.get("cohort") == "epi_review"
            and r.get("is_primary_confirmed", "").lower() == "true"
            and r.get("classification") == "supporting_text"
        ]
    assert len(rows) == 50, f"Expected 50 rows, got {len(rows)}"

    out_rows = []
    for r in rows:
        cid = r["citation_id"]
        assert cid in REVIEWS, f"Missing review entry for {cid}"
        label, ctype, jcount, para, cav = REVIEWS[cid]
        assert len(para) <= 160, f"Paraphrase >160 chars for {cid}: {len(para)}"
        out_rows.append({
            "citation_id": cid,
            "cohort": "epi_review",
            "seed_source_row_id": r["seed_source_row_id"],
            "seed_doi": r["seed_doi"],
            "citing_doi": r["citing_doi"],
            "citing_pmcid": r["citing_pmcid"],
            "citing_pub_date": r["citing_pub_date"],
            "is_systematic_review_or_meta": r["is_systematic_review_or_meta"],
            "original_classification": r["classification"],
            "context_review_label": label,
            "citation_context_type": ctype,
            "joint_citation_count": str(jcount),
            "locator": r["evidence_locator"],
            "concise_paraphrase": para,
            "review_caveat": cav,
            "checked_date": CHECKED_DATE,
        })

    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=EXACT_COLS)
        w.writeheader()
        w.writerows(out_rows)
    print(f"Wrote {len(out_rows)} rows -> {OUT_CSV}")


if __name__ == "__main__":
    main()
