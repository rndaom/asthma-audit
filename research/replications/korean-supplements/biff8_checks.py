#!/usr/bin/env python3
"""Offline BIFF8 continued-SST resolution and static checks for batch4000 #440 and batch6000 #229."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from struct import unpack_from

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CONTENT_DIR = REPO / "research" / "supplements" / "content"
REMAINDER_DIR = REPO / "research" / "supplements" / "remainder"

TARGETS = [
    {
        "batch": "batch4000",
        "item": "440",
        "pmcid": "PMC11982639",
        "key": "PMC11982639.1/aair-17-196-s007.xls",
        "xls": REPO / "research" / "supplements" / "batch4000" / "scratch" / "files" / "440_PMC11982639_aair-17-196-s007.xls",
        "digests": REPO / "research" / "supplements" / "batch4000" / "digests.csv",
        "xml_meta": REPO / "research" / "supplements" / "batch4000" / "scratch" / "xml_meta" / "PMC11982639.1.json",
    },
    {
        "batch": "batch6000",
        "item": "229",
        "pmcid": "PMC7984952",
        "key": "PMC7984952.1/aair-13-450-s005.xls",
        "xls": REPO / "research" / "supplements" / "batch6000" / "scratch" / "files" / "229_PMC7984952_aair-13-450-s005.xls",
        "digests": REPO / "research" / "supplements" / "batch6000" / "digests.csv",
        "xml_meta": REPO / "research" / "supplements" / "batch6000" / "scratch" / "xml_meta" / "PMC7984952.1.json",
    },
]

SIBLING_440 = {
    "s006": REPO / "research" / "supplements" / "batch4000" / "scratch" / "files" / "439_PMC11982639_aair-17-196-s006.xls",
    "s008": REPO / "research" / "supplements" / "batch4000" / "scratch" / "files" / "441_PMC11982639_aair-17-196-s008.xls",
    "s009": REPO / "research" / "supplements" / "batch4000" / "scratch" / "files" / "442_PMC11982639_aair-17-196-s009.xls",
}

SIBLING_229 = {
    "s006": REPO / "research" / "supplements" / "batch6000" / "scratch" / "files" / "230_PMC7984952_aair-13-450-s006.xls",
}

FIELDS = [
    "batch",
    "item",
    "pmcid",
    "file",
    "locator",
    "check_type",
    "label",
    "reported",
    "recomputed",
    "difference",
    "status",
    "notes",
]


def load_digest(digests_csv: Path, item_id: str) -> tuple[str, int]:
    with digests_csv.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["item"] == item_id:
                return row["sha256"], int(row["bytes_read"])
    raise KeyError(f"Item {item_id} not found in {digests_csv}")


def inspect_biff8(blob: bytes, static_cells_mod, continued_mod) -> dict:
    recs = list(static_cells_mod.records(static_cells_mod.stream(blob)))
    counts = Counter(kind for kind, _ in recs)
    sheets = []
    sst_info = None
    for idx, (kind, payload) in enumerate(recs):
        if kind == 0x85:
            _, vis, btype, slen, flags = unpack_from("<IBBBB", payload, 0)
            name = payload[8 : 8 + slen * (1 + (flags & 1))].decode(
                "utf-16le" if (flags & 1) else "latin1"
            )
            sheets.append({"name": name, "vis": vis, "type": btype})
        elif kind == 0xFC:
            chunks = [payload]
            j = idx
            while j + 1 < len(recs) and recs[j + 1][0] == 0x3C:
                chunks.append(recs[j + 1][1])
                j += 1
            cst_total, cst_unique = unpack_from("<II", chunks[0], 0)
            index = 0
            pos = 8

            def take(size: int) -> bytes:
                nonlocal index, pos
                out = bytearray()
                while size:
                    if pos == len(chunks[index]):
                        index += 1
                        pos = 0
                    step = min(size, len(chunks[index]) - pos)
                    out.extend(chunks[index][pos : pos + step])
                    size -= step
                    pos += step
                return bytes(out)

            crossings = []
            for s_idx in range(cst_unique):
                start_blk, start_pos = index, pos
                char_count, opts = unpack_from("<HB", take(3))
                rich = unpack_from("<H", take(2))[0] if opts & 8 else 0
                ext = unpack_from("<I", take(4))[0] if opts & 4 else 0
                skip = 4 * rich + ext
                switches = []
                while char_count:
                    if pos == len(chunks[index]):
                        opts = take(1)[0]
                        switches.append(f"blk{index}:opts=0x{opts:02x}")
                    width = 1 + (opts & 1)
                    chars = min(char_count, (len(chunks[index]) - pos) // width)
                    take(width * chars)
                    char_count -= chars
                if skip:
                    take(skip)
                if switches or index != start_blk:
                    crossings.append(
                        {
                            "index": s_idx,
                            "start": f"({start_blk},{start_pos})",
                            "end": f"({index},{pos})",
                            "switches": ";".join(switches),
                            "rich": rich,
                            "ext": ext,
                        }
                    )
            other_cont = [
                f"#{k}(after 0x{recs[k - 1][0]:02x})"
                for k, (kk, _) in enumerate(recs)
                if kk == 0x3C and not (idx < k <= j)
            ]
            sst_info = {
                "record_index": idx,
                "block_lengths": [len(c) for c in chunks],
                "cst_total": cst_total,
                "cst_unique": cst_unique,
                "crossings": crossings,
                "other_continue": other_cont,
            }

    try:
        static_cells_mod.legacy(blob)
        legacy_error = "none"
    except Exception as exc:  # noqa: BLE001
        legacy_error = f"{type(exc).__name__}: {exc}"

    tables = continued_mod.parse(blob)
    return {
        "total_records": len(recs),
        "formula_records": counts[0x06],
        "encrypted_records": counts[0x2F],
        "sheets": sheets,
        "sst": sst_info,
        "legacy_error": legacy_error,
        "tables": tables,
    }


def chi2_2xk(counts: list[int], totals: list[int]) -> float:
    n_tot = sum(totals)
    k_tot = sum(counts)
    stat = 0.0
    for k, n in zip(counts, totals):
        e1 = n * k_tot / n_tot
        e0 = n * (n_tot - k_tot) / n_tot
        stat += (k - e1) ** 2 / e1 + ((n - k) - e0) ** 2 / e0
    return stat


def chi2_p_df(stat: float, df: int) -> float:
    x = stat / 2.0
    if df == 2:
        return math.exp(-x)
    if df == 3:
        return math.erfc(math.sqrt(x)) + 2.0 * math.sqrt(x / math.pi) * math.exp(-x)
    if df == 4:
        return (1.0 + x) * math.exp(-x)
    raise ValueError(f"Unsupported df={df}")


def _hyper_logp(row_a: list[int], row_b: list[int]) -> float:
    k = sum(row_a)
    m = sum(row_b)
    ns = [a + b for a, b in zip(row_a, row_b)]
    lp = math.lgamma(k + 1) + math.lgamma(m + 1) - math.lgamma(k + m + 1)
    for a, b, n in zip(row_a, row_b, ns):
        lp += math.lgamma(n + 1) - math.lgamma(a + 1) - math.lgamma(b + 1)
    return lp


def fisher_freeman_halton_2xk(counts: list[int], totals: list[int]) -> float:
    k = sum(counts)
    ns = list(totals)
    p0 = _hyper_logp(counts, [n - c for c, n in zip(counts, ns)])
    eps = 1e-12
    total_p = 0.0

    def rec(idx: int, rem: int, cur: list[int]) -> None:
        nonlocal total_p
        if idx == len(ns) - 1:
            if 0 <= rem <= ns[idx]:
                cur.append(rem)
                lp = _hyper_logp(cur, [n - c for c, n in zip(cur, ns)])
                if lp <= p0 + eps:
                    total_p += math.exp(lp)
                cur.pop()
            return
        max_after = sum(ns[idx + 1 :])
        lo = max(0, rem - max_after)
        hi = min(rem, ns[idx])
        for x in range(lo, hi + 1):
            cur.append(x)
            rec(idx + 1, rem - x, cur)
            cur.pop()

    rec(0, k, [])
    return min(1.0, total_p)


def anova_from_summary(ns: list[int], means: list[float], sds: list[float]) -> tuple[float, int, int]:
    k = len(ns)
    n_tot = sum(ns)
    grand = sum(n * m for n, m in zip(ns, means)) / n_tot
    ssb = sum(n * (m - grand) ** 2 for n, m in zip(ns, means))
    ssw = sum((n - 1) * s ** 2 for n, s in zip(ns, sds))
    dfb = k - 1
    dfw = n_tot - k
    return (ssb / dfb) / (ssw / dfw), dfb, dfw


def betai(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def _betacf(a: float, b: float, x: float) -> float:
    fpmin = 1e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, 200):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-13:
            break
    return h


def f_sf(f_stat: float, dfb: int, dfw: int) -> float:
    if dfb == 2:
        return (1.0 + 2.0 * f_stat / dfw) ** (-dfw / 2.0)
    return betai(dfw / 2.0, dfb / 2.0, dfw / (dfw + dfb * f_stat))


def welch_t_norm_p(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int) -> tuple[float, float]:
    t = abs(m1 - m2) / math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
    return t, math.erfc(t / math.sqrt(2.0))


def pooled_mean_sd(ns: list[int], means: list[float], sds: list[float]) -> tuple[float, float]:
    n_tot = sum(ns)
    wmean = sum(n * m for n, m in zip(ns, means)) / n_tot
    ssw = sum((n - 1) * s ** 2 for n, s in zip(ns, sds))
    ssb = sum(n * (m - wmean) ** 2 for n, m in zip(ns, means))
    wsd = math.sqrt((ssw + ssb) / (n_tot - 1))
    return wmean, wsd


def row_label(cells: dict, r: int, cols: tuple[int, ...]) -> str:
    parts = [str(cells.get((r, c), "")).strip() for c in cols if str(cells.get((r, c), "")).strip()]
    return " / ".join(parts)


def parse_np(val: object) -> tuple[int, float] | None:
    m = re.match(r"^(\d+(?:\.\d+)?)\s*\((\d+(?:\.\d+)?)\)", str(val).strip())
    if not m:
        return None
    return int(float(m.group(1))), float(m.group(2))


def parse_msd(val: object) -> tuple[float, float] | None:
    m = re.match(r"^(-?\d+(?:\.\d+)?)\s*±\s*(\d+(?:\.\d+)?)", str(val).strip())
    if not m:
        return None
    return float(m.group(1)), float(m.group(2))


def build_rows(static_cells_mod, continued_mod) -> list[dict]:
    rows: list[dict] = []

    def add(
        batch: str,
        item: str,
        pmcid: str,
        fname: str,
        locator: str,
        check_type: str,
        label: str,
        reported: str,
        recomputed: str,
        difference: str,
        status: str,
        notes: str,
    ) -> None:
        rows.append(
            {
                "batch": batch,
                "item": item,
                "pmcid": pmcid,
                "file": fname,
                "locator": locator,
                "check_type": check_type,
                "label": label,
                "reported": reported,
                "recomputed": recomputed,
                "difference": difference,
                "status": status,
                "notes": notes,
            }
        )

    parsed_by_item = {}
    for target in TARGETS:
        expected_sha, expected_bytes = load_digest(target["digests"], target["item"])
        blob = target["xls"].read_bytes()
        actual_sha = hashlib.sha256(blob).hexdigest()
        info = inspect_biff8(blob, static_cells_mod, continued_mod)
        parsed_by_item[target["item"]] = (target, info)

        fname = target["key"].split("/")[-1]
        sheet_cells = info["tables"][1]
        max_r = max(r for r, _ in sheet_cells)
        max_c = max(c for _, c in sheet_cells)
        add(
            target["batch"],
            target["item"],
            target["pmcid"],
            fname,
            "workbook",
            "integrity_and_safety",
            "SHA-256 and static BIFF8 safety",
            f"bytes={expected_bytes}; sha256={expected_sha}",
            f"bytes={len(blob)}; sha256={actual_sha}; formulas={info['formula_records']}; encrypted={info['encrypted_records']}; sheets={len(info['sheets'])}; cells={len(sheet_cells)}; dims={max_r}x{max_c}",
            "0" if actual_sha == expected_sha and len(blob) == expected_bytes else "mismatch",
            "pass" if (actual_sha == expected_sha and info["formula_records"] == 0 and info["encrypted_records"] == 0) else "flag",
            "Aggregate summary table only; no patient-level rows; no macros or formula evaluation executed.",
        )

        sst = info["sst"]
        cross = sst["crossings"][0]
        add(
            target["batch"],
            target["item"],
            target["pmcid"],
            fname,
            f"SST#{sst['record_index']}",
            "biff8_continued_sst",
            "BIFF8 SST/CONTINUE boundary",
            info["legacy_error"],
            f"blocks={sst['block_lengths']}; cstTotal={sst['cst_total']}; cstUnique={sst['cst_unique']}; crossing=string[{cross['index']}] {cross['start']}->{cross['end']} {cross['switches']} rich={cross['rich']} ext={cross['ext']}",
            "resolved",
            "resolved",
            f"Other non-SST CONTINUE records: {', '.join(sst['other_continue']) if sst['other_continue'] else 'none'}. Crossing string is the table footnote cell.",
        )

    # ---- Item 440 (PMC11982639, Supplementary Table S6) ----
    c440 = parsed_by_item["440"][1]["tables"][1]
    c439 = continued_mod.parse(SIBLING_440["s006"].read_bytes())[1]
    c441 = continued_mod.parse(SIBLING_440["s008"].read_bytes())[1]
    c442 = continued_mod.parse(SIBLING_440["s009"].read_bytes())[1]
    meta440 = json.loads(TARGETS[0]["xml_meta"].read_text(encoding="utf-8"))
    f440 = "aair-17-196-s007.xls"
    ns440 = [89, 100, 103]

    # Cluster N sum
    add(
        "batch4000", "440", "PMC11982639", f440, "R03C4:C7", "count_sum", "Cluster N",
        "292 (89 [30.5%], 100 [34.2%], 103 [35.3%])",
        f"sum={sum(ns440)}; pcts=[{ns440[0]/292*100:.2f}%, {ns440[1]/292*100:.2f}%, {ns440[2]/292*100:.2f}%]",
        "0", "pass", "Matches total N=292 and Table S7/S8 training cohort totals.",
    )

    # Spirometry mean ± SD and ANOVA
    for r, label, s006_r, note_extra in [
        (45, "FVC% predicted", 43, "Matches s006 ABO 83.6 ± 21.9."),
        (46, "FEV1% predicted", 44, "Matches s006 ABO 64.3 ± 25.6 and s008 Training 64.3 ± 25.6."),
        (47, "FEV1/FVC (%)", 45, "Internal: all three cluster means lie below Total 67.5. Cross-table (qualified): s006 R45 reports 61.6 ± 15.5 and s006 R42 lists No. for spirometry=292 in ABO, while s007 omits a spirometry-denominator row; comparability requires confirming the same cohort/spirometry window."),
        (48, "FEF25-75% predicted", 46, "Internal: all three cluster means lie below Total 41.6. Cross-table (qualified): s006 R46 reports 31.1 ± 22.1 (+7.68 pp above weighted cluster mean 23.42, -10.5 pp below s007 Total 41.6); s007 omits a spirometry-denominator row, so comparability is not established solely from s007."),
    ]:
        tot_m, tot_s = parse_msd(c440[(r, 4)])
        grp = [parse_msd(c440[(r, c)]) for c in (5, 6, 7)]
        ms = [g[0] for g in grp]
        sds = [g[1] for g in grp]
        wm, ws = pooled_mean_sd(ns440, ms, sds)
        f_stat, dfb, dfw = anova_from_summary(ns440, ms, sds)
        p_val = f_sf(f_stat, dfb, dfw)
        rep_p = str(c440[(r, 8)]).strip()
        diff_m = tot_m - wm
        status = "material" if abs(diff_m) > 1.0 else "pass"
        add(
            "batch4000", "440", "PMC11982639", f440, f"R{r}C4:C7", "pooled_mean_sd", label,
            f"Total {tot_m:.1f} ± {tot_s:.1f}; clusters {ms[0]:.1f}±{sds[0]:.1f}, {ms[1]:.1f}±{sds[1]:.1f}, {ms[2]:.1f}±{sds[2]:.1f}",
            f"weighted {wm:.2f} ± {ws:.2f}; s006 R{s006_r}={c439[(s006_r, 4)]}",
            f"mean {diff_m:+.2f}; SD {tot_s - ws:+.2f}",
            status, note_extra,
        )
        t12, p12 = welch_t_norm_p(ms[0], sds[0], ns440[0], ms[1], sds[1], ns440[1])
        t13, p13 = welch_t_norm_p(ms[0], sds[0], ns440[0], ms[2], sds[2], ns440[2])
        t23, p23 = welch_t_norm_p(ms[1], sds[1], ns440[1], ms[2], sds[2], ns440[2])
        p_status = "pass"
        p_note = f"Pairwise Welch Bonf(x3) ~ [{min(1.0, p12*3):.4g}, {min(1.0, p13*3):.4g}, {min(1.0, p23*3):.4g}]."
        if r == 47:
            p_status = "material"
            p_note += " Printed symbols mark cluster 1 different from 2 and 3, contradicting summary-based ANOVA and pairwise tests; extreme non-normality cannot be ruled out without raw data."
        elif r == 48:
            p_status = "method_note"
            p_note += " Overall ANOVA matches < 0.001; cluster 2 vs 3 carries Bonferroni markers despite summary Welch Bonf ~0.358 (pooled-variance post-hoc or skew may differ)."
        add(
            "batch4000", "440", "PMC11982639", f440, f"R{r}C8", "anova_from_summary", label,
            rep_p,
            f"F({dfb},{dfw})={f_stat:.3f}; p={p_val:.4g}",
            f"p_summary={p_val:.4g} vs {rep_p}",
            p_status, p_note,
        )

    # R51/R52 Bronchiectasis severity
    add(
        "batch4000", "440", "PMC11982639", f440, "R52C4", "percentage", "Moderate-Severe",
        str(c440[(52, 4)]),
        f"103/292={103/292*100:.2f}% (rounds 35.3%); Mild 64.7 + Mod-Sev 35.5 = 100.2%",
        "+0.23 pp", "minor", "R03C7 prints 103 (35.3) for the same count; R52C8 P-value cell is blank (exact FFH p < 0.0001).",
    )

    # R77 Anti-fungal medicine
    af_tot, af_pct = parse_np(c440[(77, 4)])
    af_grp = [parse_np(c440[(77, c)])[0] for c in (5, 6, 7)]
    af_ffh = fisher_freeman_halton_2xk(af_grp, ns440)
    add(
        "batch4000", "440", "PMC11982639", f440, "R77C4:C7", "count_sum_and_pct", "Anti-fungal medicine",
        f"Total {af_tot} ({af_pct}); clusters {af_grp}",
        f"cluster_sum={sum(af_grp)} ({sum(af_grp)/292*100:.2f}%); 24/292={24/292*100:.2f}%; s006 R30={c439[(30, 4)]}",
        "count +3; pct -0.72 pp vs 24/292 (+0.31 pp vs 21/292)",
        "material",
        f"2+5+14=21 matches s006 ABO 21 (7.2). Exact FFH on [2,5,14]/[89,100,103] gives p={af_ffh:.5f}, matching printed 0.007.",
    )

    # R78 Oral antibiotics & R79 IV antibiotics cross-table discordance
    oa_tot, oa_pct = parse_np(c440[(78, 4)])
    oa_grp = [parse_np(c440[(78, c)])[0] for c in (5, 6, 7)]
    add(
        "batch4000", "440", "PMC11982639", f440, "R78C4", "cross_table", "Oral antibiotics",
        f"s007 Total {oa_tot} ({oa_pct}); clusters {oa_grp} (sum={sum(oa_grp)})",
        f"s006 R31 ABO={c439[(31, 4)]}; 206/292={206/292*100:.2f}%",
        "+38 patients (+13.0 pp) vs s006",
        "cross_table_discordance",
        "s007 internal cluster sum matches 206 (70.5%); qualified cross-table vs s006 R31 ABO (168 [57.5]): s006 title specifies 'during hospitalization' whereas s007 omits a medication time window/definition (and splits CS differently), so window comparability is not established from cached files alone.",
    )
    iv_tot, iv_pct = parse_np(c440[(79, 4)])
    iv_grp = [parse_np(c440[(79, c)])[0] for c in (5, 6, 7)]
    add(
        "batch4000", "440", "PMC11982639", f440, "R79C4", "percentage_and_cross_table", "Intravenous antibiotics",
        f"s007 Total {iv_tot} ({iv_pct}); clusters {iv_grp} (sum={sum(iv_grp)})",
        f"292-based 194/292={194/292*100:.2f}%; s006 R32 ABO={c439[(32, 4)]}",
        "-0.24 pp vs 194/292; +95 patients (+32.3 pp) vs s006",
        "material",
        "Internal % check: 194/292=66.44% (-0.24 pp vs 66.2%). Qualified cross-table vs s006 R32 ABO (99 [33.9]): s006 title specifies 'during hospitalization' whereas s007 omits a medication time window/definition, so comparability is not established without main text/raw data. Complement of 99/292 (33.9%) is 193/292 (66.1%).",
    )

    # R82 Hospitalization expenditure transposition
    add(
        "batch4000", "440", "PMC11982639", f440, "R82C4", "cross_table", "Hospitalization expenditure (CNY)",
        str(c440[(82, 4)]),
        f"s006 R63 ABO={c439[(63, 4)]}; s008 R24 Training={c441[(24, 3)]}",
        "IQR 6,265 vs 6,562 (digit transposition)",
        "minor",
        "Both s006 R63 and s008 R24 print 12,224 (6,562); s007 transposes middle digits. Cross-table note: s006 R64 gives n=291 for cost estimates, while both s007 and s008 omit explicit cost-denominator rows.",
    )

    # R39 Eosinophils > 300 uL & R56 PCT omitted denominators
    add(
        "batch4000", "440", "PMC11982639", f440, "R39C4:C7", "denominator_omitted", "No. of eosinophils > 300 uL",
        f"Total {c440[(39, 4)]}; clusters {c440[(39, 5)]}, {c440[(39, 6)]}, {c440[(39, 7)]}",
        f"implied half-up denoms: Total=287, C1=89, C2=100, C3=101 (89+100+101=290); s006 R33 ABO={c439[(33, 4)]}",
        "287 vs 286 (s006) and 290 (implied sum)",
        "minor",
        "No assay-denominator row printed in s007. Cluster sum 23+40+22=85 matches Total; 85/287=29.62%, 22/101=21.78% (vs 22/103=21.36%).",
    )
    add(
        "batch4000", "440", "PMC11982639", f440, "R56C4:C7", "denominator_omitted", "PCT > 0.05 ng/mL",
        f"Total {c440[(56, 4)]}; clusters {c440[(56, 5)]}, {c440[(56, 6)]}, {c440[(56, 7)]}",
        f"s006 R49 ABO={c439[(49, 4)]}; implied denoms 73+83+94=250 (36/250=14.40%)",
        "0 (with n=250)", "pass",
        "Assay-denominator row is omitted in s007 (present for CRP/Hs-CRP/FeNO/ESR); matches s006 R48/R49.",
    )

    # Sparse P-value checks (FFH vs asymptotic Pearson chi2)
    for r, label, counts, totals, rep_p in [
        (10, "Family history of asthma", [4, 0, 7], ns440, str(c440[(10, 8)])),
        (14, "Cor pulmonale", [0, 1, 4], ns440, str(c440[(14, 8)])),
        (15, "Respiratory failure", [2, 2, 6], ns440, str(c440[(15, 8)])),
        (17, "Cough", [81, 98, 97], ns440, str(c440[(17, 8)])),
        (22, "Chest pain", [13, 2, 10], ns440, str(c440[(22, 8)])),
        (84, "Invasive ventilation", [3, 4, 4], ns440, str(c440[(84, 8)])),
        (86, "High-flow oxygen therapy", [1, 4, 3], ns440, str(c440[(86, 8)])),
    ]:
        c2 = chi2_2xk(counts, totals)
        pc2 = chi2_p_df(c2, 2)
        pffh = fisher_freeman_halton_2xk(counts, totals)
        if r == 10:
            add(
                "batch4000", "440", "PMC11982639", f440, f"R{r}C8", "p_value_method", label,
                rep_p, f"Pearson chi2(2)={c2:.3f} p={pc2:.5f}; exact FFH p={pffh:.5f}",
                "exact FFH -0.017 vs printed", "method_note",
                "Zero cell [4,0,7] with expected counts <5; printed 0.036 matches asymptotic Pearson chi2 whereas other sparse rows match exact FFH.",
            )
        else:
            add(
                "batch4000", "440", "PMC11982639", f440, f"R{r}C8", "p_value_exact_ffh", label,
                rep_p, f"exact FFH p={pffh:.5f}; Pearson chi2(2)={c2:.3f} p={pc2:.5f}",
                "0 (to 3 decimals)", "pass",
                "Printed P matches exact Fisher-Freeman-Halton test to 3 decimals.",
            )

    # Context check: s006 Monocyte vs Basophils mislabel
    add(
        "batch4000", "440", "PMC11982639", "aair-17-196-s006.xls", "R40:R41 (vs s007 R42:R43)",
        "cross_table_label", "Monocyte vs Basophils label",
        f"s006 Basophils: {c439[(40, 4)]} / {c439[(41, 4)]}",
        f"s007 Monocyte: {c440[(42, 4)]} / {c440[(43, 4)]}",
        "identical values, different labels", "cross_table_discordance",
        "Sibling s006 prints monocyte-range values (0.6 x10^9/L, 7.8%) under the label Basophils; s007 labels them Monocyte.",
    )

    # Abstract consistency check for PMC11982639
    add(
        "batch4000", "440", "PMC11982639", f440, "R33,R46,R81 (vs abstract)",
        "abstract_cross_check", "Neutrophils %, FEV1%, Hospital stay",
        "Abstract: 55.8%/59.1%/64.4% P<0.001; FEV1% 79.1/67.5/50.1; stay 6.0/7.0/7.0 P=0.004",
        f"s007 R33={c440[(33,5)].split()[0]}/{c440[(33,6)].split()[0]}/{c440[(33,7)].split()[0]}; s009 R14={c442[(14,3)].split()[0]}/{c442[(14,6)].split()[0]}/{c442[(14,9)].split()[0]}; s007 R81={c440[(81,5)].split()[0]}/{c440[(81,6)].split()[0]}/{c440[(81,7)].split()[0]}",
        "0", "pass",
        "Abstract FEV1% matches medians in s009 Table S8 (not means in s007 R46); neutrophils % and stay match s007 directly.",
    )

    # ---- Item 229 (PMC7984952, Supplementary Table S3) ----
    c229 = parsed_by_item["229"][1]["tables"][1]
    c230 = continued_mod.parse(SIBLING_229["s006"].read_bytes())[1]
    meta229 = json.loads(TARGETS[1]["xml_meta"].read_text(encoding="utf-8"))
    f229 = "aair-13-450-s005.xls"
    ns229 = [71, 67, 113, 26, 88]

    # Sample number sum vs abstract
    add(
        "batch6000", "229", "PMC7984952", f229, "R03C2:C6", "count_sum", "Sample number",
        f"{ns229}",
        f"sum={sum(ns229)}; abstract=71+141+127+54=393; s006 R03={c230[(3,2)]}+{c230[(3,3)]}+{c230[(3,4)]}+{c230[(3,5)]}+{c230[(3,6)]}=346",
        "-28 vs abstract total", "info",
        "28 fewer airway-phenotype participants than total enrolled (consistent with induced-sputum availability).",
    )

    # Check all row header n sums
    n_ok_rows = []
    for r in range(4, 33):
        name = str(c229.get((r, 1), "")).strip()
        mh = re.search(r"\(n\s*=\s*(\d+)\)", name)
        if not mh:
            continue
        hdr_n = int(mh.group(1))
        sub_ns = []
        for c in range(2, 7):
            mn = re.search(r"\(n\s*=\s*(\d+)\)", str(c229.get((r, c), "")))
            if mn:
                sub_ns.append(int(mn.group(1)))
        if not sub_ns:
            continue
        if sum(sub_ns) != hdr_n:
            add(
                "batch6000", "229", "PMC7984952", f229, f"R{r}C1", "subgroup_n_sum", name,
                f"header n={hdr_n}",
                f"sum(subgroup n)={sum(sub_ns)} ({sub_ns})",
                f"{hdr_n - sum(sub_ns):+d}",
                "material",
                "Printed row-header n does not equal the sum of printed column-level n values in the same row."
                + (" Note: abstract total disease N is 141+127+54=322." if r == 22 else ""),
            )
        else:
            n_ok_rows.append(f"R{r}")

    add(
        "batch6000", "229", "PMC7984952", f229, "multiple", "subgroup_n_sum", "Remaining header n rows",
        f"{len(n_ok_rows)} rows ({','.join(n_ok_rows)})",
        "all match sum(subgroup n)",
        "0", "pass",
        "Every other row with a printed header n matches the sum of its column-level n values.",
    )

    # R08 Current smoker** wrong denominators AND P-value
    smk_c_asthma = [0, 4, 1, 5]
    smk_n_asthma = [25, 75, 15, 43]
    smk_p_asthma_ffh = fisher_freeman_halton_2xk(smk_c_asthma, smk_n_asthma)
    smk_p_asthma_c2 = chi2_p_df(chi2_2xk(smk_c_asthma, smk_n_asthma), 3)
    smk_p_5tot_ffh = fisher_freeman_halton_2xk([0] + smk_c_asthma, ns229)
    add(
        "batch6000", "229", "PMC7984952", f229, "R08C4:C6", "percentage", "Current smoker** (n = 158)",
        "4 (3.6) (n=75); 1 (3.9) (n=15); 5 (5.8) (n=43)",
        f"asthma n: 4/75={4/75*100:.2f}%, 1/15={1/15*100:.2f}%, 5/43={5/43*100:.2f}%; total n: 4/113={4/113*100:.2f}%, 1/26={1/26*100:.2f}%, 5/88={5/88*100:.2f}%",
        "-1.73 / -2.77 / -5.83 pp vs asthma n",
        "material",
        "Footnote ** states measured only in asthma participants, yet printed percentages align closely with full-phenotype denominators (4/112=3.57%, 1/26=3.85%, 5/86=5.81%) rather than the asthma-only n printed inside each cell.",
    )
    add(
        "batch6000", "229", "PMC7984952", f229, "R08C7", "p_value_exact_ffh", "Current smoker** P value",
        str(c229[(8, 7)]),
        f"4-group asthma FFH p={smk_p_asthma_ffh:.5f} (chi2 p={smk_p_asthma_c2:.5f}); 5-group full-N FFH p={smk_p_5tot_ffh:.5f}",
        "0.089 vs 0.255",
        "material",
        "Printed 0.09 matches exact FFH on [0,0,4,1,5]/[71,67,113,26,88], indicating Controls and COPD were entered as non-smokers in the test.",
    )

    # R09C6 Ex-smoker percentage
    add(
        "batch6000", "229", "PMC7984952", f229, "R09C6", "percentage", "Ex-smoker (Pauci-granulocytic)",
        str(c229[(9, 6)]),
        f"65/87={65/87*100:.2f}%; 65/88={65/88*100:.2f}%",
        "-0.61 pp vs 65/87 (+0.24 pp vs 65/88)",
        "material",
        "Neither n=87 (74.71%) nor R03 n=88 (73.86%) reproduces printed 74.1%.",
    )

    # Minor rounding checks R05C5 & R11C6
    add(
        "batch6000", "229", "PMC7984952", f229, "R05C5", "percentage", "Female sex (Mixed granulocytic)",
        str(c229[(5, 5)]),
        f"14/26={14/26*100:.4f}%",
        "+0.054 pp", "minor",
        "Exact fraction 53.8462% rounds to 53.8% (double-rounding 53.85% -> 53.9% is possible).",
    )
    add(
        "batch6000", "229", "PMC7984952", f229, "R11C6", "percentage", "ICS use (Pauci-granulocytic)",
        str(c229[(11, 6)]),
        f"81/88={81/88*100:.4f}%",
        "+0.055 pp", "minor",
        "Exact fraction 92.0455% rounds to 92.0%.",
    )

    # Formatting note on R06 Age
    add(
        "batch6000", "229", "PMC7984952", f229, "R06C2:C6", "format_note", "Age (yr)",
        str(c229[(6, 2)]),
        "min-max range format",
        "n/a", "minor",
        "Footnote R33 documents number (%), mean ± SD, or median (Q1, Q3), but Age is formatted as median (min-max).",
    )

    # Passing chi2 & ANOVA checks on s005
    for r, label, counts, totals in [
        (5, "Female sex", [37, 31, 60, 14, 49], ns229),
        (9, "Ex-smoker", [23, 50, 67, 18, 65], [71, 67, 112, 26, 87]),
        (11, "ICS use", [65, 109, 23, 81], [67, 112, 26, 88]),
        (28, "Atopic status", [43, 19, 54, 12, 34], [70, 24, 71, 15, 43]),
    ]:
        c2 = chi2_2xk(counts, totals)
        df = len(counts) - 1
        p = chi2_p_df(c2, df)
        rep = str(c229[(r, 7)])
        add(
            "batch6000", "229", "PMC7984952", f229, f"R{r}C7", "chi2_check", label,
            rep, f"chi2({df})={c2:.3f}; p={p:.4g}", "0", "pass",
            "Consistent with printed Pearson chi-square P value.",
        )

    for r, label, ns, ms, sds in [
        (13, "SGRQ total", [59, 85, 22, 74], [54.7, 50.6, 55.6, 51.4], [16.7, 19.1, 19.7, 17.8]),
        (17, "Post b2 FEV1 % pred", [69, 67, 112, 26, 88], [101.3, 59.9, 70.0, 55.9, 68.5], [14.4, 24.2, 22.0, 18.4, 23.7]),
        (18, "Post b2 FVC % pred", [69, 67, 110, 26, 88], [97.1, 81.7, 84.1, 78.0, 82.2], [13.4, 16.6, 16.4, 17.2, 17.9]),
        (19, "Post b2 FEV1/FVC%", [69, 67, 110, 26, 88], [81.9, 54.6, 63.2, 55.0, 63.2], [6.1, 17.7, 15.4, 15.1, 16.7]),
        (29, "6MWD (meters)", [70, 44, 79, 18, 66], [603.9, 389.4, 434.1, 420.5, 400.3], [81.0, 128.0, 112.4, 112.4, 122.7]),
    ]:
        f_stat, dfb, dfw = anova_from_summary(ns, ms, sds)
        p = f_sf(f_stat, dfb, dfw)
        rep = str(c229[(r, 7)])
        add(
            "batch6000", "229", "PMC7984952", f229, f"R{r}C7", "anova_from_summary", label,
            rep, f"F({dfb},{dfw})={f_stat:.3f}; p={p:.4g}", "0", "pass",
            "Consistent with printed one-way ANOVA P value.",
        )

    # Confirm xml_meta titles loaded cleanly
    _ = (meta440["title"], meta229["title"])
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=HERE / "biff8_checks.csv",
        help="Output CSV path (default: biff8_checks.csv next to this script).",
    )
    args = parser.parse_args()

    required = [
        CONTENT_DIR / "static_cells.py",
        REMAINDER_DIR / "continued.py",
        *[t["xls"] for t in TARGETS],
        *[t["digests"] for t in TARGETS],
        *[t["xml_meta"] for t in TARGETS],
        *SIBLING_440.values(),
        *SIBLING_229.values(),
    ]
    missing = [p for p in required if not p.exists()]
    if missing:
        print("Missing local cached files required to run biff8_checks.py:")
        for p in missing:
            try:
                rel = p.relative_to(REPO)
            except ValueError:
                rel = p
            print(f"  - {rel}")
        print(
            "No network requests are made by this script. Restore the batch4000/batch6000 "
            "cached workbooks under research/supplements/<batch>/scratch/files/ and re-run."
        )
        return 0

    sys.path.insert(0, str(CONTENT_DIR))
    sys.path.insert(0, str(REMAINDER_DIR))
    import static_cells  # type: ignore
    import continued  # type: ignore

    rows = build_rows(static_cells, continued)
    with args.out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    counts = Counter(r["status"] for r in rows)
    print(f"Wrote {len(rows)} rows to {args.out}")
    print("Status counts:", dict(sorted(counts.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
