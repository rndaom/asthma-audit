#!/usr/bin/env python3
"""Offline adjudication of all 426 skip_oversized supplement entries across
batch4000 (170), batch6000 (136), and batch8000 (120).

Reads only local cached status.csv and scratch/xml_meta/*.json files.
Makes zero network requests and touches no files outside --out.

Usage:
    python3 -B adjudicate.py [--out DIR]
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUPP_ROOT = HERE.parent

BATCHES = ("batch4000", "batch6000", "batch8000")

FIELDS = [
    "batch",
    "item",
    "pmcid",
    "key",
    "bytes",
    "ext",
    "prev_topic_class",
    "xml_meta_status",
    "article_title",
    "supplement_caption",
    "category",
    "size_only_eligible",
    "reason",
]

# Positively identified safe aggregate/study-level/app-level workbooks from
# cached xml_meta title + caption review (zero omics, zero IPD/patient sheets).
# NOTE: static_cells.py guard inspection is performed separately by
# retrieve_and_verify.py before any parsing; any workbook exceeding static
# reader limits is reclassified to size_only_eligible_exceeds_static_limits.
SAFE_AGGREGATE_ALLOWLIST = {
    ("batch4000", "162"): (
        "app_level_review_table: mHealth asthma app screening/inclusion review (no human subjects)"
    ),
    ("batch4000", "465"): (
        "meta_analysis_review_workbook: cohort meta-analysis screening/extraction/analysis sheets (721 records, excluded list, extraction/quality, analysis process)"
    ),
    ("batch6000", "367"): (
        "systematic_review_table: Table S3 study characteristics and reported asthma risk factors across 289 included studies"
    ),
    ("batch6000", "433"): (
        "aggregate_modeling_estimates: annual new asthma cases per 100,000 children attributable to NO2 across 330 Chinese cities"
    ),
    ("batch8000", "240"): (
        "evidence_review_table: Table E overview of publications and SIGN grading for irritant occupational asthma/COPD"
    ),
    ("batch8000", "300"): (
        "app_level_review_table: Tables AF7-12 systematic assessment of asthma mobile apps (no human subjects)"
    ),
    ("batch8000", "310"): (
        "meta_analysis_extraction_db: S2 File study-level database of 6 air pollutants and asthma ERVs/hospital admissions"
    ),
}

# Items explicitly reclassified as experimental_omics_genetic_or_mechanistic
# based on cached xml_meta title/caption inspection (mixed or mis-bucketed by prior heuristic).
MANUAL_EXP_OVERRIDES = {
    ("batch4000", "15"): "caption_de_mrnas_mice_ova",
    ("batch4000", "55"): "caption_flow_cytometry_panel_and_degs",
    ("batch4000", "56"): "title_genetic_differences_onset_age",
    ("batch4000", "89"): "title_insilico_therapeutic_target_identification",
    ("batch4000", "94"): "title_insilico_therapeutic_target_identification",
    ("batch4000", "104"): "title_plaur_airway_epithelium_mechanistic",
    ("batch4000", "133"): "title_epithelial_gene_signature_trans_il6_and_stimulation_caption",
    ("batch4000", "193"): "title_gene_based_association_rare_variants",
    ("batch4000", "202"): "title_il13_ferroptotic_death_epithelial_cells",
    ("batch4000", "260"): "caption_deseq2_ilc2_differential_gene_expression",
    ("batch4000", "261"): "caption_deseq2_ilc2_differential_gene_expression",
    ("batch4000", "318"): "title_circulating_micrornas_bronchodilator_response",
    ("batch4000", "323"): "title_oral_mycobiome",
    ("batch4000", "349"): "title_pharmacometabolomics_breath_analysis",
    ("batch4000", "354"): "title_nasal_mycobiome",
    ("batch4000", "459"): "title_angiogenin_trna_fragments",
    ("batch4000", "514"): "title_mtor_signaling_airway_mucous_cell",
    ("batch4000", "526"): "title_genetics_occupational_asthma",
    ("batch4000", "531"): "title_guominkang_formula_eosinophilic_asthma_mechanistic",
    ("batch4000", "533"): "title_guominkang_formula_eosinophilic_asthma_mechanistic",
    ("batch4000", "539"): "title_asthma_endotypes_comorbidity_mapping_supp_data_11",
    ("batch4000", "542"): "title_asthma_endotypes_comorbidity_mapping_supp_data_1",
    ("batch4000", "543"): "title_asthma_endotypes_comorbidity_mapping_supp_data_2",
    ("batch4000", "544"): "title_asthma_endotypes_comorbidity_mapping_supp_data_3",
    ("batch4000", "545"): "title_asthma_endotypes_comorbidity_mapping_supp_data_4",
    ("batch4000", "546"): "title_asthma_endotypes_comorbidity_mapping_supp_data_5",
    ("batch4000", "554"): "title_pain_perception_genes_reverse_genetics",
    ("batch4000", "573"): "title_transcriptional_changes_immune_system",
    ("batch4000", "574"): "title_transcriptional_changes_immune_system",
    ("batch4000", "575"): "title_transcriptional_changes_immune_system",
    ("batch4000", "576"): "title_transcriptional_changes_immune_system",
    ("batch4000", "577"): "title_transcriptional_changes_immune_system",
    ("batch4000", "578"): "title_transcriptional_changes_immune_system",
    ("batch4000", "579"): "title_transcriptional_changes_immune_system",
    ("batch4000", "582"): "title_transcriptional_changes_immune_system_source_data",
    ("batch4000", "583"): "title_transcriptional_changes_immune_system",
    ("batch4000", "584"): "title_transcriptional_changes_immune_system",
    ("batch4000", "585"): "title_transcriptional_changes_immune_system",
    ("batch4000", "586"): "title_transcriptional_changes_immune_system",
    ("batch4000", "587"): "title_transcriptional_changes_immune_system",
    ("batch4000", "588"): "title_transcriptional_changes_immune_system",
    ("batch4000", "639"): "title_atf2_antioxidant_mechanistic",
    ("batch6000", "22"): "title_shared_genetic_comorbidity_asthma_hypertension",
    ("batch6000", "39"): "title_upper_airway_microbiota_source_data",
    ("batch6000", "64"): "title_88_variants_tcell_regulation_gwas",
    ("batch6000", "65"): "title_88_variants_tcell_regulation_source_data",
    ("batch6000", "184"): "title_transcriptional_chromatin_responses_rhinovirus",
    ("batch6000", "186"): "title_transcriptional_chromatin_responses_rhinovirus",
    ("batch6000", "187"): "title_transcriptional_chromatin_responses_rhinovirus",
    ("batch6000", "188"): "title_transcriptional_chromatin_responses_rhinovirus",
    ("batch6000", "281"): "title_high_dimensional_profiling_lymphoid_clusters",
    ("batch6000", "282"): "title_high_dimensional_profiling_lymphoid_clusters",
    ("batch6000", "303"): "caption_list_of_influenza_sequences",
    ("batch6000", "414"): "caption_degs_ova_vs_pbs",
    ("batch6000", "415"): "caption_degs_papain_vs_pbs",
    ("batch6000", "448"): "caption_hla_allele_associations",
    ("batch6000", "509"): "title_macrophage_polarization_gatm",
    ("batch6000", "514"): "caption_region_wide_eqtl_results",
    ("batch8000", "1"): "title_15lox_lipid_oxidation_source_data",
    ("batch8000", "35"): "title_neonatal_platelets_monocytes_mechanistic",
    ("batch8000", "48"): "title_tdp43_allergen_inflammation_source_data",
    ("batch8000", "59"): "title_genetic_and_epidemiological_vague_supp4",
    ("batch8000", "61"): "title_observational_and_genetic_vague_supp2",
    ("batch8000", "266"): "caption_gea_gene_sets",
    ("batch8000", "268"): "caption_gea_gene_sets",
    ("batch8000", "311"): "caption_list_of_candidate_genes",
    ("batch8000", "325"): "title_acute_asthma_ignorome_gene_networks",
    ("batch8000", "349"): "mixed_caption_includes_table_s4_il13_in_vitro_stimulation_signature_and_figs",
    ("batch8000", "364"): "caption_complete_list_of_identified_proteins",
    ("batch8000", "365"): "caption_sequence_variant_associations_il33",
    ("batch8000", "366"): "caption_sequence_variant_associations_il1rl1",
    ("batch8000", "384"): "caption_biocarta_pathways_proteins",
    ("batch8000", "385"): "caption_multimorbidity_associated_genes",
    ("batch8000", "455"): "caption_mendelian_randomisation_data",
}

MANUAL_IPD_OVERRIDES = {
    ("batch4000", "207"): "caption_supporting_data_values_unchecked_granularity",
    ("batch4000", "294"): "nhanes_cross_sectional_csv_7.7mb_likely_participant_dataset",
    ("batch4000", "299"): "nhanes_cross_sectional_csv_1.0mb_likely_participant_dataset",
    ("batch4000", "312"): "caption_s1_dataset_xlsx_5.2mb",
    ("batch4000", "527"): "caption_data_base_validation_study_2.5mb",
    ("batch4000", "642"): "caption_s1_data_study_dataset_csv",
    ("batch6000", "10"): "caption_data_s1_raw_data_9.5mb",
    ("batch6000", "20"): "caption_s1_dataset_minimal_anonymised_dataset_csv",
    ("batch6000", "284"): "caption_s1_dataset_lateral_flow_evaluation",
    ("batch6000", "460"): "caption_s1_data_panel_study_asthmatics",
    ("batch8000", "299"): "caption_s1_dataset_prevalence_survey_7.4mb",
    ("batch8000", "391"): "caption_s1_dataset_full_imputed_dataset_20.4mb",
    ("batch8000", "507"): "caption_s1_data_birth_cohort_analysis_data",
}

MANUAL_AMBIGUOUS_OVERRIDES = {
    ("batch4000", "23"): "vague_caption_click_here_only",
    ("batch4000", "70"): "vague_caption_source_data_only_and_tcell_study",
    ("batch4000", "109"): "vague_caption_click_here_only",
    ("batch4000", "222"): "vague_caption_supplementary_material_1_protocol",
    ("batch4000", "232"): "vague_caption_supplementary_material_1",
    ("batch4000", "329"): "vague_caption_source_data_only_trial",
    ("batch4000", "449"): "vague_caption_supplementary_material_2",
    ("batch6000", "423"): "vague_caption_supplementary_material_only_1.8mb",
    ("batch6000", "435"): "vague_caption_click_here_only",
    ("batch6000", "553"): "vague_caption_click_here_only_uk_biobank",
    ("batch8000", "13"): "non_clinical_environmental_dust_source_data_fig1",
    ("batch8000", "15"): "non_clinical_environmental_dust_source_data_fig3",
    ("batch8000", "16"): "non_clinical_environmental_dust_source_data_fig4",
    ("batch8000", "17"): "non_clinical_environmental_dust_source_data_fig5",
    ("batch8000", "19"): "empty_caption_cross_sectional_study_1.1mb",
    ("batch8000", "60"): "vague_caption_source_data_only_2.8mb",
    ("batch8000", "63"): "vague_caption_supplementary_material_2_umbrella_review",
    ("batch8000", "105"): "vague_caption_supplementary_material_2_cohort",
    ("batch8000", "113"): "vague_caption_supplementary_material_1_ml_dataset_2.7mb",
    ("batch8000", "174"): "empty_caption_ecological_maxent_modeling_4.0mb",
}


def load_xml_meta(batch: str, key: str, pmcid: str) -> tuple[str, str, str]:
    prefix = key.split("/")[0]
    leaf = key.split("/")[-1]
    meta_dir = SUPP_ROOT / batch / "scratch" / "xml_meta"
    mp = meta_dir / f"{prefix}.json"
    if not mp.exists():
        cands = sorted(meta_dir.glob(f"{pmcid}*.json"))
        if not cands:
            return "missing", "", ""
        mp = cands[0]
    data = json.loads(mp.read_text(encoding="utf-8"))
    title = re.sub(r"\s+", " ", str(data.get("title", ""))).strip()
    caps = []
    for s in data.get("supplements", []):
        if leaf in s.get("hrefs", []):
            txt = " | ".join(
                re.sub(r"\s+", " ", str(x)).strip()
                for x in (s.get("label", ""), s.get("caption", ""))
                if str(x).strip()
            )
            if txt and txt not in caps:
                caps.append(txt)
    cap = " || ".join(caps)[:400]
    return "cached", title[:260], cap


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    out_rows = []
    for batch in BATCHES:
        with open(SUPP_ROOT / batch / "status.csv", newline="", encoding="utf-8") as f:
            st_rows = [r for r in csv.DictReader(f) if r["triage_status"] == "skip_oversized"]
        for r in st_rows:
            item = r["item"]
            pmcid = r["pmcid"]
            key = r["key"]
            nbytes = r["bytes"]
            ext = Path(key).suffix.lower()
            prev_tc = r["article_topic_class"]
            xml_st, title, cap = load_xml_meta(batch, key, pmcid)
            pair = (batch, item)

            if ext not in (".xls", ".xlsx", ".csv"):
                cat, elig, reason = (
                    "unsupported_or_macro_format",
                    "no",
                    f"unsupported_extension_{ext}",
                )
            elif pair in SAFE_AGGREGATE_ALLOWLIST:
                cat, elig, reason = (
                    "size_only_eligible_within_static_limits",
                    "yes",
                    SAFE_AGGREGATE_ALLOWLIST[pair],
                )
            elif pair in MANUAL_IPD_OVERRIDES:
                cat, elig, reason = (
                    "individual_patient_or_risky",
                    "no",
                    MANUAL_IPD_OVERRIDES[pair],
                )
            elif pair in MANUAL_AMBIGUOUS_OVERRIDES:
                cat, elig, reason = (
                    "ambiguous_or_vague_caption",
                    "no",
                    MANUAL_AMBIGUOUS_OVERRIDES[pair],
                )
            elif pair in MANUAL_EXP_OVERRIDES:
                cat, elig, reason = (
                    "experimental_omics_genetic_or_mechanistic",
                    "no",
                    MANUAL_EXP_OVERRIDES[pair],
                )
            elif prev_tc == "experimental_omics_or_mr":
                cat, elig, reason = (
                    "experimental_omics_genetic_or_mechanistic",
                    "no",
                    "prior_topic_experimental_omics_or_mr_confirmed_by_xml_meta",
                )
            else:
                raise RuntimeError(f"Unadjudicated skip_oversized item: {batch} {item} {pmcid} {key}")

            out_rows.append(
                {
                    "batch": batch,
                    "item": item,
                    "pmcid": pmcid,
                    "key": key,
                    "bytes": nbytes,
                    "ext": ext,
                    "prev_topic_class": prev_tc,
                    "xml_meta_status": xml_st,
                    "article_title": title,
                    "supplement_caption": cap,
                    "category": cat,
                    "size_only_eligible": elig,
                    "reason": reason,
                }
            )

    if len(out_rows) != 426:
        raise RuntimeError(f"Expected 426 skip_oversized rows, got {len(out_rows)}")

    # Note: if retrieve_and_verify.py reclassifies an allowlisted workbook to
    # size_only_eligible_exceeds_static_limits after guard inspection, update
    # SAFE_AGGREGATE_ALLOWLIST classification accordingly.
    out_csv = out_dir / "adjudication_426.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(out_rows)

    print(f"Wrote {out_csv}: {len(out_rows)} rows")
    print("Categories:", dict(Counter(r["category"] for r in out_rows)))
    print("By batch:", dict(Counter(r["batch"] for r in out_rows)))
    print("xml_meta_status:", dict(Counter(r["xml_meta_status"] for r in out_rows)))
    print("Eligible items:", [(r["batch"], r["item"], r["pmcid"], r["bytes"], r["key"]) for r in out_rows if r["size_only_eligible"] == "yes"])


if __name__ == "__main__":
    main()
