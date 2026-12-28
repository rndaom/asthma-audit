"""Conservative safety-first triage of the 642 batch4000 table keys -> status.csv."""
import csv
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / "scratch"
MAX_WORKBOOK_BYTES = 150_000

ALLOWLIST = {
    6: "aggregate_clinical_hrct_lung_function_trajectory",
    7: "aggregate_clinical_hrct_scores_smokers",
    8: "aggregate_clinical_hrct_scores_nonsmokers",
    9: "aggregate_clinical_univariate_logistic_regression",
    10: "aggregate_clinical_lung_function_by_se_sensitization",
    11: "aggregate_clinical_univariate_logistic_regression_2yr",
    12: "aggregate_clinical_multivariate_logistic_regression",
    171: "aggregate_clinical_patient_characteristics_mct",
    248: "aggregate_clinical_biologics_effectiveness_4groups",
    249: "aggregate_clinical_biologics_adverse_reactions_4groups",
    277: "aggregate_epi_pregnancy_cohort_subgroup_by_age",
    278: "aggregate_epi_pregnancy_nested_case_control_matched",
    279: "aggregate_epi_pregnancy_nested_case_control_rhinitis_matched",
    280: "aggregate_epi_pregnancy_sensitivity_characteristics",
    281: "aggregate_trial_dupilumab_traverse_sae_teae_summary",
    282: "aggregate_trial_dupilumab_traverse_ada_incidence_summary",
    283: "aggregate_trial_dupilumab_traverse_nab_status_summary",
    284: "aggregate_trial_dupilumab_traverse_responder_analysis",
    295: "aggregate_meta_analysis_primary_study_extractions",
    333: "aggregate_epi_age_standardized_mortality_rate_by_sex",
    337: "aggregate_clinical_aco_cohort_characteristics",
    338: "aggregate_clinical_aco_characteristics_by_t2_markers",
    339: "aggregate_clinical_aco_medication_use_by_group",
    340: "aggregate_epi_tyg_covariates_asthma_risk",
    341: "aggregate_epi_tyg_asthma_complete_case_sensitivity",
    342: "aggregate_epi_fev1_tyg_association",
    343: "aggregate_epi_asthma_duration_tyg_association",
    344: "aggregate_epi_asthma_treatment_status_tyg_association",
    371: "aggregate_clinical_kas_lca_clusters_demographics",
    398: "aggregate_epi_india_occupational_asthma_deaths_2021",
    399: "aggregate_epi_india_occupational_asthma_asmr_2021",
    400: "aggregate_epi_india_occupational_asthma_dalys_2021",
    435: "aggregate_clinical_abo_variable_screening_cluster",
    436: "aggregate_clinical_abo_factor_analysis_rotation_matrix",
    437: "aggregate_clinical_abo_mca_categorical_variables",
    438: "aggregate_clinical_abo_included_vs_excluded_summary",
    439: "aggregate_clinical_abo_vs_asthma_vs_bronchiectasis_summary",
    440: "aggregate_clinical_abo_cluster_characteristics_training",
    441: "aggregate_clinical_abo_training_validation_summary",
    442: "aggregate_clinical_abo_training_vs_validation_comparison",
    443: "aggregate_clinical_abo_rehospitalization_characteristics",
    444: "aggregate_clinical_abo_annual_lung_function_changes",
    456: "aggregate_epi_childhood_wheeze_risk_factors_2022",
    457: "aggregate_epi_air_quality_guideline_limits",
    458: "aggregate_epi_seoul_air_pollutant_meteorological_summary",
}

MANUAL_EXP_SKIP_PMCIDS = {
    "PMC9903683": "gwas_multi_ancestry_meta_analysis",
    "PMC9709687": "includes_colonocyte_transcriptome_and_pathway_analysis",
    "PMC10186128": "pilot_virome_microbiota_bal_cytokine_study",
    "PMC10359643": "includes_in_vitro_and_mouse_experiments",
    "PMC10359649": "includes_immunohistochemical_wetlab_study",
    "PMC10668474": "gene_regulation_and_canonical_pathways_empty_caption",
    "PMC10643854": "snp_eqtl_mqtl_haploreg_genetics_tables",
    "PMC10823138": "primer_probe_tfo_sequences_knockout_mice",
    "PMC10823139": "primer_sequences_and_ova_mouse_model",
    "PMC11791367": "rt_pcr_primers",
    "PMC9709688": "metabolite_analysis_tables",
    "PMC11953320": "mendelian_randomization_and_bioinformatics",
    "PMC10757619": "mendelian_randomization_and_mediation",
}

EXP_TITLE_RE = re.compile(
    r"\b(?:rnaseq|rna-seq|scrna|sc-rna|single[- ]cell|transcriptom\w*|proteom\w*|metabolom\w*|"
    r"microbiom\w*|metagenom\w*|16s\s*rrna|gwas|genome[- ]wide|mendelian randomization|"
    r"differentially expressed|\bdeg\b|\bdegs\b|mrna|mirna|lncrna|circrna|chip-seq|atac-seq|"
    r"methylation|epigenom\w*|in vitro|cell line|murine|mouse|mice|rodent|rat model|animal model|"
    r"zebrafish|ova[- ]induced|ovalbumin|xenograft|western blot|pcr|flow cytometry|"
    r"molecular docking|network pharmacology|bioinformatic\w*|gene expression|wgcna|immune infiltration|"
    r"single[- ]nucleotide|snp|whole[- ]exome|multi[- ]omics|lipidom\w*|glycom\w*|multiomics)\b",
    re.I,
)

CLIN_TITLE_RE = re.compile(
    r"\b(?:randomized|randomised|clinical trial|cohort|cross[- ]sectional|case[- ]control|"
    r"observational|systematic review|meta[- ]analysis|network meta|survey|registry|epidemiolog\w*|"
    r"prevalence|incidence|mortality|exacerbation\w*|hospitaliz\w*|hospitalis\w*|emergency department|"
    r"real[- ]world|biologic\w*|dupilumab|omalizumab|mepolizumab|benralizumab|tezepelumab|"
    r"reslizumab|budesonide|fluticasone|formoterol|salmeterol|tiotropium|montelukast|"
    r"corticosteroid\w*|bronchodilator\w*|inhaler\w*|adherence|guideline\w*|spirometry|fev1|"
    r"safety|efficacy|effectiveness|cost[- ]effective\w*|quality of life|asthma control|"
    r"childhood asthma|pediatric asthma|adult asthma|severe asthma|allergic asthma|"
    r"diagnostic|prognostic|prediction model|vaccination|vaccine|covid-19|pregnancy|pregnant|"
    r"phenotypes|elderly asthma|air pollution|burden of asthma|occupational asthma|lung function)\b",
    re.I,
)

RISKY_CAP_RE = re.compile(
    r"\b(?:raw data|individual[- ]participant|individual[- ]patient|patient[- ]level|ipd\b|"
    r"case list|line list|subject[- ]level|source data|dataset|data set|microdata|"
    r"participant[- ]level|de[- ]?identified|anonymized|anonymised|questionnaire responses|"
    r"primer|antibod\w*|gene list|differential\w*|enrichment|go term|kegg|pathway|"
    r"otu|asv|taxon|taxa|species|genus|probe|variant|locus|loci|snp|instrumental variable|"
    r"metabolite|protein list|peptide|compound|target gene|docking|binding energy|"
    r"fasta|fastq|vcf|bam|matrix|count matrix|expression matrix|normalized counts|"
    r"codebook|dictionary|per[- ]patient|individual values|unaggregated|raw values|"
    r"raw measurements|individual scores)\b",
    re.I,
)


def classify_topic(pmcid, title, abstract):
  if pmcid in MANUAL_EXP_SKIP_PMCIDS:
    return "experimental_omics_or_mr"
  if EXP_TITLE_RE.search(title):
    return "experimental_omics_or_mr"
  text = f"{title} {abstract[:800]}"
  if re.search(r"\b(?:systematic review|meta[- ]analysis|network meta)\b", text, re.I):
    return "evidence_synthesis"
  if re.search(r"\b(?:randomized|randomised|clinical trial|phase\s+[1234i]+)\b", text, re.I):
    return "clinical_trial"
  if EXP_TITLE_RE.search(abstract[:600]) and not re.search(
      r"\b(?:randomized|randomised|cohort|survey|meta[- ]analysis)\b", title, re.I
  ):
    return "experimental_omics_or_mr"
  if CLIN_TITLE_RE.search(title):
    return "clinical_or_epidemiologic"
  return "other_or_unclear"


def match_caption(key_name, supps):
  stem = Path(key_name).stem.lower()
  fname = key_name.lower()
  for s in supps:
    hrefs_l = [h.lower() for h in s.get("hrefs", [])]
    if any(fname in h or h.endswith("/" + fname) or h == fname for h in hrefs_l):
      return s
  for s in supps:
    hrefs_l = [h.lower() for h in s.get("hrefs", [])]
    txt_l = (s.get("text", "") + " " + s.get("label", "")).lower()
    if any(stem in h for h in hrefs_l) or (len(stem) >= 6 and stem in txt_l):
      return s
  return None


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
    topic = classify_topic(pmcid, title, abstract) if info.get("http_status") == 200 else "unknown_xml_unavailable"
    cap = match_caption(fname, info.get("supplements", [])) if info.get("http_status") == 200 else None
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
    elif item in (223, 224):
      triage = "skip_vague_caption"
      reason = "manual_review_vague_table_number_only_caption"
    elif item == 136:
      triage = "skip_vague_caption"
      reason = "manual_review_combined_codes_and_classifier_feature_values"
    elif item in (140, 141):
      triage = "skip_risky_or_individual_data_cue"
      reason = "article_title_states_ipd_network_meta_analysis"
    elif topic == "other_or_unclear":
      triage = "skip_topic_unclear"
      reason = "article_topic_not_positively_clinical_epi_or_sr"
    elif not cap:
      triage = "skip_missing_caption"
      reason = "filename_not_matched_in_xml_supplements"
    elif len(cap.get("caption", "").strip()) < 10 and len(cap.get("text", "").strip()) < 20:
      triage = "skip_vague_caption"
      reason = "caption_empty_or_too_short"
    elif RISKY_CAP_RE.search(cap_text):
      triage = "skip_risky_or_individual_data_cue"
      reason = f"risky_cue:{RISKY_CAP_RE.search(cap_text).group(0).lower()}"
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
