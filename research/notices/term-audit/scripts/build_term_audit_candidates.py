#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE: Stage 1 full-corpus direct classifier census and
sensitivity-probe candidate queue builder for all 223,698 unique records in
.local/direct/.

Offline, Python 3 stdlib only. Requires no pre-existing scratch/ directory and
no network access. Matches scripts/screen.py deduplication and notice regex
identically.
"""

import csv
import gzip
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = REPO_ROOT / "research" / "notices" / "term-audit"
SCRATCH_DIR = OUT_DIR / "scratch"
DIRECT_DIR = REPO_ROOT / ".local" / "direct"
DATA_DIRECT_DIR = REPO_ROOT / "data" / "direct"
CHECKED_DATE = "2026-12-28"

# Exact screen.py regex
SCREEN_NOTICE_RE = re.compile(
    r"retract|corrigend|errat(?:um|a)\b|expressions? of concern|withdrawn|correct(?:ed|ion)\b",
    re.I,
)

# Probe A: structured bibliographic metadata
NON_STD_NOTICE_PUBTYPE_RE = re.compile(
    r"preprint[- ]?withdrawal|withdrawn|retract|errat|corrigend|expression.{0,20}concern|addendum|correction|republish|clarification|apology",
    re.I,
)
PROBE_A_NON_ERRATUM_RELS = {
    "retraction in", "retraction of",
    "expression of concern in", "expression of concern for",
    "retracted and republished in", "retracted and republished from",
    "retractedand republished in", "retractedand republished from",
    "republished in", "republished from",
    "update in", "update of",
    "partial retraction in", "partial retraction of",
    "withdrawal in", "withdrawal of",
}

# Probe B: English spelling/boundary gaps
PROBE_B_RE = re.compile(
    r"\bcorrections\b|\bcorrecting\b|\bwithdraw(?:al|s|ing)\b|"
    r"\bexpressions?\s+of\s+\w+\s+concern\b|"
    r"\b(?:statement|note|notice|editorial)\s+of\s+concern\b|"
    r"\berratums\b|\berratas\b|\bcorrigendums\b|"
    r"\beratum\b|\berrtaum\b|\bcorigendum\b|\bcorrigedum\b|"
    r"\bretrac[a-z]{0,5}on\b|\bcorrig[a-z]{0,6}\b|"
    r"\brectification\b|\bre-?publication\b|\brepublished\b|"
    r"\bduplicate\s+publication\b",
    re.I,
)
CLINICAL_WITHDRAWAL_RE = re.compile(
    r"\b(?:steroid|ics|laba|ocs|drug|nicotine|opioid|alcohol|caffeine|ventilator|"
    r"treatment|therapy|tizanidine|corticosteroid|prednisone|prednisolone|budesonide|"
    r"bronchodilator|medication|cannabis|benzodiazepine|morphine|heroin|cocaine|"
    r"smoking|tobacco|life[- ]support|mechanical\s+ventilation|ecmo|oxygen|"
    r"β2|beta[- ]?2|inhaled|oral|antihistamine|theophylline|montelukast|omalizumab|"
    r"dupilumab|mepolizumab|benralizumab|biologic|sedation|analgesia|morphin|"
    r"methadone|ethanol|substance|sedative|antidepressant|ssri|salbutamol|albuterol)"
    r"\s+withdrawal\b|"
    r"\bwithdrawal\s+(?:syndrome|symptoms?|trial|study|design|phase|period|effect|"
    r"of\s+(?:ics|ocs|steroid|corticosteroid|inhaled|oral|bronchodilator|treatment|"
    r"therapy|drug|medication|nicotine|opioid|alcohol|life|ventilator|mechanical|"
    r"laba|salmeterol|formoterol|budesonide|fluticasone|prednisone|prednisolone|"
    r"theophylline|montelukast|omalizumab|dupilumab|mepolizumab|beta))\b",
    re.I,
)

# Probe C: Multilingual notice terms
PROBE_C_LANG_RE = re.compile(
    r"\b(?:retrait|rectificatif|r[eé]tractation|"
    r"zur[uü]ckgezogen|zur[uü]ckziehung|berichtigung|widerruf|korrektur|"
    r"retirado|retractaci[oó]n|fe de erratas|correcci[oó]n|aclaraci[oó]n|"
    r"retrata[cç][aã]o|corre[cç][aã]o|"
    r"ritirato|ritiro|rettifica|correzione|"
    r"teruggetrokken|rectificatie|verbetering|"
    r"wycofanie|sprostowanie|"
    r"d[uü]zeltme|geri\s+[cç]ek\w*|"
    r"rettelse|r[aä]ttelse|tilbaketrek\w*|oikaisu)\b|"
    r"(?:撤回|撤稿|更正|勘误|訂正|撤銷|опроверж|исправлен|отзыв|정정|철회)",
    re.I,
)
PROBE_C_BRACKET_RE = re.compile(
    r"\[\s*(?:notice|note|addendum|corrections?|errat(?:um|a)|clarification|apology|retraction|withdrawn|republished|amendment)\b",
    re.I,
)

# Probe D: Preprint withdrawals & versions
PROBE_D_CUE_RE = re.compile(
    r"\b(?:withdraw\w*|retract\w*|remov\w*|amend\w*|replac\w*|correct\w*|errat\w*|corrig\w*|concern)\b",
    re.I,
)

# Probe E: In-place notices and editorial notes
PROBE_E_TITLE_RE = re.compile(
    r"(?:publisher|editor|editorial|author)[’']?s?\s+note\b|"
    r"\baddend(?:um|a)\b|\bamendment\b|\bclarification\b|\bapology\b|"
    r"\bstatement\s+of\s+(?:retraction|concern)\b|\beditorial\s+notice\b|"
    r"\bnotice\s+of\s+(?:removal|withdrawal|retraction|concern)\b|"
    r"\bduplicate\s+publication\b|\bremoved\b",
    re.I,
)
CLINICAL_REMOVAL_RE = re.compile(
    r"\b(?:surgical|bronchoscopic|allergen|pollen|co2|carbon\s+dioxide|hair|cat|pet|"
    r"smoke|dust|mold|mould|mucus|plug|foreign\s+body|polyp|tumor|tumour|mass|"
    r"tissue|lymph|tonsil|adenoid|tooth|teeth|implant|stent|catheter|tube|line|"
    r"thrombus|clot|fluid|effusion|air|nitric\s+oxide|ozone|particulate|pm2\.?5|"
    r"pollutant|metal|toxin|contaminant|waste|dye|pesticide|bacteria|virus|pathogen|"
    r"endotoxin|mite|dander|cockroach|biofilm|plaque|stone|calcul|organ|lung|lobe|"
    r"spleen|ovary|kidney|prostate|thyroid|uterus|bladder|cell|gene|receptor|"
    r"protein|histamine|ige|cytokine|eos|eosinophil|neutrophil|treg|water|moisture|"
    r"heat|fat|lipid|salt|drug|serum|plasma|blood|bioaerosol|formaldehyde|voc|odor|"
    r"odour|particulates|aerosol|fibrosis|scar|nail|skin|lesion|cyst|node|adenoma)"
    r"[- ]+(?:and\s+\w+\s+)?removed?\b|"
    r"\bremoved\s+(?:by|via|using|with|during|under|through|from\s+(?:the\s+)?(?:airway|lung|bronch|trachea|nose|nasal|sinus|blood|serum|plasma|water|air|body|skin|mouth|eye|ear|colon|stomach|tissue|patient|room|home|environment))\b",
    re.I,
)
PROBE_E_ABS_RE = re.compile(
    r"this\s+(?:article|paper|manuscript|preprint|study|review)\s+has\s+been\s+"
    r"(?:retracted|withdrawn|corrected|amended|removed|replaced|updated)\b|"
    r"(?:publisher|editor)[’']?s?\s+note\b|"
    r"expression\s+of\s+(?:serious\s+)?concern\b|"
    r"in-?place\s+correction\b|corrigendum\s+to\b|erratum\s+to\b|"
    r"\bretracted\s+by\b|\bwithdrawn\s+by\b",
    re.I,
)

# Probe F: Legacy MED (<=1999) terse/notice-like titles
PROBE_F_TITLE_RE = re.compile(
    r"\b(?:notice|note|disclaimer|apology|addend\w*|correct\w*|errat\w*|corrig\w*|"
    r"retrac\w*|withdraw\w*|amend\w*|repub\w*|reprint\w*|clarif\w*|rectif\w*|editorial)\b",
    re.I,
)


def norm_text(val):
    if val is None:
        return ""
    if isinstance(val, list):
        return " ".join(norm_text(x) for x in val)
    if isinstance(val, dict):
        return " ".join(norm_text(v) for v in val.values())
    return " ".join(re.sub(r"<[^>]+>", " ", str(val)).split())


def norm_doi(s):
    if not s:
        return ""
    s = s.strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s.strip()


def norm_pmcid(s):
    if not s:
        return ""
    m = re.search(r"PMC(\d+)", str(s).strip().upper())
    return f"PMC{m.group(1)}" if m else ""


def norm_key(s):
    if not s:
        return ""
    s = s.strip()
    if ":" in s:
        src, rid = s.split(":", 1)
        src = src.strip().upper()
        rid = rid.strip()
        if src == "PMID":
            src = "MED"
        return f"{src}:{rid}"
    return s


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def get_pub_types(rec):
    ptl = rec.get("pubTypeList")
    if isinstance(ptl, dict):
        pt = ptl.get("pubType", [])
        if isinstance(pt, list):
            return [str(x).strip() for x in pt if str(x).strip()]
        if pt:
            return [str(pt).strip()]
    raw = rec.get("pubType", "")
    return [str(raw).strip()] if raw else []


def get_comment_corrections(rec):
    ccl = rec.get("commentCorrectionList")
    if not isinstance(ccl, dict):
        return []
    cc = ccl.get("commentCorrection", [])
    if isinstance(cc, dict):
        return [cc]
    return cc if isinstance(cc, list) else []


def is_false_positive_disp(disp, subtype):
    d = (disp or "").lower()
    s = (subtype or "").lower()
    return (
        "false_positive" in d
        or d == "not_a_notice"
        or s in ("not_a_notice", "patent_or_non_notice")
    )


def load_prior_audits():
    """Load crosswalk metadata for all prior direct/master audits."""
    by_key = defaultdict(list)
    by_doi = defaultdict(list)
    by_pmcid = defaultdict(list)

    def add_entry(src_name, key, doi, pmcid, disp, subtype, relevance, extra_id=""):
        entry = {
            "source_table": src_name,
            "id": extra_id,
            "disposition": disp,
            "subtype": subtype,
            "relevance": relevance,
        }
        nk = norm_key(key)
        nd = norm_doi(doi)
        np = norm_pmcid(pmcid)
        if nk:
            by_key[nk].append(entry)
        if nd:
            by_doi[nd].append(entry)
        if np:
            by_pmcid[np].append(entry)

    # 1. master_notices_audit.csv
    p_master = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
    with open(p_master, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            pmid = (r.get("pmid") or "").strip()
            pmcid = (r.get("pmcid") or "").strip()
            key = f"MED:{pmid}" if pmid else (f"PMC:{pmcid}" if pmcid else "")
            add_entry(
                "master_notices_audit", key, r.get("doi", ""), pmcid,
                r.get("disposition", ""), r.get("index_status", ""),
                r.get("asthma_relevance", ""), r.get("source_row_id", ""),
            )
            # Also register linked notice/target key if present
            lk = norm_key(r.get("linked_notice_or_target_id", ""))
            ld = r.get("linked_notice_or_target_doi", "")
            if lk or ld:
                add_entry(
                    "master_linked", lk, ld, lk if lk.startswith("PMC:") else "",
                    r.get("disposition", ""), f"linked_of:{r.get('index_status','')}",
                    r.get("asthma_relevance", ""), r.get("source_row_id", ""),
                )

    # 2. reconciliation_master.csv & true_omissions_audited.csv
    for fn, tbl in [
        ("reconciliation/reconciliation_master.csv", "reconciliation_master"),
        ("reconciliation/true_omissions_audited.csv", "true_omissions_audited"),
    ]:
        with open(REPO_ROOT / "research" / "notices" / fn, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                key = f"{r.get('source','').strip()}:{r.get('record_id','').strip()}"
                add_entry(
                    tbl, key, r.get("doi", ""), r.get("pmcid", ""),
                    r.get("reconciliation_status", ""), r.get("notice_subtype", ""),
                    r.get("asthma_relevance", ""), r.get("recon_id", ""),
                )

    # 3. extension_dispositions.csv
    with open(REPO_ROOT / "research" / "notices" / "extension" / "extension_dispositions.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            key = f"{r.get('source','').strip()}:{r.get('record_id','').strip()}"
            add_entry(
                "extension_dispositions", key, r.get("doi", ""), r.get("pmcid", ""),
                r.get("disposition_group", ""), r.get("notice_subtype", ""),
                r.get("asthma_relevance", ""), r.get("ext_id", ""),
            )

    # 4. extension_next_dispositions.csv
    with open(REPO_ROOT / "research" / "notices" / "extension-next" / "extension_next_dispositions.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            key = f"{r.get('source','').strip()}:{r.get('record_id','').strip()}"
            add_entry(
                "extension_next_dispositions", key, r.get("doi", ""), r.get("pmcid", ""),
                r.get("disposition_group", ""), r.get("notice_subtype", ""),
                r.get("asthma_relevance", ""), r.get("ext_next_id", ""),
            )

    # 5. historical_recovery.csv
    with open(REPO_ROOT / "research" / "notices" / "historical" / "historical_recovery.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            key = f"{r.get('source','').strip()}:{r.get('record_id','').strip()}"
            add_entry(
                "historical_recovery", key, r.get("doi", ""), r.get("pmcid", ""),
                r.get("verified_disposition_group", ""), r.get("verified_notice_subtype", ""),
                r.get("asthma_relevance", ""), r.get("hist_id", ""),
            )

    # 6. research/relations/actions.csv & withdrawn_updates.csv (non-FP covered)
    rel_covered_keys = set()
    for fn in ("actions.csv", "withdrawn_updates.csv"):
        with open(REPO_ROOT / "research" / "relations" / fn, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                for col in ("target", "linked_record"):
                    k = norm_key(r.get(col, ""))
                    if k:
                        rel_covered_keys.add(k)

    # 7. relations_erratum_keys (Erratum in / Erratum for)
    rel_erratum_keys = set()
    with open(REPO_ROOT / "research" / "relations" / "actions.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            ev = (r.get("event") or "").strip().lower()
            if "errat" in ev or "correct" in ev:
                for col in ("target", "linked_record"):
                    k = norm_key(r.get(col, ""))
                    if k:
                        rel_erratum_keys.add(k)
    with open(REPO_ROOT / "research" / "relations" / "unresolved.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rel = (r.get("relation") or "").strip().lower()
            if rel in ("erratum in", "erratum for"):
                k = norm_key(r.get("record", ""))
                if k:
                    rel_erratum_keys.add(k)

    return by_key, by_doi, by_pmcid, rel_covered_keys, rel_erratum_keys


def summarize_prior_hits(hits, is_rel_covered=False):
    if not hits and not is_rel_covered:
        return "unreviewed_gap", "", "", "", ""
    # Priority: historical > extension_next > extension > true_omissions > reconciliation_master > master > master_linked
    prio = {
        "historical_recovery": 1,
        "extension_next_dispositions": 2,
        "extension_dispositions": 3,
        "true_omissions_audited": 4,
        "reconciliation_master": 5,
        "master_notices_audit": 6,
        "master_linked": 7,
    }
    ordered = sorted(hits, key=lambda h: prio.get(h["source_table"], 99))
    best = ordered[0] if ordered else None
    all_non_fp = any(not is_false_positive_disp(h["disposition"], h["subtype"]) for h in hits)
    if best is None:
        return "confirmed_tp", "relations_actions_or_withdrawn", "", "", ""
    disp = best["disposition"]
    sub = best["subtype"]
    src = best["source_table"]
    if is_false_positive_disp(disp, sub) and not all_non_fp:
        cls = "confirmed_fp"
    elif "unknown" in disp.lower() or "access_limited" in disp.lower() or "paywalled" in disp.lower() or "unresolved" in disp.lower():
        cls = "unknown_or_access_limited"
    else:
        cls = "confirmed_tp"
    return cls, f"{src}:{best['id']}", disp, sub, best["relevance"]


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)

    # Load data/direct/index-{0000..0200}.csv to cross-verify exact match
    index_map = {}
    for p in sorted(DATA_DIRECT_DIR.glob("index-*.csv")):
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                index_map[(r["source"], r["id"])] = int(r["notice"])

    by_key, by_doi, by_pmcid, rel_covered_keys, rel_erratum_keys = load_prior_audits()

    # Stream all 225 pages of .local/direct/*.json.gz
    gz_files = sorted(DIRECT_DIR.glob("*.json.gz"))
    assert len(gz_files) == 225, f"Expected 225 direct pages, found {len(gz_files)}"

    seen = set()
    unique_total = 0
    notice1_total = 0
    notice0_total = 0
    mismatches = 0

    flag1_rows = []
    skipped_rows = []
    candidate_rows = []

    probe_hits_raw = Counter()
    probe_hits_unskipped = Counter()
    probe_hits_skipped_rel_erratum = Counter()
    probe_hits_skipped_covered = Counter()
    clinical_noise_counts = Counter()
    preprint_stats = Counter()

    for page_idx, gz_path in enumerate(gz_files):
        with gzip.open(gz_path, "rt", encoding="utf-8") as f:
            items = json.load(f)
        for rec in items:
            src = str(rec.get("source", "")).strip()
            rid = str(rec.get("id", "")).strip()
            k = (src, rid)
            if k in seen:
                continue
            seen.add(k)
            unique_total += 1

            title = norm_text(rec.get("title", ""))
            body = norm_text(rec.get("abstractText", ""))
            pub_types = get_pub_types(rec)
            typ_str = " ".join(pub_types)
            doi = norm_doi(rec.get("doi", ""))
            pmcid = norm_pmcid(rec.get("pmcid", ""))
            lang = str(rec.get("language", "")).strip().lower()
            yr_str = str(rec.get("pubYear", "")).strip()
            yr_int = int(yr_str) if yr_str.isdigit() else 9999
            ccs = get_comment_corrections(rec)

            m_typ = SCREEN_NOTICE_RE.findall(typ_str)
            m_title = SCREEN_NOTICE_RE.findall(title)
            notice = bool(m_typ or m_title)
            idx_notice = index_map.get(k)
            if idx_notice is None or idx_notice != int(notice):
                mismatches += 1

            full_key = f"{src}:{rid}"
            hits = list(by_key.get(full_key, []))
            if doi:
                hits.extend(by_doi.get(doi, []))
            if pmcid:
                hits.extend(by_pmcid.get(pmcid, []))
            # Deduplicate entries by (source_table, id, disposition)
            uniq_hits = list({(h["source_table"], h["id"], h["disposition"]): h for h in hits}.values())
            is_rel_cov = full_key in rel_covered_keys

            if notice:
                notice1_total += 1
                cls, prior_ref, prior_disp, prior_sub, prior_rel = summarize_prior_hits(uniq_hits, is_rel_cov)
                tokens = sorted({x.lower() for x in (m_typ + m_title)})
                flag1_rows.append({
                    "source": src,
                    "record_id": rid,
                    "doi": doi,
                    "pmcid": pmcid,
                    "year": yr_str,
                    "language": lang,
                    "match_in_pubtype": "1" if m_typ else "0",
                    "match_in_title": "1" if m_title else "0",
                    "matched_tokens": ";".join(tokens),
                    "pub_types": "; ".join(pub_types),
                    "title": title[:220],
                    "prior_census_status": cls,
                    "prior_ref": prior_ref,
                    "prior_disposition": prior_disp,
                    "prior_subtype": prior_sub,
                    "prior_asthma_relevance": prior_rel,
                    "page_zero_based": str(page_idx),
                    "checked_date": CHECKED_DATE,
                })
                continue

            notice0_total += 1

            # --- Preprint stats ---
            is_preprint = src == "PPR" or any("preprint" in pt.lower() for pt in pub_types)
            if is_preprint:
                preprint_stats["total_preprints_notice0"] += 1
                vnum = rec.get("versionNumber")
                if vnum is not None:
                    try:
                        if int(vnum) > 1:
                            preprint_stats["version_gt_1"] += 1
                    except ValueError:
                        pass
                vlist = rec.get("versionList")
                if vlist:
                    preprint_stats["has_version_list"] += 1

            # --- Run 6 Sensitivity Probes ---
            probes = []
            reasons = []

            # Probe A: structured_bib
            pt_hits = [pt for pt in pub_types if NON_STD_NOTICE_PUBTYPE_RE.search(pt)]
            rel_hits = []
            only_erratum_rel = False
            if ccs:
                err_rels = []
                for cc in ccs:
                    rt = str(cc.get("type", "")).strip()
                    rt_low = rt.lower()
                    if rt_low in ("erratum in", "erratum for"):
                        err_rels.append(rt)
                    elif rt_low in PROBE_A_NON_ERRATUM_RELS or (
                        "retract" in rt_low or "concern" in rt_low or "withdraw" in rt_low or "republish" in rt_low
                    ):
                        rel_hits.append(rt)
                if err_rels and not rel_hits and not pt_hits:
                    only_erratum_rel = True
            if pt_hits or rel_hits:
                probes.append("A_structured_bib")
                if pt_hits:
                    reasons.append("pubType:" + ",".join(pt_hits[:3]))
                if rel_hits:
                    reasons.append("rel:" + ",".join(sorted(set(rel_hits))[:3]))

            # Probe B: spelling_and_regex_gaps
            bm = PROBE_B_RE.findall(typ_str + " " + title)
            if bm:
                if CLINICAL_WITHDRAWAL_RE.search(title) and not re.search(
                    r"\b(?:corrections|correcting|erratums|erratas|corrigendums|eratum|errtaum|corigendum|corrigedum|retrac[a-z]{0,5}on|rectification|re-?publication|republished|duplicate\s+publication|expression|concern)\b",
                    title,
                    re.I,
                ):
                    clinical_noise_counts["probe_b_clinical_withdrawal_filtered"] += 1
                else:
                    probes.append("B_spelling_and_regex_gaps")
                    reasons.append("tokB:" + ",".join(sorted({x.lower() for x in bm})[:4]))

            # Probe C: non_english
            cm = PROBE_C_LANG_RE.findall(title)
            non_eng_bracket = (
                lang not in ("", "eng")
                and bool(PROBE_C_BRACKET_RE.search(title))
                and any(x.lower() in ("editorial", "news", "other", "comment", "letter") or "notice" in x.lower() for x in pub_types)
            )
            if cm or non_eng_bracket:
                probes.append("C_non_english")
                if cm:
                    reasons.append("tokC:" + ",".join(sorted({x.lower() for x in cm})[:3]))
                if non_eng_bracket:
                    reasons.append("non_eng_bracket")

            # Probe D: preprint_withdrawals_versions
            if is_preprint:
                vnum_gt1 = False
                try:
                    vnum_gt1 = rec.get("versionNumber") is not None and int(rec.get("versionNumber")) > 1
                except ValueError:
                    pass
                dm = PROBE_D_CUE_RE.findall(title + " " + body[:600])
                if dm and (
                    vnum_gt1
                    or any(re.search(r"withdraw|retract|remov", x, re.I) for x in dm)
                    or re.search(r"\b(?:withdraw|retract|remov)\w*", title, re.I)
                ):
                    if CLINICAL_WITHDRAWAL_RE.search(title) and not re.search(r"\b(?:retract|remov|errat|corrig|amend|replac)\w*", title, re.I):
                        clinical_noise_counts["probe_d_preprint_clinical_withdrawal_filtered"] += 1
                    else:
                        probes.append("D_preprint_withdrawals_versions")
                        reasons.append("ppr:" + ",".join(sorted({x.lower() for x in dm})[:3]) + (":v>1" if vnum_gt1 else ""))

            # Probe E: inplace_and_editorial_notes
            etm = PROBE_E_TITLE_RE.findall(title)
            eam = PROBE_E_ABS_RE.findall(body)
            if etm or eam:
                only_removed = (
                    etm
                    and all(x.lower() == "removed" for x in etm)
                    and not eam
                    and bool(CLINICAL_REMOVAL_RE.search(title))
                )
                if only_removed:
                    clinical_noise_counts["probe_e_clinical_removal_filtered"] += 1
                else:
                    probes.append("E_inplace_and_editorial_notes")
                    if etm:
                        reasons.append("ttlE:" + ",".join(sorted({x.lower() for x in etm})[:3]))
                    if eam:
                        reasons.append("absE:" + ",".join(sorted({x.lower() for x in eam})[:2]))

            # Probe F: legacy_med_and_terse
            if src == "MED" and yr_int <= 1999:
                terse_hit = len(title) <= 50 and bool(PROBE_F_TITLE_RE.search(title))
                no_abs_hit = (
                    not body
                    and any(x.lower() in ("editorial", "news", "other") for x in pub_types)
                    and bool(PROBE_F_TITLE_RE.search(title))
                )
                if terse_hit or no_abs_hit:
                    probes.append("F_legacy_med_and_terse")
                    reasons.append("legacy_terse" if terse_hit else "legacy_noabs_pt")

            if not probes:
                continue

            for p in probes:
                probe_hits_raw[p] += 1

            # Check exclusion index: NEVER suppress records whose only prior disposition is FP
            has_non_fp_prior = any(
                not is_false_positive_disp(h["disposition"], h["subtype"]) for h in uniq_hits
            ) or is_rel_cov
            in_rel_erratum = full_key in rel_erratum_keys and only_erratum_rel

            row_out = {
                "source": src,
                "record_id": rid,
                "doi": doi,
                "pmcid": pmcid,
                "year": yr_str,
                "language": lang,
                "pub_types": "; ".join(pub_types),
                "title": title[:220],
                "probes": ";".join(probes),
                "probe_signals": "; ".join(reasons),
                "has_abstract": "1" if body else "0",
                "abstract_snippet": body[:240] if body else "",
                "page_zero_based": str(page_idx),
                "checked_date": CHECKED_DATE,
            }

            if has_non_fp_prior:
                for p in probes:
                    probe_hits_skipped_covered[p] += 1
                cls, prior_ref, prior_disp, prior_sub, _ = summarize_prior_hits(uniq_hits, is_rel_cov)
                row_out["skip_reason"] = "already_covered_non_fp"
                row_out["prior_ref"] = prior_ref
                row_out["prior_disposition"] = prior_disp
                row_out["prior_subtype"] = prior_sub
                skipped_rows.append(row_out)
            elif in_rel_erratum or (full_key in rel_erratum_keys and probes == ["A_structured_bib"] and not pt_hits):
                for p in probes:
                    probe_hits_skipped_rel_erratum[p] += 1
                row_out["skip_reason"] = "relations_erratum_tracked"
                row_out["prior_ref"] = "research/relations"
                row_out["prior_disposition"] = "erratum_tracked"
                row_out["prior_subtype"] = "erratum"
                skipped_rows.append(row_out)
            else:
                for p in probes:
                    probe_hits_unskipped[p] += 1
                candidate_rows.append(row_out)

    # Assertions for exact corpus verification
    assert unique_total == 223698, f"Expected 223698 unique records, got {unique_total}"
    assert notice1_total == 941, f"Expected 941 notice==1, got {notice1_total}"
    assert notice0_total == 222757, f"Expected 222757 notice==0, got {notice0_total}"
    assert mismatches == 0, f"Found {mismatches} mismatches vs data/direct/index-*.csv"

    # Sort deterministically
    flag1_rows.sort(key=lambda r: (r["source"], r["record_id"]))
    skipped_rows.sort(key=lambda r: (r["source"], r["record_id"]))
    candidate_rows.sort(key=lambda r: (r["source"], r["record_id"]))

    f1_cols = [
        "source", "record_id", "doi", "pmcid", "year", "language",
        "match_in_pubtype", "match_in_title", "matched_tokens", "pub_types",
        "title", "prior_census_status", "prior_ref", "prior_disposition",
        "prior_subtype", "prior_asthma_relevance", "page_zero_based", "checked_date",
    ]
    skip_cols = [
        "source", "record_id", "doi", "pmcid", "year", "language", "pub_types",
        "title", "probes", "probe_signals", "has_abstract", "abstract_snippet",
        "skip_reason", "prior_ref", "prior_disposition", "prior_subtype",
        "page_zero_based", "checked_date",
    ]
    cand_cols = [
        "source", "record_id", "doi", "pmcid", "year", "language", "pub_types",
        "title", "probes", "probe_signals", "has_abstract", "abstract_snippet",
        "page_zero_based", "checked_date",
    ]

    f1_path = SCRATCH_DIR / "direct_flag1_census.csv"
    skip_path = OUT_DIR / "term_audit_skipped_covered.csv"
    cand_path = SCRATCH_DIR / "fn_candidates_queue.csv"
    man_path = OUT_DIR / "term_audit_manifest.json"

    with open(f1_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=f1_cols)
        w.writeheader()
        w.writerows(flag1_rows)

    with open(skip_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=skip_cols)
        w.writeheader()
        w.writerows(skipped_rows)

    with open(cand_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cand_cols)
        w.writeheader()
        w.writerows(candidate_rows)

    # Read research/relations/snapshot.json digest
    rel_snap_path = REPO_ROOT / "research" / "relations" / "snapshot.json"
    rel_snap_sha = sha256_file(rel_snap_path) if rel_snap_path.exists() else ""

    manifest = {
        "checked_date": CHECKED_DATE,
        "corpus_verification": {
            "pages_streamed": len(gz_files),
            "unique_records": unique_total,
            "notice_flag_1": notice1_total,
            "notice_flag_0": notice0_total,
            "mismatches_vs_data_direct_index": mismatches,
            "relations_snapshot_sha256": rel_snap_sha,
        },
        "flag1_census": {
            "total": len(flag1_rows),
            "by_prior_census_status": dict(Counter(r["prior_census_status"] for r in flag1_rows)),
            "by_source": dict(Counter(r["source"] for r in flag1_rows)),
        },
        "filtered_clinical_noise_counts": dict(clinical_noise_counts),
        "preprint_notice0_stats": dict(preprint_stats),
        "probes_raw_hits": dict(sorted(probe_hits_raw.items())),
        "probes_skipped_already_covered": dict(sorted(probe_hits_skipped_covered.items())),
        "probes_skipped_relations_erratum": dict(sorted(probe_hits_skipped_rel_erratum.items())),
        "probes_unskipped_candidates": dict(sorted(probe_hits_unskipped.items())),
        "unique_skipped_covered_total": len(skipped_rows),
        "unique_skipped_by_reason": dict(Counter(r["skip_reason"] for r in skipped_rows)),
        "unique_fn_candidates_total": len(candidate_rows),
        "unique_fn_candidates_by_source": dict(Counter(r["source"] for r in candidate_rows)),
        "output_sha256": {
            "research/notices/term-audit/scratch/direct_flag1_census.csv": sha256_file(f1_path),
            "research/notices/term-audit/term_audit_skipped_covered.csv": sha256_file(skip_path),
            "research/notices/term-audit/scratch/fn_candidates_queue.csv": sha256_file(cand_path),
        },
    }
    man_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"[term-audit] Verified {unique_total} unique ({notice1_total} notice=1, {notice0_total} notice=0, {mismatches} mismatches)")
    print(f"[term-audit] Flag1 census (941): {manifest['flag1_census']['by_prior_census_status']}")
    print(f"[term-audit] Flag1 by source: {manifest['flag1_census']['by_source']}")
    print(f"[term-audit] Filtered clinical noise: {dict(clinical_noise_counts)}")
    print(f"[term-audit] Preprint notice=0 stats: {dict(preprint_stats)}")
    print(f"[term-audit] Probes raw hits: {dict(sorted(probe_hits_raw.items()))}")
    print(f"[term-audit] Probes unskipped candidates: {dict(sorted(probe_hits_unskipped.items()))}")
    print(f"[term-audit] Unique skipped covered: {len(skipped_rows)} -> {manifest['unique_skipped_by_reason']}")
    print(f"[term-audit] Unique FN candidates: {len(candidate_rows)} -> {manifest['unique_fn_candidates_by_source']}")


if __name__ == "__main__":
    main()
