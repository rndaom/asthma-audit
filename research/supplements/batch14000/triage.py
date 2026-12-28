"""Conservative content-first safety triage of the 539 batch14000 table keys -> status.csv."""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
SUP = HERE.parent
SCRATCH = HERE / "scratch"
MAX_STATIC_COMPRESSED_BYTES = 5_000_000

sys.path.insert(0, str(SUP / "batch4000"))
import triage as bt  # noqa: E402

ALLOWLIST = {
    131: "aggregate_clinical_feno_device_correlations",
    132: "aggregate_clinical_feno_analyzer_comparisons",
    271: "aggregate_clinical_chronic_cough_causes_1822",
    272: "aggregate_clinical_chronic_cough_group_comparisons",
    273: "aggregate_clinical_chronic_cough_single_cause",
    274: "aggregate_clinical_chronic_cough_smoking_status",
    298: "aggregate_epi_ar_sensitization_severity",
    299: "aggregate_epi_ar_sensitization_duration",
    300: "aggregate_epi_ar_prevalence_7yo",
    378: "aggregate_clinical_mai_drug_inadequacy_distribution",
    379: "aggregate_clinical_prescribing_criteria_correlations",
    380: "aggregate_clinical_mai_score_by_explicit_criteria",
    381: "aggregate_clinical_inappropriate_prescribing_factors",
    407: "aggregate_epi_knhanes_cc_eq5d_weighted",
    408: "aggregate_epi_knhanes_elderly_cc_by_sex",
    409: "aggregate_epi_knhanes_eq5d_univariate_regression",
    410: "aggregate_epi_knhanes_eq5d_multivariate_regression",
    411: "aggregate_epi_knhanes_eq5d_domain_responses",
    412: "aggregate_epi_knhanes_cc_eq5d_2010_2012",
    464: "aggregate_epi_chp_allergic_mean_visits",
    465: "aggregate_epi_chp_allergic_rr_by_setting",
    466: "aggregate_epi_chp_allergic_rr_quasipoisson",
    467: "aggregate_epi_chp_allergic_rr_age_sex",
    475: "aggregate_clinical_nsaid_immediate_reactions",
    476: "aggregate_clinical_igg_deficiency_asthma_severity",
    477: "aggregate_clinical_ar_scores_baseline_wk4",
    478: "aggregate_clinical_ar_score_change_correlations",
}

MANUAL_CLINICAL_PMCIDS = {
    "PMC6082813",
    "PMC6761072",
    "PMC6875475",
    "PMC7783204",
    "PMC7840864",
    "PMC7840874",
    "PMC7840878",
}

MANUAL_EXP_SKIP_PMCIDS = {
    "PMC5761851": "drug_discovery_kinase_biomap_panel",
    "PMC6658403": "crs_immunologic_pca_biomarkers",
    "PMC6761071": "dna_methylation_cpg_epigenetics",
    "PMC6997289": "gut_metagenome_shotgun_sequencing",
    "PMC7224991": "trpm8_gene_expression_correlation",
    "PMC7224999": "bacterial_ev_metagenome_reads_markers",
    "PMC7346992": "mirna_th2_primers_experimental",
    "PMC7492511": "il22_type2_immune_pca_experimental",
    "PMC7644002": "phewas_gwas_mendelian_randomization",
    "PMC7899647": "treg_il2_il4_cytokine_source_data",
    "PMC8320593": "copd_plasma_proteomics_biomarkers",
}

MANUAL_RISKY_ITEMS = {
    12, 17, 73, 74, 92, 93, 128, 375, 457,
}

MANUAL_NO_AGGREGATE_ITEMS = {
    461, 462, 463,
}

VAGUE_CAP_RE = re.compile(
    r"^\s*(supplementary\s+(material|data|table|file|information|appendix)\s*[\d\-–]*\.?|"
    r"additional file\s*\d*\.?|table\s*s?\d+\.?|s\d+\s+(file|table|data|appendix)\.?|"
    r"multimedia component\s*\d*|source data.*|click here.*|appendix\s*s?\d*.*)?\s*$",
    re.I,
)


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
    if pmcid in MANUAL_EXP_SKIP_PMCIDS:
      topic = "experimental_omics_or_mr"
    elif pmcid in MANUAL_CLINICAL_PMCIDS:
      topic = "clinical_or_epidemiologic"
    elif info.get("http_status") == 200:
      topic = bt.classify_topic(pmcid, title, abstract)
    else:
      topic = "unknown_xml_unavailable"

    cap = bt.match_caption(fname, info.get("supplements", [])) if info.get("http_status") == 200 else None
    cap_matched = "yes" if cap else "no"
    cap_text = f"{cap.get('label', '')} {cap.get('caption', '')} {cap.get('text', '')}".strip() if cap else ""

    if item in ALLOWLIST:
      assert info.get("http_status") == 200, f"item {item} xml not 200"
      assert nbytes <= MAX_STATIC_COMPRESSED_BYTES, f"item {item} exceeds static byte cap"
      assert cap_matched == "yes", f"item {item} missing caption"
      triage = "selected_safe_aggregate"
      reason = ALLOWLIST[item]
    elif info.get("http_status") != 200 or info.get("parse_error"):
      triage = "skip_xml_unavailable"
      reason = f"s3_xml_{xml_st}"
    elif ext not in (".xls", ".xlsx", ".csv", ".tsv"):
      triage = "skip_unsupported_extension"
      reason = f"ext_{ext}"
    elif pmcid in MANUAL_EXP_SKIP_PMCIDS:
      triage = "skip_experimental_omics_or_mr"
      reason = MANUAL_EXP_SKIP_PMCIDS[pmcid]
    elif topic == "experimental_omics_or_mr":
      triage = "skip_experimental_omics_or_mr"
      reason = "experimental_wetlab_animal_omics_gwas_or_mr"
    elif item in MANUAL_RISKY_ITEMS:
      triage = "skip_risky_or_individual_data_cue"
      reason = "dataset_raw_or_participant_level_cue"
    elif item in MANUAL_NO_AGGREGATE_ITEMS:
      triage = "skip_no_aggregate_cue"
      reason = "non_clinical_regional_reference_or_station_list"
    elif nbytes > MAX_STATIC_COMPRESSED_BYTES:
      triage = "skip_oversized"
      reason = f"bytes_{nbytes}_gt_{MAX_STATIC_COMPRESSED_BYTES}_static_reader_limit"
    elif not cap:
      triage = "skip_missing_caption"
      reason = "filename_not_matched_in_xml_supplements"
    elif VAGUE_CAP_RE.match(cap.get("caption", "")):
      triage = "skip_vague_caption"
      reason = "caption_empty_or_generic_label_only"
    elif bt.RISKY_CAP_RE.search(cap_text):
      triage = "skip_risky_or_individual_data_cue"
      reason = f"risky_cue:{bt.RISKY_CAP_RE.search(cap_text).group(0).lower()}"
    elif topic == "other_or_unclear":
      triage = "skip_topic_unclear"
      reason = "article_topic_not_positively_clinical_epi_or_sr"
    else:
      triage = "skip_no_aggregate_cue"
      reason = "not_selected_conservative_content_gate"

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
  print("TRIAGE:", dict(Counter(r[7] for r in out_rows)))
  sel = [r for r in out_rows if r[7] == "selected_safe_aggregate"]
  print(f"SELECTED: {len(sel)} files across {len({r[1] for r in sel})} PMCIDs, {sum(r[3] for r in sel):,} bytes")


if __name__ == "__main__":
  main()
