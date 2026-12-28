"""Conservative content-first safety triage of the 675 batch10000 table keys -> status.csv."""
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

# Strictly aggregate clinical, epidemiologic, trial, and meta-analysis tables
# positively verified from cached XML titles and captions. Zero omics, zero IPD,
# zero vague captions.
ALLOWLIST = {
    126: "aggregate_meta_analysis_dupilumab_113_safety_outcomes",
    127: "aggregate_meta_analysis_omalizumab_61_safety_outcomes",
    201: "aggregate_epi_wheezing_hosp_under2_characteristics",
    202: "aggregate_epi_wheezing_autoimmune_risk",
    203: "aggregate_epi_bronchiolitis_asthma_autoimmune",
    204: "aggregate_epi_wheezing_autoimmune_lag_times",
    353: "aggregate_clinical_ait_premedication_patterns",
    395: "aggregate_epi_local_census_2020_demographics",
    397: "aggregate_clinical_enrollment_logreg_adults",
    398: "aggregate_clinical_enrollment_logreg_children",
    472: "aggregate_clinical_scit_anaphylaxis_characteristics",
    525: "aggregate_epi_korean_children_ar_risk_factors",
    601: "aggregate_clinical_pediatric_rvev_coinfection_tables",
}

MANUAL_EXP_SKIP_PMCIDS = {
    "PMC11257407": "in_silico_drug_binding_affinity",
    "PMC11293579": "exome_wide_variant_phasing_cox_genetics",
    "PMC11331193": "tnfsf11_hdm_airway_remodeling_mechanistic",
    "PMC11450440": "nets_biomarker_deg_kegg_mechanistic",
    "PMC11527443": "il13_cftr_ionocytes_mechanistic_source_data",
    "PMC11866971": "bcl11b_chipseq_dna_binding_genetics",
    "PMC11932694": "ormdl3_qpcr_primers_mechanistic",
    "PMC11982641": "mirna_profiling_kegg_go_enrichment",
    "PMC12141180": "adcy1_camp_signaling_mechanistic",
    "PMC12333954": "hsp70_il33_chaperone_mechanistic",
    "PMC12393767": "mycoplasma_biofilm_mass_in_vitro",
    "PMC12511793": "il17d_ova_geo_primers_mechanistic",
    "PMC12667001": "genome_wide_cross_trait_genetics",
    "PMC12789939": "barley_amylase_trypsin_inhibitor_genetics",
    "PMC12800436": "inflammatory_blood_proteins_proteomics",
    "PMC12960235": "metabolites_exposure_association_tables",
    "PMC13066099": "beta_tryptase_molecular_inhibition",
    "PMC13138987": "pollen_evs_airway_inflammation_mechanistic",
    "PMC13158224": "endophytic_microorganisms_its_16s",
    "PMC13212748": "tim3_agonist_ilc2_mechanistic",
    "PMC13256266": "single_cell_sequencing_cluster_markers",
    "PMC13385906": "kinin_receptor_molecular_mechanisms",
    "PMC13569704": "il22_gene_signature_dupilumab",
}

MANUAL_RISKY_ITEMS = {
    6, 7, 8, 15, 16, 17, 18, 19, 20, 107, 251, 327, 328, 350, 390, 393,
    396, 399, 424, 425, 454, 455, 456, 463, 467, 520, 527, 592, 637,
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
