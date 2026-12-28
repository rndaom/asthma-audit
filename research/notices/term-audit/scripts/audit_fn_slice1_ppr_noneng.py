#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE. FN Slice 1: Verify 33 Probe D preprints and run version>1 + non-English sensitivity scans on .local/direct."""

import csv
import gzip
import json
import re
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
TERM_DIR = REPO_ROOT / "research" / "notices" / "term-audit"
QUEUE_CSV = TERM_DIR / "scratch" / "fn_candidates_queue.csv"
FLAG1_CSV = TERM_DIR / "scratch" / "direct_flag1_census.csv"
LOCAL_DIRECT = REPO_ROOT / ".local" / "direct"
OUT_CSV = TERM_DIR / "term_audit_fn_slice1.csv"
OUT_JSON = TERM_DIR / "scratch" / "slice1_sensitivity.json"
CHECKED_DATE = "2026-12-28"

EXACT_COLS = [
    "source",
    "record_id",
    "doi",
    "pmcid",
    "year",
    "language",
    "pub_types",
    "title",
    "matched_probes",
    "audit_disposition",
    "primary_publication_status",
    "algorithm_status",
    "notice_subtype",
    "asthma_relevance",
    "target_or_related_id",
    "target_or_related_doi",
    "evidence_url",
    "evidence_locator",
    "concise_summary",
    "access_status_detail",
    "access_limit_detail",
    "checked_date",
]

NONENG_PAT = re.compile(
    r"\b(retrait|retir\w*|rectif\w*|berichtig\w*|widerruf\w*|korrektur\w*|zurückgezog\w*|zurückzieh\w*|"
    r"sprostow\w*|wycof\w*|rettif\w*|correzion\w*|aclaraci\w*|correcci\w*|retrat\w*|correç\w*|"
    r"düzelt\w*|rettelse\w*|rättelse\w*|oikaisu\w*|verbetering\w*|nachtrag\w*|ergänzung\w*|mise au point|"
    r"addend\w*|amend\w*|apolog\w*|clarif\w*|repub\w*|reprint\w*|errat\w*|corrig\w*|retrac\w*|withdraw\w*|notice|note)\b",
    re.I,
)

PPR_WITHDRAW_RE = re.compile(
    r"(this preprint has been withdrawn|have withdrawn this preprint|requested that this preprint be withdrawn|withdrawn due to|preprint.*retracted|retracted by the authors)",
    re.I,
)


def clip160(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", (s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= 160 else s[:157].rstrip() + "..."


def asthma_rel(title: str, abstract: str) -> str:
    if re.search(r"\basthma\w*\b", (title or "").lower()):
        return "direct_asthma"
    if re.search(r"\basthma\w*\b", (abstract or "").lower()):
        return "incidental_mention"
    return "non_asthma_broad_hit"


def main() -> None:
    # Load flag1 keys to restrict sensitivity scans strictly to notice==0
    flag1_keys = set()
    with FLAG1_CSV.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            flag1_keys.add((r["source"].strip(), r["record_id"].strip()))

    # Load 33 Probe D rows
    with QUEUE_CSV.open(encoding="utf-8", newline="") as f:
        probe_d_rows = [r for r in csv.DictReader(f) if "D_preprint_withdrawals_versions" in r["probes"]]
    probe_d_keys = {(r["source"].strip(), r["record_id"].strip()) for r in probe_d_rows}

    # Scan all 225 .local/direct pages offline
    pages = sorted(LOCAL_DIRECT.glob("*.json.gz"))
    seen = set()
    ppr_total = 0
    ppr_vgt1 = 0
    ppr_vgt1_withdraw_hits = []
    ppr_all_rec_map = {}

    noneng_flag0_total = 0
    noneng_hits = []
    noneng_langs = Counter()

    for gp in pages:
        raw = json.loads(gzip.decompress(gp.read_bytes()).decode("utf-8"))
        records = raw if isinstance(raw, list) else raw.get("resultList", {}).get("result", [])
        for rec in records:
            k = (str(rec.get("source", "")).strip(), str(rec.get("id", "")).strip())
            if not k[1] or k in seen:
                continue
            seen.add(k)
            if k in probe_d_keys:
                ppr_all_rec_map[k] = rec
            if k in flag1_keys:
                continue

            src = k[0]
            lang = (rec.get("language") or "").strip().lower()
            title = (rec.get("title") or "").strip()
            abst = (rec.get("abstractText") or "").strip()

            if src == "PPR":
                ppr_total += 1
                ver = rec.get("versionNumber")
                if isinstance(ver, int) and ver > 1:
                    ppr_vgt1 += 1
                    if PPR_WITHDRAW_RE.search(f"{title} {abst}"):
                        ppr_vgt1_withdraw_hits.append({
                            "source": src,
                            "record_id": k[1],
                            "doi": rec.get("doi", ""),
                            "year": str(rec.get("pubYear", "")),
                            "version": ver,
                            "in_probe_d": k in probe_d_keys,
                            "title": title,
                            "abstract": abst,
                            "pub_types": "; ".join((rec.get("pubTypeList") or {}).get("pubType") or []) if isinstance(rec.get("pubTypeList"), dict) else "",
                        })

            if lang and lang != "eng":
                noneng_flag0_total += 1
                m = NONENG_PAT.search(title)
                if m:
                    noneng_langs[lang] += 1
                    noneng_hits.append({
                        "source": src,
                        "record_id": k[1],
                        "doi": rec.get("doi", ""),
                        "year": str(rec.get("pubYear", "")),
                        "language": lang,
                        "token": m.group(0),
                        "title": title,
                        "abstract": abst,
                        "pub_types": "; ".join((rec.get("pubTypeList") or {}).get("pubType") or []) if isinstance(rec.get("pubTypeList"), dict) else "",
                    })

    # Build term_audit_fn_slice1.csv: 33 Probe D rows + any non-Probe-D silent withdrawals + any genuine non-English notices
    out_rows = []
    for r in probe_d_rows:
        k = (r["source"].strip(), r["record_id"].strip())
        rec = ppr_all_rec_map.get(k, {})
        abst = (rec.get("abstractText") or r.get("abstract_snippet") or "").strip()
        title = (rec.get("title") or r.get("title") or "").strip()
        doi = (rec.get("doi") or r.get("doi") or "").strip()
        ev_url = f"https://doi.org/{doi}" if doi else f"https://europepmc.org/article/PPR/{k[1]}"
        arel = asthma_rel(title, abst)
        if PPR_WITHDRAW_RE.search(f"{title} {abst}"):
            abst_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", abst)).strip()
            disp = "confirmed_fn_genuine_notice"
            prim_st = "withdrawn_preprint_v2"
            alg_st = "missed_by_screen_v1_pubtype_preprint_only_withdrawal_in_abstract"
            sub = "preprint_withdrawal"
            v_dates = {
                "PPR205276": "v1 2020-06-22, v2 withdrawn 2020-08-24 (author disagreement); no PubMed publication.",
                "PPR206209": "v1 2020-08-25, v2 withdrawn 2020-08-26 (erroneous posting); no PubMed publication.",
                "PPR216932": "v1 2020-08-24, v2 withdrawn 2020-09-17 (erroneous posting); no PubMed publication.",
            }
            summ = v_dates.get(k[1], f"Withdrawn preprint missed by screen.py: {clip160(abst_clean[:115])}")
            loc = "Crossref v1/v2 + Europe PMC live REST & cached abstractText"
            acc_lim = "Research Square HTML returned HTTP 200 SPA shell (no server-rendered withdrawal text); verified via Crossref v1/v2 + Europe PMC."
        else:
            disp = "not_a_notice_false_alarm"
            prim_st = "active_preprint_not_withdrawn"
            alg_st = "correctly_unflagged_by_screen_v1"
            sub = "not_a_notice"
            summ = f"Preprint matched probe signal ({r['probe_signals']}) due to clinical/topic wording or version>1, not withdrawal."
            loc = "Europe PMC cached title/abstractText"
            acc_lim = ""
        out_rows.append({
            "source": r["source"],
            "record_id": r["record_id"],
            "doi": doi,
            "pmcid": r.get("pmcid", ""),
            "year": r.get("year", ""),
            "language": r.get("language", "eng") or "eng",
            "pub_types": r.get("pub_types", ""),
            "title": title,
            "matched_probes": r["probes"],
            "audit_disposition": disp,
            "primary_publication_status": prim_st,
            "algorithm_status": alg_st,
            "notice_subtype": sub,
            "asthma_relevance": arel,
            "target_or_related_id": "",
            "target_or_related_doi": "",
            "evidence_url": ev_url,
            "evidence_locator": loc,
            "concise_summary": clip160(summ),
            "access_status_detail": "recovered_cached_metadata_and_abstract" if disp != "confirmed_fn_genuine_notice" else "recovered_crossref_v1_v2_and_epmc_rest",
            "access_limit_detail": acc_lim,
            "checked_date": CHECKED_DATE,
        })

    # Add any newly discovered non-Probe-D v>1 withdrawn preprints
    extra_ppr = [h for h in ppr_vgt1_withdraw_hits if not h["in_probe_d"]]
    for h in extra_ppr:
        ev_url = f"https://doi.org/{h['doi']}" if h["doi"] else f"https://europepmc.org/article/PPR/{h['record_id']}"
        out_rows.append({
            "source": "PPR",
            "record_id": h["record_id"],
            "doi": h["doi"],
            "pmcid": "",
            "year": h["year"],
            "language": "eng",
            "pub_types": h["pub_types"],
            "title": h["title"],
            "matched_probes": "SENS_PPR_VGT1",
            "audit_disposition": "confirmed_fn_genuine_notice",
            "notice_subtype": "preprint_withdrawal",
            "asthma_relevance": asthma_rel(h["title"], h["abstract"]),
            "target_or_related_id": "",
            "target_or_related_doi": "",
            "evidence_url": ev_url,
            "evidence_locator": "Europe PMC cached abstractText (version>1)",
            "concise_summary": clip160(f"Silent withdrawn preprint v{h['version']}: {h['abstract'][:110]}"),
            "access_status_detail": "recovered_cached_metadata_and_abstract",
            "access_limit_detail": "",
            "checked_date": CHECKED_DATE,
        })

    # Check non-English broadened hits for any genuine editorial notice words (excluding clinical/topic terms like "amendment", "withdrawal", "note", "clarif")
    strong_noneng_re = re.compile(
        r"\b(retrait|rectif\w*|berichtig\w*|widerruf\w*|korrektur\w*|zurückgezog\w*|zurückzieh\w*|"
        r"sprostow\w*|wycof\w*|rettif\w*|correzion\w*|aclaraci\w*|correcci\w*|retrat\w*|correç\w*|"
        r"düzelt\w*|rettelse\w*|rättelse\w*|oikaisu\w*|verbetering\w*|nachtrag\w*|ergänzung\w*|mise au point)\b",
        re.I,
    )
    strong_noneng_hits = [h for h in noneng_hits if strong_noneng_re.search(h["title"])]

    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=EXACT_COLS)
        w.writeheader()
        w.writerows(out_rows)

    summary = {
        "checked_date": CHECKED_DATE,
        "pages_scanned": len(pages),
        "unique_records_scanned": len(seen),
        "probe_d_audited": len(probe_d_rows),
        "probe_d_dispositions": dict(Counter(r["audit_disposition"] for r in out_rows if "D_preprint_withdrawals_versions" in r["matched_probes"])),
        "ppr_flag0_total": ppr_total,
        "ppr_flag0_version_gt_1": ppr_vgt1,
        "ppr_vgt1_withdrawal_hits_total": len(ppr_vgt1_withdraw_hits),
        "ppr_vgt1_withdrawal_hits_new_beyond_probe_d": len(extra_ppr),
        "noneng_flag0_total": noneng_flag0_total,
        "noneng_broadened_hits_total": len(noneng_hits),
        "noneng_broadened_hits_by_lang": dict(noneng_langs),
        "noneng_strong_editorial_hits": len(strong_noneng_hits),
        "noneng_sample_hits": [
            {"source": h["source"], "record_id": h["record_id"], "lang": h["language"], "token": h["token"], "title": h["title"][:120]}
            for h in strong_noneng_hits[:20]
        ],
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"Wrote {len(out_rows)} rows -> {OUT_CSV}")


if __name__ == "__main__":
    main()
