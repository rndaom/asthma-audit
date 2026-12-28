#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE: Deterministic 4-shard notice==1 screener and manifest
builder for data/broad/index-{0600,0625,0650,0675}.csv (or any --broad-from /
--broad-to range).

Deduplicates against ALL prior sets:
- research/notices/master_notices_audit.csv (direct + linked normalized DOI/PMID/PMCID)
- data/direct/index-{0000..0200}.csv (notice==1)
- data/broad/index-{0000..0575}.csv (notice==1)
- Prior audited tables in reconciliation/, extension/, extension-next/, broad-0250/, broad-0300/, broad-0400/
- research/clinical/correction-trials/corrections_audit.csv and candidates.csv
"""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
CHECKED_DATE = "2026-12-28"

PRIOR_DIRECT_SHARDS = [f"{n:04d}" for n in range(0, 201, 25)]
PRIOR_BROAD_SHARDS = [f"{n:04d}" for n in range(0, 576, 25)]


def norm_doi(s):
    if not s:
        return ""
    s = s.strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s.strip().rstrip(".,;)")


def norm_pmid(s):
    if not s:
        return ""
    m = re.search(r"(\d{4,})", str(s).strip())
    return m.group(1) if m else ""


def norm_pmcid(s):
    if not s:
        return ""
    m = re.search(r"PMC(\d+)", str(s).strip().upper())
    return f"PMC{m.group(1)}" if m else ""


def parse_linked_ids(val):
    pmids, pmcids = set(), set()
    if not val:
        return pmids, pmcids
    for part in re.split(r"[;,|\s]+", val):
        p = part.strip()
        if not p:
            continue
        if p.upper().startswith("PMC"):
            pm = norm_pmcid(p)
            if pm:
                pmcids.add(pm)
        elif p.upper().startswith("MED:") or p.upper().startswith("PMID:"):
            pm = norm_pmid(p)
            if pm:
                pmids.add(pm)
        elif re.fullmatch(r"\d{5,}", p):
            pmids.add(p)
    return pmids, pmcids


def extract_dois_from_text(s):
    if not s:
        return []
    return [norm_doi(m) for m in re.findall(r"10\.\d{4,9}/[^\s,;\"'<>)\]]+", s, re.I)]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def shard_num(path):
    m = re.search(r"index-(\d+)\.csv$", path.name)
    return int(m.group(1)) if m else None


def load_master_covered():
    direct_doi, direct_pmid, direct_pmcid = defaultdict(list), defaultdict(list), defaultdict(list)
    linked_doi, linked_pmid, linked_pmcid = defaultdict(list), defaultdict(list), defaultdict(list)
    with open(MASTER_CSV, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            mid = r["source_row_id"]
            d = norm_doi(r.get("doi", ""))
            pm = norm_pmid(r.get("pmid", ""))
            pmc = norm_pmcid(r.get("pmcid", ""))
            if d:
                direct_doi[d].append(mid)
            if pm:
                direct_pmid[pm].append(mid)
            if pmc:
                direct_pmcid[pmc].append(mid)
            ld = norm_doi(r.get("linked_notice_or_target_doi", ""))
            if ld:
                linked_doi[ld].append(mid)
            l_pmids, l_pmcids = parse_linked_ids(r.get("linked_notice_or_target_id", ""))
            for x in l_pmids:
                linked_pmid[x].append(mid)
            for x in l_pmcids:
                linked_pmcid[x].append(mid)
    return {
        "direct_doi": direct_doi,
        "direct_pmid": direct_pmid,
        "direct_pmcid": direct_pmcid,
        "linked_doi": linked_doi,
        "linked_pmid": linked_pmid,
        "linked_pmcid": linked_pmcid,
    }


def load_clinical_correction_trials():
    """Index research/clinical/correction-trials/ by record, pmid, pmcid, doi,
    and erratum_pmid_or_doi / erratum_url identifiers."""
    by_doi = defaultdict(list)
    by_pmid = defaultdict(list)
    by_pmcid = defaultdict(list)
    by_rec = defaultdict(list)

    def reg(cid, rec_val, pmid_val, pmcid_val, doi_val, err_id_val="", err_url_val=""):
        if not cid:
            return
        rk = (rec_val or "").strip()
        if rk:
            by_rec[rk].append(cid)
        pm = norm_pmid(pmid_val)
        if pm:
            by_pmid[pm].append(cid)
        pmc = norm_pmcid(pmcid_val)
        if pmc:
            by_pmcid[pmc].append(cid)
        d = norm_doi(doi_val)
        if d:
            by_doi[d].append(cid)
        for blob in (err_id_val, err_url_val):
            if not blob:
                continue
            for ed in extract_dois_from_text(blob):
                by_doi[ed].append(cid)
            epm_s, epmc_s = parse_linked_ids(blob)
            for x in epm_s:
                by_pmid[x].append(cid)
            for x in epmc_s:
                by_pmcid[x].append(cid)
            for m in re.finditer(r"PMC(\d+)", blob, re.I):
                by_pmcid[f"PMC{m.group(1)}"].append(cid)
            for m in re.finditer(r"(?:pubmed\.ncbi\.nlm\.nih\.gov/|/MED/|PMID[:\s]*)(\d{5,})", blob, re.I):
                by_pmid[m.group(1)].append(cid)

    ct_dir = REPO_ROOT / "research" / "clinical" / "correction-trials"
    for fn in ("corrections_audit.csv", "candidates.csv"):
        p = ct_dir / fn
        if not p.exists():
            continue
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                reg(
                    r.get("candidate_id", "").strip(),
                    r.get("record", ""),
                    r.get("pmid", ""),
                    r.get("pmcid", ""),
                    r.get("doi", ""),
                    r.get("erratum_pmid_or_doi", ""),
                    r.get("erratum_url", ""),
                )
    return {"by_doi": by_doi, "by_pmid": by_pmid, "by_pmcid": by_pmcid, "by_rec": by_rec}


def load_prior_notice_keys(feed, nums):
    keys = {}
    for n in nums:
        rel = f"data/{feed}/index-{n}.csv"
        p = REPO_ROOT / rel
        if not p.exists():
            continue
        with open(p, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if row.get("notice", "").strip() == "1":
                    keys.setdefault((row["source"].strip(), row["id"].strip()), []).append(rel)
    return keys


def load_prior_audited_tables():
    tables = [
        ("reconciliation", "research/notices/reconciliation/reconciliation_master.csv"),
        ("extension", "research/notices/extension/extension_dispositions.csv"),
        ("extension_next", "research/notices/extension-next/extension_next_dispositions.csv"),
        ("broad_0250", "research/notices/broad-0250/broad_0250_dispositions.csv"),
        ("broad_0300", "research/notices/broad-0300/broad_0300_dispositions.csv"),
        ("broad_0400", "research/notices/broad-0400/broad_0400_dispositions.csv"),
        ("broad_0500", "research/notices/broad-0500/broad_0500_dispositions.csv"),
    ]
    by_key = {}
    for label, rel in tables:
        p = REPO_ROOT / rel
        if not p.exists():
            continue
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                src = (r.get("source") or "").strip()
                rid = (r.get("record_id") or "").strip()
                if src and rid:
                    by_key.setdefault((src, rid), f"{label}:{rel}")
    return by_key


def check_covered(source, rec_id, doi, pmcid, master_idx, ct_idx, prior_direct, prior_broad, prior_audited):
    d = norm_doi(doi)
    pmc = norm_pmcid(pmcid)
    pm = norm_pmid(rec_id) if source == "MED" else ""
    if source == "PMC" and not pmc:
        pmc = norm_pmcid(rec_id)
    rec_key = f"{source}:{rec_id}"

    m_direct = []
    if d and d in master_idx["direct_doi"]:
        m_direct.extend(master_idx["direct_doi"][d])
    if pm and pm in master_idx["direct_pmid"]:
        m_direct.extend(master_idx["direct_pmid"][pm])
    if pmc and pmc in master_idx["direct_pmcid"]:
        m_direct.extend(master_idx["direct_pmcid"][pmc])
    if m_direct:
        return "master_direct", ";".join(sorted(set(m_direct)))

    m_linked = []
    if d and d in master_idx["linked_doi"]:
        m_linked.extend(master_idx["linked_doi"][d])
    if pm and pm in master_idx["linked_pmid"]:
        m_linked.extend(master_idx["linked_pmid"][pm])
    if pmc and pmc in master_idx["linked_pmcid"]:
        m_linked.extend(master_idx["linked_pmcid"][pmc])
    if m_linked:
        return "master_linked", ";".join(sorted(set(m_linked)))

    ct_hits = []
    if rec_key in ct_idx["by_rec"]:
        ct_hits.extend(ct_idx["by_rec"][rec_key])
    if d and d in ct_idx["by_doi"]:
        ct_hits.extend(ct_idx["by_doi"][d])
    if pm and pm in ct_idx["by_pmid"]:
        ct_hits.extend(ct_idx["by_pmid"][pm])
    if pmc and pmc in ct_idx["by_pmcid"]:
        ct_hits.extend(ct_idx["by_pmcid"][pmc])
    if ct_hits:
        ids = ";".join(sorted(set(ct_hits)))
        return f"clinical_correction_trials:{ids}", ids

    if (source, rec_id) in prior_direct:
        return "prior_direct_0000_0200", ";".join(sorted(set(prior_direct[(source, rec_id)])))
    if (source, rec_id) in prior_broad:
        return "prior_broad_0000_0575", ";".join(sorted(set(prior_broad[(source, rec_id)])))
    if (source, rec_id) in prior_audited:
        return "prior_audited_table", prior_audited[(source, rec_id)]

    return "", ""


def main():
    parser = argparse.ArgumentParser(description="Offline 4-shard notice==1 screener for data/broad/0600..0675.")
    parser.add_argument("--broad-from", default="0600")
    parser.add_argument("--broad-to", default="0675")
    parser.add_argument("--out-dir", default="research/notices/broad-0600")
    args = parser.parse_args()

    out_dir = REPO_ROOT / args.out_dir
    scratch_dir = out_dir / "scratch" / "screen"
    out_dir.mkdir(parents=True, exist_ok=True)
    scratch_dir.mkdir(parents=True, exist_ok=True)

    master_idx = load_master_covered()
    ct_idx = load_clinical_correction_trials()
    prior_direct = load_prior_notice_keys("direct", PRIOR_DIRECT_SHARDS)
    prior_broad = load_prior_notice_keys("broad", PRIOR_BROAD_SHARDS)
    prior_audited = load_prior_audited_tables()

    lo = int(args.broad_from)
    hi = int(args.broad_to)
    broad_dir = REPO_ROOT / "data" / "broad"

    shards = []
    for p in sorted(broad_dir.glob("index-*.csv")):
        num = shard_num(p)
        if num is None or num < lo or num > hi:
            continue
        shards.append((p, num))

    sum_path = broad_dir / "summary.json"
    sum_meta = json.loads(sum_path.read_text(encoding="utf-8")) if sum_path.exists() else {}

    shard_entries = []
    notice_records = {}
    max_num = None
    total_index_rows = 0
    total_repeat_rows = 0

    for p, num in shards:
        rel = str(p.relative_to(REPO_ROOT))
        rep_path = broad_dir / f"repeats-{num:04d}.csv"
        rep_rows = 0
        if rep_path.exists():
            with open(rep_path, newline="", encoding="utf-8-sig") as f:
                rep_rows = sum(1 for _ in csv.DictReader(f))
        max_num = num if max_num is None else max(max_num, num)

        rows = 0
        n1 = 0
        with open(p, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                rows += 1
                key = (row["source"].strip(), row["id"].strip())
                if row.get("notice", "").strip() == "1":
                    n1 += 1
                    if key not in notice_records:
                        row["_snapshot_file"] = rel
                        notice_records[key] = row

        total_index_rows += rows
        total_repeat_rows += rep_rows
        shard_entries.append({
            "path": rel,
            "repeats_path": str(rep_path.relative_to(REPO_ROOT)) if rep_path.exists() else "",
            "shard_num": num,
            "index_rows": rows,
            "repeat_rows": rep_rows,
            "combined_rows": rows + rep_rows,
            "is_complete_25000": (rows + rep_rows) == 25000,
            "notice_flag_1_rows": n1,
            "sha256": sha256_file(p),
            "repeats_sha256": sha256_file(rep_path) if rep_path.exists() else "",
        })

    all_keys = sorted(notice_records.keys())
    covered_rows = []
    new_rows = []
    for source, rec_id in all_keys:
        rec = notice_records[(source, rec_id)]
        cov_src, cov_ref = check_covered(
            source, rec_id, rec.get("doi", ""), rec.get("pmcid", ""),
            master_idx, ct_idx, prior_direct, prior_broad, prior_audited,
        )
        base_row = {
            "source": source,
            "record_id": rec_id,
            "doi": rec.get("doi", ""),
            "pmcid": rec.get("pmcid", ""),
            "year": rec.get("year", ""),
            "match_field": rec.get("match", ""),
            "open_access": rec.get("open_access", ""),
            "in_epmc": rec.get("in_epmc", ""),
            "snapshot_file": rec["_snapshot_file"],
            "checked_date": CHECKED_DATE,
        }
        if cov_src:
            base_row["covered_source"] = cov_src
            base_row["covered_ref"] = cov_ref
            covered_rows.append(base_row)
        else:
            new_rows.append(base_row)

    for idx, row in enumerate(new_rows):
        row["queue_index"] = str(idx)

    n_new = len(new_rows)
    base_sz, rem = divmod(n_new, 4)
    ranges = []
    pos = 0
    for i in range(4):
        sz = base_sz + (1 if i < rem else 0)
        ranges.append({"part": i + 1, "start": pos, "end": pos + sz - 1, "count": sz})
        pos += sz

    next_broad_from = (
        "cursor_exhausted"
        if bool(sum_meta.get("cursor_exhausted", False))
        else (f"{max_num + 25:04d}" if max_num is not None else args.broad_from)
    )

    year_counts = Counter(r["year"] or "unknown" for r in new_rows)
    source_counts = Counter(r["source"] for r in new_rows)
    cov_cat = Counter(
        "clinical_correction_trials" if r["covered_source"].startswith("clinical_correction_trials:") else r["covered_source"]
        for r in covered_rows
    )

    manifest = {
        "checked_date": CHECKED_DATE,
        "cli_command": f"python3 research/notices/broad-0600/scripts/screen_broad_0600.py --broad-from {args.broad_from} --broad-to {args.broad_to}",
        "next_broad_from": next_broad_from,
        "prior_covered_sets": {
            "master_csv": "research/notices/master_notices_audit.csv",
            "prior_direct_shards": PRIOR_DIRECT_SHARDS,
            "prior_direct_notice_keys": len(prior_direct),
            "prior_broad_shards": PRIOR_BROAD_SHARDS,
            "prior_broad_notice_keys": len(prior_broad),
            "prior_audited_table_keys": len(prior_audited),
            "clinical_correction_trials_dir": "research/clinical/correction-trials",
        },
        "broad_summary_json": {
            "query": sum_meta.get("query"),
            "first_total": sum_meta.get("first_total"),
            "last_total": sum_meta.get("last_total"),
            "unique_records": sum_meta.get("unique_records"),
            "repeated_rows": sum_meta.get("repeated_rows"),
            "cursor_exhausted": sum_meta.get("cursor_exhausted"),
            "latest_page_utc": sum_meta.get("latest_page_utc"),
        },
        "included_shards": shard_entries,
        "total_index_rows": total_index_rows,
        "total_repeat_rows": total_repeat_rows,
        "screen_counts": {
            "union_unique_notice_1": len(all_keys),
            "already_covered": len(covered_rows),
            "already_covered_by_source": dict(cov_cat),
            "truly_new_total": n_new,
            "truly_new_by_source": dict(source_counts),
            "truly_new_by_year": dict(sorted(year_counts.items())),
        },
        "balanced_4way_ranges": ranges,
    }

    cov_cols = [
        "source", "record_id", "doi", "pmcid", "year", "match_field",
        "open_access", "in_epmc", "snapshot_file", "covered_source", "covered_ref",
        "checked_date",
    ]
    new_cols = [
        "queue_index", "source", "record_id", "doi", "pmcid", "year", "match_field",
        "open_access", "in_epmc", "snapshot_file", "checked_date",
    ]

    cov_path = out_dir / "broad_0600_already_covered.csv"
    new_path = scratch_dir / "broad_0600_new_queue.csv"
    man_path = out_dir / "broad_0600_manifest.json"

    with open(cov_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cov_cols)
        w.writeheader()
        w.writerows(covered_rows)

    with open(new_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=new_cols)
        w.writeheader()
        w.writerows(new_rows)

    man_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"[broad-0600] next_broad_from={next_broad_from}")
    for e in shard_entries:
        print(
            f"[broad-0600] {e['path']}: idx={e['index_rows']} + rep={e['repeat_rows']} = {e['combined_rows']} "
            f"(complete={e['is_complete_25000']}) n1={e['notice_flag_1_rows']} sha={e['sha256'][:16]}..."
        )
    print(f"[broad-0600] union_unique_notice_1={len(all_keys)}")
    print(f"[broad-0600] already_covered={len(covered_rows)} -> {dict(cov_cat)}")
    print(f"[broad-0600] truly_new={n_new} -> by_source={dict(source_counts)}")
    print(f"[broad-0600] years={dict(sorted(year_counts.items()))}")
    print(f"[broad-0600] 4-way ranges={ranges}")


if __name__ == "__main__":
    main()
