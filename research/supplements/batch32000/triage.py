"""Conservative content-first safety triage of the 3 batch32000 table keys -> status.csv."""
import csv
import json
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

ALLOWLIST = {}

MANUAL_EXP_SKIP_PMCIDS = {
    "PMC10284065": "gwas_chronic_sputum_uk_biobank_genetics",
}

MANUAL_VAGUE_SKIP_PMCIDS = {
    "PMC10578710": "caption_empty_and_vague_original_data_statistics_cue",
    "PMC10884267": "caption_generic_and_unverified_all_data_code_workbook",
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
    if pmcid in MANUAL_EXP_SKIP_PMCIDS:
      topic = "experimental_omics_or_mr"
    elif info.get("http_status") == 200:
      topic = bt.classify_topic(pmcid, title, abstract)
    else:
      topic = "unknown_xml_unavailable"

    cap = bt.match_caption(fname, info.get("supplements", [])) if info.get("http_status") == 200 else None
    cap_matched = "yes" if cap else "no"
    cap_txt = cap.get("caption", "").strip() if cap else ""

    if item in ALLOWLIST:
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
    elif pmcid in MANUAL_VAGUE_SKIP_PMCIDS:
      triage = "skip_vague_caption"
      reason = MANUAL_VAGUE_SKIP_PMCIDS[pmcid]
    elif topic == "experimental_omics_or_mr":
      triage = "skip_experimental_omics_or_mr"
      reason = "experimental_wetlab_animal_omics_gwas_or_mr"
    elif nbytes > MAX_STATIC_COMPRESSED_BYTES:
      triage = "skip_oversized"
      reason = f"bytes_{nbytes}_gt_{MAX_STATIC_COMPRESSED_BYTES}_static_reader_limit"
    elif not cap_txt:
      triage = "skip_vague_caption"
      reason = "caption_empty_in_pmc_xml"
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
