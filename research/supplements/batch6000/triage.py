"""Conservative safety-first triage of the 560 batch6000 table keys -> status.csv."""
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
    14: "aggregate_meta_analysis_included_studies",
    36: "aggregate_clinical_kas_controller_medication_usage",
    129: "aggregate_clinical_ios_demographics",
    130: "aggregate_clinical_ios_cutoff_values",
    131: "aggregate_epi_cs_asthma_copd_matched_characteristics",
    132: "aggregate_epi_cs_asthma_copd_mortality_hrs",
    144: "aggregate_epi_uk_stepdown_baseline_characteristics",
    145: "aggregate_epi_uk_stepdown_sensitivity_exacerbation",
    146: "aggregate_epi_uk_stepdown_exacerbation_history",
    147: "aggregate_epi_uk_stepdown_time_effect",
    148: "aggregate_epi_uk_stepdown_escalation_percentages",
    149: "aggregate_epi_uk_stepdown_initiating_factors_aors",
    154: "aggregate_clinical_benralizumab_four_subgroup_baseline",
    159: "aggregate_clinical_zensokulog_characteristics",
    163: "aggregate_clinical_ask12_summary",
    190: "aggregate_clinical_kas_lda_cluster_variables",
    191: "aggregate_clinical_kas_cluster_inclusion_baseline",
    204: "aggregate_clinical_anti_il5_baseline_characteristics",
    205: "aggregate_clinical_anti_il5_biomarker_correlations",
    206: "aggregate_clinical_anti_il5_responder_comparison",
    223: "aggregate_clinical_sae_prognostic_factors_2yr",
    224: "aggregate_clinical_sae_roc_analysis_2yr",
    225: "aggregate_clinical_eosinophilic_vs_noneosinophilic_sae",
    226: "aggregate_clinical_sae_prognostic_factors_1yr",
    228: "aggregate_clinical_hemopexin_serum_biomarkers",
    229: "aggregate_clinical_airway_phenotypes_characteristics",
    230: "aggregate_clinical_airway_phenotypes_sputum",
    231: "aggregate_clinical_systemic_phenotypes_characteristics",
    232: "aggregate_clinical_systemic_phenotypes_sputum",
    233: "aggregate_clinical_systemic_biomarkers_diagnostic_value",
    234: "aggregate_clinical_systemic_biomarkers_unadjusted",
    235: "aggregate_clinical_systemic_biomarkers_adjusted",
    351: "aggregate_epi_korea_yearly_saba_use",
    354: "aggregate_epi_abo_psm_characteristics",
    355: "aggregate_epi_abo_severity_and_adherence",
    356: "aggregate_epi_abo_mortality_multivariate",
    379: "aggregate_trial_mobile_asthma_hospitalizations_ed",
    398: "aggregate_epi_korea_hru_inhaled_vs_oral",
    399: "aggregate_epi_korea_newly_treated_baseline",
    400: "aggregate_epi_korea_index_prescription_setting",
    401: "aggregate_epi_korea_followup_prescribing_patterns",
    426: "aggregate_epi_covid19_asthma_matched",
    427: "aggregate_epi_covid19_copd_matched",
    428: "aggregate_epi_covid19_asthma_aco_matched",
    429: "aggregate_epi_covid19_copd_aco_matched",
    430: "aggregate_epi_covid19_combined_oac_matched",
    493: "aggregate_epi_pm_school_absence_questionnaire_summary",
    494: "aggregate_epi_pm_school_absence_or_by_treatment_days",
    495: "aggregate_epi_pm_school_absence_or_by_treatment_median",
    496: "aggregate_epi_pm_school_absence_or_complex_days",
    497: "aggregate_epi_pm_school_absence_or_complex_median",
    515: "aggregate_epi_pskc_cohort_stratified_characteristics",
    516: "aggregate_epi_pskc_asthma_ar_by_ad_phenotype",
    517: "aggregate_epi_pskc_wheezing_trajectories",
    518: "aggregate_epi_pskc_ar_trajectories",
    519: "aggregate_epi_pskc_ige_eosinophils_by_ad_phenotype",
    520: "aggregate_epi_pskc_sensitization_by_ad_phenotype",
    521: "aggregate_epi_pskc_risk_factors_ad_phenotypes",
}

MANUAL_EXP_SKIP_PMCIDS = {
    "PMC6836544": "gene_snp_genotype_meta_analysis",
    "PMC7061160": "primer_sequences",
    "PMC7224990": "toxicological_in_vivo_sensitizer_review",
    "PMC7347000": "gwas_eqtl_transcriptomic_study",
    "PMC7680834": "recombinant_protein_expression_wetlab",
    "PMC7898719": "in_vitro_rat_pathway_study",
    "PMC8117288": "deg_transcription_factor_mouse_study",
    "PMC8255344": "differentially_expressed_mirna_sequencing",
    "PMC8914606": "knockout_mouse_rt_qpcr_primers",
    "PMC9117591": "proteomics_protein_abundance",
    "PMC9245194": "metabolomics_pathway_study",
    "PMC9353206": "microbiome_sequencing_review",
    "PMC9372629": "metabolomics_rnaseq_mouse_study",
    "PMC9523421": "murine_antibodies_target_genes",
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
    elif item == 153:
      triage = "skip_risky_or_individual_data_cue"
      reason = "manual_review_12_patient_individual_characteristics_list"
    elif item in (78, 227, 352, 353, 397):
      triage = "skip_no_aggregate_cue"
      reason = "non_quantitative_checklist_criteria_or_code_list"
    elif item in (387, 388, 449) or pmcid == "PMC9537443":
      triage = "skip_vague_caption"
      reason = "manual_review_vague_filename_or_table_number_only_caption"
    elif item == 220:
      triage = "skip_no_aggregate_cue"
      reason = "model_training_feature_procedures_list"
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
