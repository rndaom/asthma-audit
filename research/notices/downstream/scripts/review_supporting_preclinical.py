#!/usr/bin/env python3
"""Context review of all 40 primary preclinical supporting_text citations."""

import csv
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MASTER_CITES = REPO_ROOT / "research" / "notices" / "downstream" / "downstream_master_citations.csv"
OUT_CSV = REPO_ROOT / "research" / "notices" / "downstream" / "supporting_review_preclinical.csv"
CHECKED_DATE = "2026-12-28"

OUT_COLS = [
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

# Manually reviewed classifications from cached PMC XML full text (zero API calls).
# Tuple: (context_review_label, citation_context_type, joint_citation_count, locator, concise_paraphrase, review_caveat)
REVIEWS = {
    "PREC-0189": (
        "positive_affirmative_use",
        "single_mechanistic_claim",
        "1",
        "PMC4153295 body p (ref Blocki et al., 2006)",
        "Cites the study to assert that PD-L2 cross-linking on dendritic cells stimulates migration and survival genes.",
        "Author-year ref; no retraction noted.",
    ),
    "PREC-0190": (
        "ambiguous_or_joint_unattributable",
        "clustered_background_claim",
        "6",
        "PMC5702497 body p (refs 17-22)",
        "Groups the paper with five others to note that PD-L1/PD-L2 engagement on dendritic cells may have intrinsic effects.",
        "Multi-reference cluster; individual claim attribution not separable.",
    ),
    "PREC-0192": (
        "ambiguous_or_joint_unattributable",
        "clustered_background_claim",
        "3",
        "PMC5290281 sec:1.1 Introduction (refs 33-35)",
        "Groups the paper with two others to state that maternal methyl-donor diets can cause lasting methylation changes.",
        "Three-reference cluster; no retraction noted.",
    ),
    "PREC-0195": (
        "positive_affirmative_use",
        "single_causal_claim",
        "1",
        "PMC5391298 sec:Introduction (ref 9)",
        "Solely cites the paper as demonstrating a causal link between DNA methylation, Th2 immunity, and allergic airway disease.",
        "Written in first-person plural; no retraction noted.",
    ),
    "PREC-0197": (
        "ambiguous_or_joint_unattributable",
        "paired_background_claim",
        "2",
        "PMC5550362 sec:Introduction (refs 19-20)",
        "Pairs the paper with one other to note that maternal dietary alterations influence offspring asthma risk.",
        "Paired reference in introduction; no retraction noted.",
    ),
    "PREC-0199": (
        "positive_affirmative_use",
        "single_mechanistic_claim",
        "1",
        "PMC5331554 sec:Introduction & sec:10 (ref 22)",
        "Solely cites the paper as showing antenatal folate modifies DNA methylation and worsens offspring allergic airway disease.",
        "No retraction noted.",
    ),
    "PREC-0200": (
        "positive_affirmative_use",
        "single_mechanistic_claim",
        "1",
        "PMC5327515 sec:Background (ref 21)",
        "Solely cites the paper for Runx3 hypermethylation and enhanced allergic airway disease phenotype in offspring.",
        "No retraction noted.",
    ),
    "PREC-0201": (
        "ambiguous_or_joint_unattributable",
        "clustered_background_claim",
        "3",
        "PMC5671381 sec:Discussion (refs 54-56)",
        "Groups the paper with two others on epigenetic modifications in allergic airway disease and food allergy.",
        "Three-reference cluster; no retraction noted.",
    ),
    "PREC-0202": (
        "neutral_background_or_non_assertive",
        "single_background_claim",
        "1",
        "PMC5440567 sec:Intrauterine Milieu (ref 89)",
        "Cites the paper broadly to note that pollution and diet influence early-infancy disease development.",
        "Broad framing citation; no retraction noted.",
    ),
    "PREC-0203": (
        "neutral_background_or_non_assertive",
        "single_background_claim",
        "1",
        "PMC5485620 sec:Discussion (ref 76)",
        "Cites the paper as an example of maternal diet inducing epigenetic changes relevant to lung development.",
        "Broad framing citation; no retraction noted.",
    ),
    "PREC-0204": (
        "positive_affirmative_use",
        "single_animal_outcome_claim",
        "1",
        "PMC5622695 sec:1 Introduction (ref 15)",
        "Solely cites the paper for increased offspring allergic airway disease after maternal methyl-donor supplementation.",
        "No retraction noted.",
    ),
    "PREC-0205": (
        "positive_affirmative_use",
        "single_mechanistic_claim_and_table",
        "1",
        "PMC5572264 sec:Methyl Donors & Table 1 (ref 16)",
        "Solely cites the paper for Runx3 hypermethylation predisposing offspring to asthma-like disease, including in Table 1.",
        "No retraction noted.",
    ),
    "PREC-0209": (
        "neutral_background_or_non_assertive",
        "single_background_claim",
        "1",
        "PMC5707693 sec:1 Introduction (ref 6)",
        "Cites the paper in a type 1 diabetes paper as a general example of fetal epigenetic modification.",
        "Cross-disease background mention; no retraction noted.",
    ),
    "PREC-0211": (
        "ambiguous_or_joint_unattributable",
        "clustered_background_claim",
        "3",
        "PMC5766142 body p (refs 9, 16, 17)",
        "Groups the paper with two others to state that disrupted one-carbon metabolism alters DNA methylation.",
        "Three-reference cluster; no retraction noted.",
    ),
    "PREC-0212": (
        "positive_affirmative_use",
        "single_animal_outcome_claim",
        "1",
        "PMC5949539 sec:Introduction & Discussion (ref 8)",
        "Explicitly attributes to Hollingsworth et al. that maternal methyl-donor diets promote DNA changes linked to allergy.",
        "Named-author positive citation; no retraction noted.",
    ),
    "PREC-0214": (
        "positive_affirmative_use",
        "single_mechanistic_claim",
        "1",
        "PMC6554315 body p (ref 43)",
        "Solely cites the paper for methyl donors inducing DNA methylation and Th2-skewed allergic airway disease in mice.",
        "No retraction noted.",
    ),
    "PREC-0215": (
        "ambiguous_or_joint_unattributable",
        "clustered_epi_claim",
        "4",
        "PMC6676316 body p (refs 93-96)",
        "Groups the murine paper with three others for a claim about late-pregnancy supplementation and human childhood asthma.",
        "Four-reference cluster; mis-cited alongside human cohorts.",
    ),
    "PREC-0216": (
        "positive_affirmative_use",
        "single_animal_outcome_claim",
        "1",
        "PMC6722688 body p (ref 102)",
        "Solely cites the paper for high maternal methyl nutrients increasing susceptibility to asthma-like allergic airway disease.",
        "No retraction noted.",
    ),
    "PREC-0217": (
        "ambiguous_or_joint_unattributable",
        "paired_mechanistic_claim",
        "2",
        "PMC6983949 body p (refs 38-39)",
        "Pairs the paper with one other for gestational methylation shifting immunity toward Th2 and raising asthma risk.",
        "Paired reference; no retraction noted.",
    ),
    "PREC-0218": (
        "neutral_background_or_non_assertive",
        "misattributed_ref_or_background",
        "1",
        "PMC7215397 body p (ref 60)",
        "Ref 60 in text names Haggarty et al. while XML links to Hollingsworth; context discusses late-pregnancy folic acid.",
        "Potential reference-label mismatch; no retraction noted.",
    ),
    "PREC-0219": (
        "neutral_background_or_non_assertive",
        "single_background_claim",
        "1",
        "PMC7279375 body p (ref 138)",
        "Cites the paper broadly for maternal diet influencing fetal methylation, gene expression, and adult offspring traits.",
        "Broad framing citation; no retraction noted.",
    ),
    "PREC-0220": (
        "positive_affirmative_use",
        "single_named_author_claim",
        "1",
        "PMC7344520 body p (ref 35)",
        "Explicitly cites Hollingsworth for in utero methyl-donor exposure affecting expression of immunity-related genes.",
        "Named-author positive citation; no retraction noted.",
    ),
    "PREC-0221": (
        "ambiguous_or_joint_unattributable",
        "paired_background_claim",
        "2",
        "PMC7641638 body p (refs 65-66)",
        "Pairs the paper with one other on maternal-offspring exposures during gestation, birth, and early care.",
        "Paired background reference; no retraction noted.",
    ),
    "PREC-0223": (
        "positive_affirmative_use",
        "single_animal_outcome_claim",
        "1",
        "PMC8443165 body p (ref 1)",
        "Solely cites the paper for prenatal methyl donors causing allergic airway disease in mice, then contrasts human data.",
        "Contrasted with human studies, but retraction itself not noted.",
    ),
    "PREC-0224": (
        "positive_affirmative_use",
        "single_animal_outcome_claim",
        "1",
        "PMC8227197 body p (ref 48)",
        "Solely cites the paper for maternal methyl-donor diets enhancing transgenerational allergic airway disease in mice.",
        "No retraction noted.",
    ),
    "PREC-0225": (
        "ambiguous_or_joint_unattributable",
        "paired_mechanistic_claim",
        "2",
        "PMC8933875 body p (refs 2-3)",
        "Pairs the paper with one other for prenatal methyl donors altering Th2 cytokines and offspring allergic airway disease.",
        "Paired reference; no retraction noted.",
    ),
    "PREC-0226": (
        "ambiguous_or_joint_unattributable",
        "paired_animal_outcome_claim",
        "2",
        "PMC9378596 body p (refs 29-30)",
        "Pairs the paper with one other for methyl donors worsening transgenerational allergic airway disease severity.",
        "Paired reference; no retraction noted.",
    ),
    "PREC-0227": (
        "positive_affirmative_use",
        "single_animal_outcome_claim",
        "1",
        "PMC9514154 body p (ref 10)",
        "Solely cites the murine paper for DNA methylation and maternal methyl donors increasing allergic risk.",
        "No retraction noted.",
    ),
    "PREC-0228": (
        "positive_affirmative_use",
        "sr_meta_discussion_named_author",
        "1",
        "PMC9714269 sec:Discussion (ref 56)",
        "Systematic review/meta-analysis names Hollingsworth et al. as showing methyl-donor diets may raise allergic airway risk.",
        "SR/meta discussion citation; not in quantitative pool; no retraction noted.",
    ),
    "PREC-0229": (
        "positive_affirmative_use",
        "single_named_author_claim",
        "1",
        "PMC10218465 body p (ref 274)",
        "Names Hollingsworth et al. as reporting maternal methyl-donor supplementation caused offspring genetic/epigenetic changes.",
        "Named-author positive citation; no retraction noted.",
    ),
    "PREC-0230": (
        "positive_affirmative_use",
        "single_mechanistic_claim",
        "1",
        "PMC10251748 body p (ref 75)",
        "Solely cites the paper for DNA methylation changes linked to aberrant transcription and allergic airway disease risk.",
        "No retraction noted.",
    ),
    "PREC-0231": (
        "positive_affirmative_use",
        "sr_meta_discussion_named_author",
        "1",
        "PMC11541161 body p (ref 36)",
        "Systematic review names Hollingsworth et al. for maternal methyl-donor diet experiments altering allergy-related genes.",
        "SR discussion citation; no retraction noted.",
    ),
    "PREC-0232": (
        "positive_affirmative_use",
        "single_animal_outcome_claim",
        "1",
        "PMC12304124 body p (ref 72)",
        "Solely cites the paper twice for high methyl-donor diets raising airway inflammation, IgE, AHR, and Runx3 methylation.",
        "Note: AHR data were specifically flagged in the 2016 retraction notice.",
    ),
    "PREC-0234": (
        "positive_affirmative_use",
        "retraction_notice_doi_cited_as_content",
        "1",
        "PMC10921897 body p (ref 33, cites 10.1172/jci87742)",
        "Cites the 2016 retraction notice DOI as support that nutrients epigenetically alter gene expression and disease risk.",
        "Cites retraction notice DOI without disclosing the retraction.",
    ),
    "PREC-0238": (
        "positive_affirmative_use",
        "retraction_notice_doi_cited_as_content",
        "1",
        "PMC10052637 body p (ref 34, cites 10.1172/jci87742)",
        "Cites the 2016 retraction notice DOI as support that methyl donors suppress immune genes and promote asthma.",
        "Cites retraction notice DOI without disclosing the retraction.",
    ),
    "PREC-0241": (
        "positive_affirmative_use",
        "retraction_notice_doi_cited_as_content",
        "1",
        "PMC9204041 body p (ref 28, cites 10.1172/jci87742)",
        "Cites the 2016 retraction notice DOI as support for F1/F2 allergic disease after maternal methyl-donor diets.",
        "Cites retraction notice DOI without disclosing the retraction.",
    ),
    "PREC-0283": (
        "positive_affirmative_use",
        "single_named_author_claim",
        "1",
        "PMC8342996 body p (ref Anand et al., 2008)",
        "Explicitly cites Anand et al. (2008) for Picrorhiza kurroa reducing airway obstruction in asthma.",
        "Author-year ref; no retraction noted.",
    ),
    "PREC-0284": (
        "positive_affirmative_use",
        "single_mechanistic_claim",
        "1",
        "PMC11510503 body p (ref 38)",
        "Solely cites the paper regarding endothelial, myofibroblast, and fibroblast migration into wound beds.",
        "No retraction noted.",
    ),
    "PREC-0293": (
        "ambiguous_or_joint_unattributable",
        "paired_animal_outcome_claim",
        "2",
        "PMC3651917 body p (refs 45-46)",
        "Pairs the paper with one other for PD-L2 blockade enhancing AHR and Th2 cytokines in sensitized mice.",
        "Paired reference; no retraction noted.",
    ),
    "PREC-0303": (
        "neutral_background_or_non_assertive",
        "single_background_claim",
        "1",
        "PMC13690199 body p (ref 7)",
        "Cites the paper for canonical glucocorticoid receptor binding to GREs and transcription factor inhibition.",
        "Textbook mechanism background; no retraction noted.",
    ),
}


def main():
    with open(MASTER_CITES, newline="", encoding="utf-8") as f:
        rows = [
            r
            for r in csv.DictReader(f)
            if r.get("is_primary_confirmed", "").lower() == "true"
            and r.get("cohort") == "preclinical"
            and r.get("classification") == "supporting_text"
        ]
    assert len(rows) == 40, f"Expected 40 rows, got {len(rows)}"

    out = []
    counts = Counter()
    for r in rows:
        cid = r["citation_id"]
        assert cid in REVIEWS, f"Missing review for {cid}"
        label, ctx_type, jcount, loc, para, cav = REVIEWS[cid]
        assert len(para) <= 160, f"Paraphrase > 160 chars for {cid}: {len(para)}"
        counts[label] += 1
        out.append(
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
                "citation_context_type": ctx_type,
                "joint_citation_count": jcount,
                "locator": loc,
                "concise_paraphrase": para,
                "review_caveat": cav,
                "checked_date": CHECKED_DATE,
            }
        )

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=OUT_COLS)
        w.writeheader()
        w.writerows(out)

    print(f"Wrote {len(out)} rows -> {OUT_CSV}")
    print("CONTEXT REVIEW COUNTS:", dict(counts))


if __name__ == "__main__":
    main()
