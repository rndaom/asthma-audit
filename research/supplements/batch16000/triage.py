"""Conservative content-first safety triage of the 186 batch16000 table keys -> status.csv."""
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
    20: "aggregate_meta_analysis_smoking_copd_summary",
    34: "aggregate_sr_childhood_pneumonia_included_studies",
    129: "aggregate_clinical_ar_management_survey_summary",
    133: "aggregate_epi_pneumococcal_antibody_gmc_summary",
    146: "aggregate_sr_nos_quality_cohort_studies",
    147: "aggregate_sr_nos_quality_case_control_studies",
    161: "aggregate_epi_self_reported_health_domain_associations",
}

MANUAL_CLINICAL_PMCIDS = {
    "PMC4962351",
}

MANUAL_EXP_SKIP_PMCIDS = {
    "PMC2592704": "defb1_promoter_haplotypes_genetics",
    "PMC2938835": "satb1_t_helper_cell_genetics",
    "PMC2982695": "herbs_ecp_interaction_experimental",
    "PMC3316597": "neuropeptide_s_receptor_molecular_evolution",
    "PMC3577498": "insulin_resistance_gene_text_mining",
    "PMC3989244": "h_pylori_epitopes_immunoinformatics",
    "PMC4076832": "airway_remodeling_gene_list_systems_bio",
    "PMC4221198": "aerd_exonic_snps_gwas",
    "PMC4407242": "preeclampsia_protein_network_associome",
    "PMC4444319": "mold_mycotoxin_cytokine_experimental",
    "PMC4569555": "mir146a_snp_genotyping",
    "PMC4752261": "fastggm_protein_network_algorithm",
    "PMC4801396": "mir708_hasm_deg_list",
    "PMC4830625": "tb_ldg_neutrophil_experimental",
    "PMC4839664": "bronchial_fibroblast_strain_experimental",
    "PMC4871444": "mite_allergen_bioaerosol_raw_sampling",
    "PMC5108086": "asd_deg_pathway_enrichment",
    "PMC5346144": "algal_wastewater_non_clinical",
    "PMC7111289": "rhinovirus_influenza_gene_lists",
}

MANUAL_RISKY_ITEMS = {
    64, 80, 107, 108, 109, 110, 113, 116, 130, 131, 132,
    134, 135, 136, 137, 138, 140, 145, 155, 158, 171,
}

MANUAL_NO_AGGREGATE_ITEMS = {
    66, 156,
}

VAGUE_CAP_RE = re.compile(
    r"^\s*(supplementary\s+(material|data|table|tables|file|information|appendix)\s*[\d\-–ivx]*\.?|"
    r"supplemental\s+(tables|data|file|material)\s*[\d\-–ivx]*\.?|"
    r"additional file\s*\d*\.?|table\s*s?\d+\.?|s\d+\s+(file|table|data|appendix)\.?|"
    r"multimedia component\s*\d*|source data.*|click here.*|appendix\s*s?\d*.*|"
    r"availability of data and materials\.?)?\s*$",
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
      reason = "non_quantitative_reference_or_code_list"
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
