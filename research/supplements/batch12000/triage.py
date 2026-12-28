"""Conservative content-first safety triage of the 601 batch12000 table keys -> status.csv."""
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
    36: "aggregate_clinical_eq5d_by_age_sex_1799",
    37: "aggregate_clinical_cc_vs_rucc_comparison",
    38: "aggregate_clinical_eq5d_by_symptoms_labs",
    44: "aggregate_meta_analysis_comorbidity_treatment_interactions",
    45: "aggregate_meta_analysis_biomarker_interactions",
    46: "aggregate_meta_analysis_random_effects_lt4_trials",
    69: "aggregate_clinical_crs_endotypes_demographics",
    70: "aggregate_clinical_crs_famd_coordinates",
    71: "aggregate_clinical_crs_cluster_profiles",
    72: "aggregate_clinical_crs_lund_mackay_correlations",
    80: "aggregate_epi_construction_job_dist_building",
    81: "aggregate_epi_construction_job_dist_civil",
    82: "aggregate_epi_construction_job_dist_plant",
    83: "aggregate_epi_construction_job_dist_landscape",
    84: "aggregate_epi_construction_job_dist_specialized",
    296: "aggregate_clinical_scca1_scca2_by_group",
    297: "aggregate_clinical_scca1_scca2_by_age",
    529: "aggregate_clinical_pediatric_rhinitis_characteristics",
    530: "aggregate_clinical_pediatric_rhinitis_famd_coordinates",
    585: "aggregate_epi_atopic_migraine_by_age",
    586: "aggregate_epi_atopic_migraine_by_sex",
    587: "aggregate_epi_atopic_migraine_followup_duration",
}

MANUAL_EXP_SKIP_PMCIDS = {
    "PMC10016717": "equine_macrophage_assay_raw_data",
    "PMC10079514": "mast_cell_anaphylaxis_mechanistic",
    "PMC10167379": "pcr_array_raw_data",
    "PMC10570783": "nasal_transcriptome_epigenome_deg_ml",
    "PMC10721146": "foxp3_ryr2_mechanistic_source_data",
    "PMC10726700": "tfh2_cells_antibodies_mechanistic",
    "PMC8455950": "shared_genetic_liability_gwas",
    "PMC8527048": "ormdl3_lipid_mechanistic",
    "PMC8545059": "milk_hmos_cytokines_metabolites",
    "PMC8939353": "daycare_mycobiome_sequencing",
    "PMC9066005": "phospho_kinase_mechanistic_profiles",
    "PMC9090255": "atgl_lipid_catabolism_mechanistic",
    "PMC9106177": "quantitative_glycoproteomics_peptides",
    "PMC9226158": "genetic_risk_factors_gwas",
    "PMC9418802": "vaginal_bacteria_genome_ani",
    "PMC9432766": "genotype_to_phenotype_predictions",
    "PMC9671383": "genetic_correlation_heritability_tables",
    "PMC9706205": "mait_cells_antibodies_list",
    "PMC9762597": "bionic_sensor_voltage_experiments",
    "PMC9839451": "spurious_transcription_source_data",
    "PMC9882901": "farm_dust_airway_inflammation_mechanistic",
    "PMC9903818": "gbmi_gwas_polygenic_risk_scores",
}

MANUAL_RISKY_ITEMS = {
    6, 137, 156, 169, 171, 235, 253, 271, 353, 366, 437, 469, 518,
}

MANUAL_NO_AGGREGATE_ITEMS = {
    78, 79, 127, 477,
}

VAGUE_CAP_RE = re.compile(
    r"^\s*(supplementary\s+(material|data|table|file|information)\s*[\d\-–]*\.?|"
    r"additional file\s*\d*\.?|table\s*s?\d+\.?|multimedia component\s*\d*|"
    r"source data.*|click here.*|appendix\s*s?\d*.*)?\s*$",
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
    topic = (
        "experimental_omics_or_mr"
        if pmcid in MANUAL_EXP_SKIP_PMCIDS
        else bt.classify_topic(pmcid, title, abstract)
        if info.get("http_status") == 200
        else "unknown_xml_unavailable"
    )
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
      reason = "non_quantitative_classification_definition_or_equipment_list"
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
