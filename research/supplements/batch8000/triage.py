"""Conservative safety-first triage of the 543 batch8000 table keys -> status.csv."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUP = HERE.parent
SCRATCH = HERE / "scratch"
MAX_WORKBOOK_BYTES = 150_000

sys.path.insert(0, str(SUP / "batch4000"))
import triage as bt  # noqa: E402

ALLOWLIST = {
    22: "aggregate_clinical_delphi_likert_distribution",
    25: "aggregate_clinical_snuh_study_characteristics",
    26: "aggregate_clinical_positive_probability_comparison",
    27: "aggregate_clinical_visits_by_trajectory_age_group",
    28: "aggregate_clinical_diagnoses_by_trajectory_age1",
    29: "aggregate_clinical_diagnoses_by_trajectory_age2",
    30: "aggregate_clinical_diagnosis_prediction_age2",
    31: "aggregate_clinical_diagnosis_prediction_age4",
    33: "aggregate_clinical_scit_hrqol_12mo_changes",
    34: "aggregate_clinical_hrqol_spearman_correlations",
    53: "aggregate_epi_climate_pollution_model_selection",
    156: "aggregate_epi_ad_psychiatric_outcomes_fdr",
    187: "aggregate_epi_yokkaichi_asthma_life_table",
    188: "aggregate_epi_hamilton_exposure_correlation_matrix",
    189: "aggregate_epi_hamilton_exposure_model_results",
    239: "aggregate_epi_temperature_adult_ed_asthma_ors",
    273: "aggregate_trial_vilanterol_demographics_by_country",
    274: "aggregate_trial_vilanterol_pef_change_week12",
    275: "aggregate_trial_vilanterol_gac_responder_analysis",
    323: "aggregate_trial_quilizumab_fev1_week12",
    324: "aggregate_trial_quilizumab_fev1_week36",
    327: "aggregate_epi_wsas_crude_ors_asthma_rhinitis_eczema",
    328: "aggregate_epi_wsas_adjusted_risk_factors",
    476: "aggregate_clinical_fev1_trajectory_missing_data",
    477: "aggregate_clinical_trajectory_other_medications",
    478: "aggregate_clinical_trajectory_sputum_cell_patterns",
    479: "aggregate_clinical_trajectory_characteristics_2645",
    483: "aggregate_epi_cas_cluster_comparisons",
    484: "aggregate_epi_cas_cluster_wheeze_predictors",
    512: "aggregate_epi_pediatric_asthma_prevalence_age_sex",
    513: "aggregate_epi_pediatric_asthma_visit_patterns",
    514: "aggregate_epi_pediatric_asthma_test_performance",
    515: "aggregate_epi_pediatric_asthma_med_proportions",
    516: "aggregate_epi_pediatric_asthma_med_counts",
    517: "aggregate_epi_pediatric_asthma_direct_medical_costs",
    526: "aggregate_trial_vitd3_adverse_health_events",
    540: "aggregate_clinical_tbs_predictors_severe_asthma",
    541: "aggregate_clinical_severe_asthma_characteristics_ics",
}

MANUAL_EXP_SKIP_PMCIDS = {
    "PMC13318034": "metabolomics_association_and_mediation",
    "PMC13668400": "bacterial_species_sequencing_abundance",
    "PMC13792213": "proteomics_protein_tables",
    "PMC3305349": "oxylipin_metabolite_list",
    "PMC3408345": "kegg_promoter_interferon_gene_lists",
    "PMC3602113": "cd14_tlr_genetic_association_review",
    "PMC3653682": "genetic_association_tables",
    "PMC4769846": "asthma_gene_expression_cd4_tcells",
    "PMC5142415": "chemokine_elisa_protein_study",
    "PMC5333864": "hla_g_primers_and_plasmids",
    "PMC5424369": "microbiome_sequencing_study",
    "PMC5789405": "mouse_microbiome_pathway_study",
    "PMC5887908": "mouse_cytokine_study",
    "PMC5995932": "gene_sequencing_tables",
    "PMC6182193": "differential_metabolites_tables",
    "PMC6241046": "periostin_cytokine_gene_study",
}


def main():
  rows = list(csv.DictReader((HERE / "batch.csv").open(newline="", encoding="utf-8")))
  idx = json.loads((SCRATCH / "xml_index.json").read_text(encoding="utf-8"))

  out_rows = []
  for r in rows:
    item = int(r["item"])
    pmcid = r["pmcid"]
    key = r["key"]
    nbytes = int(r["bytes"])
    prefix = key.split("/")[0]
    fname = Path(key).name
    ext = Path(key).suffix.lower()
    info = idx.get(prefix, {})
    xml_st = str(info.get("http_status", "missing"))
    if info.get("parse_error"):
      xml_st = f"{xml_st}:{info['parse_error']}"

    title = info.get("title", "")
    abstract = info.get("abstract", "")
    topic = (
        "experimental_omics_or_mr"
        if pmcid in MANUAL_EXP_SKIP_PMCIDS
        else bt.classify_topic(pmcid, title, abstract)
        if info.get("http_status") == 200
        else "unknown_xml_unavailable"
    )
    cap = bt.match_caption(fname, info.get("supplements", [])) if info.get("http_status") == 200 else None
    cap_matched = "yes" if cap else "no"
    cap_text = f"{cap.get('label', '')} {cap.get('caption', '')} {cap.get('text', '')}" if cap else ""

    if item in ALLOWLIST:
      assert info.get("http_status") == 200, f"item {item} xml not 200"
      assert nbytes <= MAX_WORKBOOK_BYTES, f"item {item} oversized"
      assert cap_matched == "yes", f"item {item} missing caption"
      triage = "selected_safe_aggregate"
      reason = ALLOWLIST[item]
    elif info.get("http_status") != 200 or info.get("parse_error"):
      triage = "skip_xml_unavailable"
      reason = f"s3_xml_{xml_st}"
    elif ext not in (".xls", ".xlsx", ".csv", ".tsv"):
      triage = "skip_unsupported_extension"
      reason = f"ext_{ext}"
    elif nbytes > MAX_WORKBOOK_BYTES:
      triage = "skip_oversized"
      reason = f"bytes_{nbytes}_gt_{MAX_WORKBOOK_BYTES}"
    elif pmcid in MANUAL_EXP_SKIP_PMCIDS:
      triage = "skip_experimental_omics_or_mr"
      reason = MANUAL_EXP_SKIP_PMCIDS[pmcid]
    elif topic == "experimental_omics_or_mr":
      triage = "skip_experimental_omics_or_mr"
      reason = "experimental_wetlab_animal_omics_gwas_or_mr"
    elif item in (303, 329, 381, 394, 453, 458, 506):
      triage = "skip_risky_or_individual_data_cue"
      reason = "dataset_or_raw_data_file"
    elif item in (23, 24, 32, 153, 154, 155, 511, 524, 525):
      triage = "skip_no_aggregate_cue"
      reason = "non_quantitative_code_list_criteria_checklist_or_procedures"
    elif item in (18, 119, 197, 440, 480, 485):
      triage = "skip_vague_caption"
      reason = "manual_review_vague_table_number_only_caption"
    elif topic == "other_or_unclear":
      triage = "skip_topic_unclear"
      reason = "article_topic_not_positively_clinical_epi_or_sr"
    elif not cap:
      triage = "skip_missing_caption"
      reason = "filename_not_matched_in_xml_supplements"
    elif len(cap.get("caption", "").strip()) < 10 and len(cap.get("text", "").strip()) < 20:
      triage = "skip_vague_caption"
      reason = "caption_empty_or_too_short"
    elif bt.RISKY_CAP_RE.search(cap_text):
      triage = "skip_risky_or_individual_data_cue"
      reason = f"risky_cue:{bt.RISKY_CAP_RE.search(cap_text).group(0).lower()}"
    else:
      triage = "skip_no_aggregate_cue"
      reason = "not_selected_conservative_manual_gate"

    out_rows.append([item, pmcid, key, nbytes, xml_st, topic, cap_matched, triage, reason])

  with (HERE / "status.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow([
        "item", "pmcid", "key", "bytes", "xml_status",
        "article_topic_class", "caption_matched", "triage_status", "skip_or_select_reason",
    ])
    w.writerows(out_rows)

  print("TOTAL:", len(out_rows))
  print("UNIQUE_PMCIDS:", len({r[1] for r in out_rows}))
  print("UNIQUE_PREFIXES:", len({r[2].split("/")[0] for r in out_rows}))
  print("XML_STATUS:", dict(Counter(r[4] for r in out_rows)))
  print("TRIAGE:", dict(Counter(r[7] for r in out_rows)))
  sel = [r for r in out_rows if r[7] == "selected_safe_aggregate"]
  print(f"SELECTED: {len(sel)} files across {len({r[1] for r in sel})} PMCIDs, {sum(r[3] for r in sel):,} bytes")


if __name__ == "__main__":
  main()
