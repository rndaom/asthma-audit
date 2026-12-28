#!/usr/bin/env python3
"""Manual context review of all 87 clinical primary_confirmed supporting_text citations."""

import csv
import re
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MASTER_CITES = REPO_ROOT / "research" / "notices" / "downstream" / "downstream_master_citations.csv"
SCRATCH = REPO_ROOT / "research" / "notices" / "downstream" / "scratch" / "clinical"
OUT_CSV = REPO_ROOT / "research" / "notices" / "downstream" / "supporting_review_clinical.csv"
CHECKED_DATE = "2026-12-28"

COLS = [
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

# Explicit human-reviewed classification for every one of the 87 clinical supporting_text rows.
# Tuple: (context_review_label, citation_context_type, joint_citation_count, locator, concise_paraphrase, review_caveat)
REVIEWS = {
    "IDX-002-C001": ("positive_affirmative_use", "single_study_claim", 1, "Discussion, ref (30)", "Cites study for inverse correlation between blood neutrophils and FEV1/FVC after therapy.", "No retraction noted."),
    "IDX-002-C002": ("neutral_background_or_non_assertive", "background_intro", 1, "Introduction", "Cites paper as general background on systemic inflammation in obese asthma.", "Background mention; no quantitative effect cited."),
    "IDX-007-C001": ("ambiguous_or_joint_unattributable", "off_topic_or_misplaced", 1, "Discussion, ref 18", "Ref placed on an unrelated stroke/METTL3 methylation sentence; mismatched context.", "Possible reference-numbering shift or citation error."),
    "IDX-007-C002": ("positive_affirmative_use", "single_study_claim", 1, "Discussion, author-year", "Cites study findings listing CYCS and 10 other genes as asthma hub-gene candidates.", "No retraction noted."),
    "IDX-011-C002": ("positive_affirmative_use", "single_study_claim", 1, "Discussion, refs 14,30,31", "Cites miR-185-5p as linked to Th1/Th2 imbalance and asthma pathogenesis.", "Grouped with two other refs; supports framing."),
    "IDX-013-C012": ("positive_affirmative_use", "single_study_claim", 1, "Findings and conclusions", "Uses study as supporting evidence for high sensitivity of asthma to PM2.5 exposure.", "No retraction noted."),
    "IDX-024-C001": ("ambiguous_or_joint_unattributable", "background_joint", 2, "Section 3.4, refs [41,42]", "Jointly cites two papers stating fluticasone/salmeterol is prescribed for asthma.", "Textbook drug fact; joint citation."),
    "IDX-024-C002": ("neutral_background_or_non_assertive", "background_review", 1, "Section 3, author-year", "Cites paper merely as an example of ICS/LABA combination therapy in asthma.", "Common therapy mention; no unique result drawn."),
    "IDX-028-C001": ("ambiguous_or_joint_unattributable", "background_joint", 2, "Introduction, refs (11,12)", "Jointly cites two papers stating substance P and CGRP regulate Th17/Treg balance.", "Joint citation; cannot isolate seed contribution."),
    "IDX-028-C004": ("explicit_exclusion_or_methods", "dataset_provenance", 1, "Methods, ref [18]", "Cites study for GSE75011 microarray dataset description (15 control, 25 AR samples).", "Dataset metadata citation, not efficacy claim."),
    "IDX-037-C001": ("neutral_background_or_non_assertive", "background_metabolism", 1, "Section 5, ref [65]", "Cites paper for established CYP3A4 metabolism of fluticasone propionate.", "Standard pharmacology fact."),
    "IDX-040-C001": ("neutral_background_or_non_assertive", "background_intro", 1, "Discussion, ref [35]", "Cites paper for generic fact that glucocorticoids and beta-agonists treat asthma.", "Generic clinical background."),
    "IDX-040-C002": ("neutral_background_or_non_assertive", "discussion_caution", 1, "Discussion, ref 21", "Notes prior imaging-model work still requires validation in adult cohorts.", "Cautious/limited mention; no efficacy claim."),
    "IDX-041-C005": ("neutral_background_or_non_assertive", "background_methods", 1, "Discussion, ref 33", "Mentions Apriori algorithm as widely applicable for pattern discovery in data mining.", "General algorithm mention."),
    "IDX-091-C001": ("positive_affirmative_use", "single_study_claim", 1, "Section 4.3, ref [70]", "Cites retracted paper to state cow's milk formula is linked to newborn asthma/allergy.", "No retraction noted."),
    "IDX-102-C002": ("ambiguous_or_joint_unattributable", "comparison_joint", 2, "Section 7, refs [28,68]", "Jointly cites two papers stating similar sleep-architecture findings were seen earlier.", "Joint citation."),
    "IDX-102-C008": ("positive_affirmative_use", "single_study_claim", 1, "Discussion, ref [15]", "Reports study's specific prevalence figure for OSA in difficult-to-treat asthma (75.5%).", "Exact figure slightly differs from Table 1 (74.5%)."),
    "IDX-102-C010": ("positive_affirmative_use", "single_study_claim", 1, "Introduction, ref [9]", "Cites paper stating uncontrolled asthma increases risk of severe OSA.", "Pediatric phrasing applied to adult seed study."),
    "IDX-103-C002": ("positive_affirmative_use", "single_study_claim", 1, "Discussion, ref [26]", "Cites study for reduced serum CCL5 in adults with delayed asthmatic response.", "No retraction noted."),
    "IDX-105-C001": ("ambiguous_or_joint_unattributable", "background_joint", 2, "Section 4.4.2, refs [250,251]", "Jointly cites two papers listing standard clinical variables for phenotyping.", "Joint background citation."),
    "IDX-105-C003": ("ambiguous_or_joint_unattributable", "background_joint", 2, "Methods/Clustering, refs (13-14)", "Jointly cites two papers explaining unsupervised clustering analysis concepts.", "Joint methodological background."),
    "IDX-105-C006": ("positive_affirmative_use", "included_sr_study", 1, "Section 3.2 & Table A1, ref B44", "Includes seed among 68 studies in a narrative systematic review of asthma phenotypes.", "Not quantitatively pooled; no retraction noted."),
    "IDX-105-C008": ("positive_affirmative_use", "single_study_claim", 1, "Section 2.2, ref [71]", "Reports seed finding linking higher Th2-associated rates to lower osteopontin levels.", "No retraction noted."),
    "IDX-109-C002": ("positive_affirmative_use", "single_study_claim", 1, "Discussion, ref [40]", "Uses study to support increased parasympathetic activity hypothesis in sports asthma.", "No retraction noted."),
    "IDX-109-C003": ("ambiguous_or_joint_unattributable", "background_joint", 2, "EIB section, refs (29,30)", "Jointly cites two papers reporting increased parasympathetic tone in skiers.", "Joint citation."),
    "IDX-112-C001": ("positive_affirmative_use", "single_study_claim", 1, "Section 7.1, ref [91]", "Cites specific 6-week n-3 PUFA supplementation claim improving infant asthma FEV1.", "No retraction noted."),
    "IDX-112-C002": ("ambiguous_or_joint_unattributable", "background_joint", 2, "Fats section", "Jointly cites studies on LCPUFA supplementation in mild allergic asthma.", "Joint citation."),
    "IDX-112-C006": ("positive_affirmative_use", "single_study_claim", 1, "PUFA section, author-year", "Cites Biltagi 2009 for anti-inflammatory effects of n-3 PUFAs on airway mucosa.", "Paired in text with Tecklenburg-Lund."),
    "IDX-112-C007": ("ambiguous_or_joint_unattributable", "background_joint", 5, "Section 3.2.3, refs [28,71-74]", "Grouped with 4 other papers for protective effect of fish/n-3 intake on asthma.", "5-way joint citation."),
    "IDX-112-C010": ("explicit_exclusion_or_methods", "meta_exclusion_non_retraction", 2, "Discussion, ref B27 [26]", "Excluded from meta-analysis pooling due to co-supplementation, not retraction.", "Still discussed positively in narrative text."),
    "IDX-112-C014": ("positive_affirmative_use", "single_study_claim", 1, "Discussion", "Cites study as evidence supporting combined Zn supplementation in asthma therapy.", "No retraction noted."),
    "IDX-112-C016": ("ambiguous_or_joint_unattributable", "background_joint", 2, "Introduction, refs 8,11", "Jointly cites two papers on association between low zinc status and asthma.", "Joint citation."),
    "IDX-112-C017": ("neutral_background_or_non_assertive", "background_review", 1, "Discussion, refs 51,52", "General statement linking low serum n-3 PUFA levels to asthma and inflammation.", "Broad background mention."),
    "IDX-112-C018": ("ambiguous_or_joint_unattributable", "background_joint", 2, "Introduction, refs [12,13]", "Jointly cites two trials stating fish oil improves lung function in asthmatic children.", "Joint citation."),
    "IDX-112-C025": ("ambiguous_or_joint_unattributable", "background_joint", 3, "Discussion, refs [26-28]", "Grouped with two other studies on therapeutic effects of zinc across diseases.", "3-way joint citation."),
    "IDX-112-C027": ("neutral_background_or_non_assertive", "background_intro", 1, "Background", "Broadly lists omega-3 LC-PUFA supplementation studies across multiple conditions.", "Background list mention."),
    "IDX-112-C031": ("neutral_background_or_non_assertive", "non_pooled_sr_critique", 1, "Discussion, ref (32)", "Notes authors did not report baseline zinc deficiency status; excluded from meta-analysis.", "Qualitative mention only; no retraction noted."),
    "IDX-112-C032": ("neutral_background_or_non_assertive", "background_mechanism", 1, "Discussion, ref [43]", "Ref attached to mitochondrial CaMKII sentence; tangential to seed supplement trial.", "Possible citation-mismatch or peripheral cite."),
    "IDX-112-C042": ("explicit_exclusion_or_methods", "methods_covariate", 2, "Statistical analysis, refs [9,38]", "Cites prior nutrient-intake literature when justifying sensitivity model adjustments.", "Methods covariate justification."),
    "IDX-112-C047": ("positive_affirmative_use", "single_study_claim", 1, "Omega-3 section, ref [37]", "Directly cites seed supporting combined omega-3, vitamin C, and zinc efficacy in asthma.", "No retraction noted."),
    "IDX-112-C051": ("ambiguous_or_joint_unattributable", "clinical_implications_joint", 3, "Clinical implications, refs [6,10,11]", "Jointly cites 3 studies claiming zinc reduces nocturnal asthma symptoms in children.", "3-way joint citation."),
    "IDX-113-C002": ("positive_affirmative_use", "single_study_claim", 1, "Asthma section, author-year", "Cites Sen 2005 stating CCR9/CCL25 interacts with CD226 to activate asthmatic NKT cells.", "No retraction noted."),
    "IDX-113-C003": ("ambiguous_or_joint_unattributable", "conflicting_literature_joint", 4, "Introduction, refs (12-15)", "Grouped with 3 papers noting iNKT findings in asthma are highly controversial.", "Joint neutral/skeptical framing."),
    "IDX-113-C005": ("neutral_background_or_non_assertive", "contrasted_finding", 1, "Discussion, author-year", "Contrasts Sen 2005 CCR9/CCL25 pathway claim against differing MR study results.", "Cited as discrepant prior result; no retraction."),
    "IDX-115-C001": ("ambiguous_or_joint_unattributable", "background_joint", 3, "Introduction, author-year", "Grouped with two other refs on beta-blockers triggering asthma exacerbations.", "3-way joint citation."),
    "IDX-115-C004": ("neutral_background_or_non_assertive", "background_pharmacology", 1, "Introduction", "General statement on dose-dependent cardioselectivity of beta-blockers.", "Standard pharmacology background."),
    "IDX-115-C013": ("positive_affirmative_use", "single_study_claim", 1, "Discussion, ref (17)", "Reports specific 2.2% annual oral beta-blocker prescribing rate in asthmatic adults.", "No retraction noted."),
    "IDX-115-C014": ("ambiguous_or_joint_unattributable", "background_joint", 2, "Introduction, refs 6,7", "Jointly cites two papers on historical contraindication of beta-blockers in asthma.", "Joint citation."),
    "IDX-115-C015": ("ambiguous_or_joint_unattributable", "background_joint", 2, "Background, refs [4,5]", "Jointly cites two papers stating beta-blockers remain prescribed when benefit outweighs risk.", "Joint citation."),
    "IDX-118-C002": ("neutral_background_or_non_assertive", "hypothesis_background", 1, "Obesity section, ref [140]", "Cites study as basis for hypothesis of lung immune-cell switching in obesity.", "Hedged/hypothesized phrasing."),
    "IDX-118-C014": ("positive_affirmative_use", "single_study_claim", 1, "Discussion, ref 47", "Cites study stating obesity alters macrophages to contribute to asthma pathology.", "ORI-linked seed; no retraction noted."),
    "IDX-118-C015": ("ambiguous_or_joint_unattributable", "negative_findings_joint", 3, "Mechanism 1, refs (73;101;107)", "Grouped with two papers noting lack of conventional airway inflammation link in obesity.", "3-way joint citation."),
    "IDX-118-C024": ("neutral_background_or_non_assertive", "hedged_mechanism", 1, "Discussion, ref [38]", "States leptin may promote proinflammatory macrophages and augment LPS response.", "Hedged phrasing; ORI-linked seed."),
    "IDX-127-C005": ("neutral_background_or_non_assertive", "background_intro", 1, "Introduction, ref [13]", "Lists asthma among inflammatory diseases where VEGF may play a role.", "Generic disease-list mention."),
    "IDX-127-C007": ("neutral_background_or_non_assertive", "background_mechanism", 1, "Angiogenesis section", "General background on VEGF production by mast cells and airway smooth muscle.", "No unique quantitative claim cited."),
    "IDX-127-C008": ("ambiguous_or_joint_unattributable", "background_joint", 2, "Discussion, refs (14,15)", "Jointly cites two papers identifying peripheral eosinophils as main VEGF sources.", "Joint citation."),
    "IDX-128-C001": ("explicit_exclusion_or_methods", "protocol_methods", 1, "Methods, ref (23)", "Cites study for DTT removal allowing peptides to reform disulfide bonds.", "Technical lab method citation."),
    "IDX-128-C003": ("positive_affirmative_use", "single_study_claim", 1, "Discussion, ref [37]", "Compares results against Erin et al. finding elevated IL-5 and IL-13 in severe asthma.", "No retraction noted."),
    "IDX-128-C006": ("neutral_background_or_non_assertive", "background_mechanism", 1, "Discussion, ref 32", "General background that TNF-alpha contributes to AHR and leukocyte recruitment.", "Established biology background."),
    "IDX-128-C010": ("neutral_background_or_non_assertive", "background_list", 1, "Introduction, ref [3]", "Lists IL-8 among airway neutrophil chemoattractants reported in asthma studies.", "Broad cytokine list."),
    "IDX-128-C011": ("explicit_exclusion_or_methods", "protocol_methods", 1, "Methods, ref 24", "Follows retracted sputum supernatant preparation protocol directly ('as previously described').", "Direct procedural reuse; no retraction noted."),
    "IDX-128-C015": ("neutral_background_or_non_assertive", "background_methods", 1, "Discussion, refs 19,23", "Notes DTT liquefies sputum and reduces protein activity in sample processing.", "General reagent property."),
    "IDX-128-C016": ("explicit_exclusion_or_methods", "protocol_methods", 1, "Methods, ref [23]", "Cites study for DTT removal enabling disulfide-bond reformation on PVDF membrane.", "Technical lab method citation."),
    "IDX-140-C003": ("positive_affirmative_use", "table_summary", 1, "Table 1, ref [99]", "Lists infliximab in steroid-resistant asthma therapeutics summary table.", "Retracted 2011; no retraction noted."),
    "IDX-140-C012": ("positive_affirmative_use", "single_study_claim", 1, "Section 8 Anti-TNF, ref [89]", "Reports infliximab reduced peak-flow oscillations and asthma exacerbations.", "No retraction noted."),
    "IDX-140-C017": ("neutral_background_or_non_assertive", "background_table_ref", 1, "Potential targets, Table 1", "Points broadly to Table 1 summarizing suggested biologic targets in asthma.", "Broad review mention."),
    "IDX-140-C028": ("neutral_background_or_non_assertive", "balanced_discussion", 1, "Discussion, refs [47,48]", "Balances disappointing anti-TNF results overall against earlier promising reports.", "Balanced/mixed framing."),
    "IDX-140-C033": ("positive_affirmative_use", "single_study_claim", 1, "Non-T2 pathways, ref [255]", "States infliximab was well tolerated and lowered exacerbations in moderate asthma.", "No retraction noted."),
    "IDX-140-C035": ("ambiguous_or_joint_unattributable", "positive_claim_joint", 3, "TNF/IL-6 section, refs (30,76,78)", "Jointly cites 3 papers stating infliximab significantly cut asthma exacerbations.", "3-way joint citation."),
    "IDX-140-C037": ("positive_affirmative_use", "single_study_claim", 1, "Discussion, ref 53", "Reports infliximab decreased exacerbation counts in patients with moderate asthma.", "No retraction noted."),
    "IDX-140-C039": ("ambiguous_or_joint_unattributable", "positive_claim_joint", 3, "Discussion, refs [63-65]", "Jointly cites 3 studies claiming anti-TNF improved lung function and QoL in asthma.", "3-way joint citation."),
    "IDX-140-C044": ("positive_affirmative_use", "single_study_claim", 1, "TNF-alpha section, ref [108]", "Cites mild exacerbation reduction and wheezing improvement after infliximab/adalimumab.", "No retraction noted."),
    "IDX-140-C046": ("ambiguous_or_joint_unattributable", "positive_claim_joint", 4, "Discussion, refs [41-44]", "Jointly cites 4 papers claiming etanercept/infliximab improved lung function in asthma.", "4-way joint citation."),
    "IDX-140-C057": ("neutral_background_or_non_assertive", "balanced_discussion", 2, "Other Agents, refs 55,56", "Contrasts initial encouraging exacerbation results with later null trials and safety.", "Balanced framing; later trials negative."),
    "IDX-140-C059": ("positive_affirmative_use", "single_study_claim", 1, "Asthma section, author-year", "Cites Erin et al. 2006 for reduced exacerbations in moderate asthma with infliximab.", "No retraction noted."),
    "IDX-140-C062": ("neutral_background_or_non_assertive", "negative_finding_cited", 1, "Section 3.2, author-year", "Cites Erin et al. as larger study failing to improve BHR or airway biomarkers.", "Accurately notes null biomarker/BHR outcome."),
    "IDX-140-C065": ("ambiguous_or_joint_unattributable", "background_joint", 3, "Introduction, refs (13-15)", "Lists TNF-alpha antagonists alongside other biologics developed for neutrophilic asthma.", "3-way joint citation."),
    "IDX-140-C069": ("positive_affirmative_use", "single_study_claim", 1, "Non-Th2 asthma, ref (76)", "Claims infliximab improved asthma control, FEV1, and bronchial hyperreactivity.", "Overstates original null FEV1/BHR findings."),
    "IDX-140-C075": ("ambiguous_or_joint_unattributable", "positive_claim_joint", 2, "Discussion", "Jointly attributes improved asthma outcomes and AHR to anti-TNF-alpha agents.", "Joint citation."),
    "IDX-140-C084": ("positive_affirmative_use", "single_study_claim", 1, "Discussion, ref [24]", "Notes null morning PEF effect alongside >50% reduction in moderate exacerbations.", "Balanced accuracy of trial claim; no retraction."),
    "IDX-140-C087": ("ambiguous_or_joint_unattributable", "balanced_joint", 2, "Anti-TNF section, refs [60,61]", "Jointly cites early promise before halting due to golimumab infections/malignancies.", "Joint citation; later safety halt noted."),
    "IDX-140-C088": ("explicit_exclusion_or_methods", "sample_size_calculation", 1, "Statistics, ref [15]", "Uses retracted Erin 2006 infliximab trial to calculate clinical trial sample size.", "Substantive methods dependence; no retraction."),
    "IDX-140-C092": ("ambiguous_or_joint_unattributable", "safety_joint", 3, "Discussion, refs (28,34,35)", "Grouped with two refs warning of infection and malignancy risks with prolonged anti-TNF.", "3-way joint citation."),
    "IDX-140-C093": ("ambiguous_or_joint_unattributable", "positive_claim_joint", 4, "Immunotherapy, refs [202-205]", "Jointly cites 4 papers stating infliximab is effective in asthma (not COPD).", "4-way joint citation."),
    "IDX-140-C101": ("ambiguous_or_joint_unattributable", "mixed_joint", 3, "Neutrophilic asthma, refs [116-118]", "Notes anti-TNF failed to improve lung function, though one study cut exacerbations 50%.", "3-way joint citation; mixed result."),
    "IDX-141-C007": ("ambiguous_or_joint_unattributable", "background_joint", 3, "Eosinophils, refs [29,113,114]", "Jointly cites 3 papers stating eosinophils express four TRAIL death receptors.", "3-way joint citation."),
    "IDX-141-C008": ("ambiguous_or_joint_unattributable", "background_joint", 4, "Pathogenesis, refs [12-15]", "Generic 4-way citation on genetic predisposition and Th2/Th17 response in asthma.", "4-way joint citation."),
}


def main():
    rows = [
        r for r in csv.DictReader(MASTER_CITES.open(encoding="utf-8"))
        if r.get("is_primary_confirmed") == "true"
        and r.get("cohort") == "clinical"
        and r.get("classification") == "supporting_text"
    ]
    assert len(rows) == 87, f"Expected 87 rows, got {len(rows)}"

    out = []
    for r in rows:
        cid = r["citation_id"]
        assert cid in REVIEWS, f"Missing review for {cid}"
        label, ctype, jcnt, loc, para, caveat = REVIEWS[cid]
        assert len(para) <= 160, f"Paraphrase too long ({len(para)}) for {cid}: {para}"
        out.append({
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
            "joint_citation_count": str(jcnt),
            "locator": loc,
            "concise_paraphrase": para,
            "review_caveat": caveat,
            "checked_date": CHECKED_DATE,
        })

    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)

    from collections import Counter
    print(f"Wrote {len(out)} rows to {OUT_CSV}")
    print("LABELS:", dict(Counter(x["context_review_label"] for x in out)))


if __name__ == "__main__":
    main()
