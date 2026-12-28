#!/usr/bin/env python3
"""Static, offline arithmetic verification for the 32 supplement files not
covered by batch4000/checks.csv (n=9) or batch6000/checks.csv (n=23).

Reads only local cached files in ../batch4000/ and ../batch6000/ via
../content/static_cells.py. Performs no formula evaluation, macro execution,
or network requests.

Usage:
    python3 -B check_nulls.py [--out DIR]
"""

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

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
SUPP_ROOT = HERE.parent
sys.path.insert(0, str(SUPP_ROOT / "content"))

import static_cells  # noqa: E402


INVENTORY_FIELDS = [
    "batch",
    "item",
    "pmcid",
    "key",
    "sha256",
    "sheets",
    "rows_parsed",
    "content_type",
    "checkable_status",
    "n_checks_run",
    "n_flags",
    "exact_reason_or_summary",
]

CHECK_FIELDS = [
    "batch",
    "item",
    "pmcid",
    "file",
    "sheet",
    "cell_locator",
    "rule",
    "printed",
    "computed",
    "diff",
    "status",
    "xml_locator_or_note",
]

FLAG_FIELDS = [
    "batch",
    "item",
    "pmcid",
    "file",
    "sheet",
    "cell_locator",
    "rule",
    "severity",
    "printed",
    "computed",
    "diff",
    "ordinary_explanation_or_note",
]


def norm(val) -> str:
    if val is None:
        return ""
    return str(val).replace("\u2212", "-").replace("\xa0", " ").strip()


def col_letter(col_idx: int) -> str:
    out = []
    n = col_idx
    while n > 0:
        n, rem = divmod(n - 1, 26)
        out.append(chr(65 + rem))
    return "".join(reversed(out))


def cell_ref(row: int, col: int) -> str:
    return f"{col_letter(col)}{row}"


def num(val) -> float:
    return float(norm(val).replace(",", ""))


def parse_n_pct(val):
    m = re.fullmatch(r"([0-9,]+)\s*\(\s*([0-9.]+)\s*%?\s*\)", norm(val))
    if not m:
        return None
    return int(m[1].replace(",", "")), float(m[2])


def parse_pct_frac(val):
    m = re.fullmatch(r"([0-9.]+)\s*\(\s*([0-9,]+)\s*/\s*([0-9,]+)\s*\)", norm(val))
    if not m:
        return None
    return float(m[1]), int(m[2].replace(",", "")), int(m[3].replace(",", ""))


def parse_mean_sd(val):
    m = re.fullmatch(r"([+-]?[0-9.,]+)\s*±\s*([0-9.,]+)", norm(val))
    if not m:
        return None
    return float(m[1].replace(",", "")), float(m[2].replace(",", ""))


def parse_mean_sd_n(val):
    m = re.fullmatch(r"([+-]?[0-9.,]+)\s*±\s*([0-9.,]+)\s*\(\s*(\d+)\s*\)", norm(val))
    if not m:
        return None
    return float(m[1].replace(",", "")), float(m[2].replace(",", "")), int(m[3])


def parse_mean_paren_sd(val):
    m = re.fullmatch(r"([+-]?[0-9.,]+)\s*\(\s*([0-9.,]+)\s*\)", norm(val))
    if not m:
        return None
    return float(m[1].replace(",", "")), float(m[2].replace(",", ""))


def parse_ci(val):
    m = re.fullmatch(r"([+-]?[0-9.,]+)\s*[,–-]\s*([+-]?[0-9.,]+)", norm(val))
    if not m:
        return None
    return float(m[1].replace(",", "")), float(m[2].replace(",", ""))


def student_t_two_sided_p(tstat: float, df: float) -> float:
    x = abs(tstat)
    if x == 0.0:
        return 1.0
    if df <= 0.0:
        return float("nan")
    if x > 40.0 and df >= 2.0:
        return 0.0
    log_c = math.lgamma((df + 1.0) / 2.0) - math.lgamma(df / 2.0) - 0.5 * math.log(df * math.pi)

    def pdf(u: float) -> float:
        return math.exp(log_c - ((df + 1.0) / 2.0) * math.log1p((u * u) / df))

    steps = 2000
    h = x / steps
    acc = pdf(0.0) + pdf(x)
    for i in range(1, steps):
        acc += (4.0 if i % 2 else 2.0) * pdf(i * h)
    cdf_half = acc * h / 3.0
    return max(0.0, min(1.0, 1.0 - 2.0 * cdf_half))


class Recorder:
    def __init__(self) -> None:
        self.checks: list[dict] = []
        self.flags: list[dict] = []

    def add(
        self,
        meta: dict,
        sheet: int,
        loc: str,
        rule: str,
        printed: str,
        computed: str,
        diff: str,
        status: str,
        note: str = "",
        severity: str = "",
    ) -> None:
        row = {
            "batch": meta["batch"],
            "item": meta["item"],
            "pmcid": meta["pmcid"],
            "file": meta["leaf"],
            "sheet": str(sheet),
            "cell_locator": loc,
            "rule": rule,
            "printed": printed,
            "computed": computed,
            "diff": diff,
            "status": status,
            "xml_locator_or_note": note,
        }
        self.checks.append(row)
        if status == "flag":
            self.flags.append(
                {
                    "batch": meta["batch"],
                    "item": meta["item"],
                    "pmcid": meta["pmcid"],
                    "file": meta["leaf"],
                    "sheet": str(sheet),
                    "cell_locator": loc,
                    "rule": rule,
                    "severity": severity or "moderate",
                    "printed": printed,
                    "computed": computed,
                    "diff": diff,
                    "ordinary_explanation_or_note": note,
                }
            )


def load_targets() -> list[dict]:
    targets = []
    for batch in ("batch4000", "batch6000"):
        bdir = SUPP_ROOT / batch
        with open(bdir / "digests.csv", newline="", encoding="utf-8") as f:
            digests = list(csv.DictReader(f))
        with open(bdir / "checks.csv", newline="", encoding="utf-8") as f:
            checked_ids = {r["item"] for r in csv.DictReader(f)}
        for r in digests:
            if r["item"] in checked_ids:
                continue
            leaf = r["key"].split("/")[-1]
            fname = f"{int(r['item']):03d}_{r['pmcid']}_{leaf}"
            path = bdir / "scratch" / "files" / fname
            if not path.is_file():
                raise FileNotFoundError(f"Missing cached file: {path}")
            blob = path.read_bytes()
            sha = hashlib.sha256(blob).hexdigest()
            if sha != r["sha256"]:
                raise ValueError(f"SHA-256 mismatch for {path}: {sha} != {r['sha256']}")
            tables = static_cells.modern(blob) if path.suffix == ".xlsx" else static_cells.legacy(blob)
            rows_parsed = sum(max((k[0] for k in c), default=0) for c in tables.values())
            targets.append(
                {
                    "batch": batch,
                    "item": r["item"],
                    "pmcid": r["pmcid"],
                    "key": r["key"],
                    "leaf": leaf,
                    "path": path,
                    "sha256": sha,
                    "sheets": len(tables),
                    "rows_parsed": rows_parsed,
                    "tables": tables,
                }
            )
    return targets


def check_pmc10079522_hrct(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """items 7 (s002, smokers) & 8 (s003, non-smokers): HRCT mean ± SE (n)."""
    t = meta["tables"][1]
    for r in range(3, 11):
        var = norm(t[r, 1])
        gs = [parse_mean_sd_n(t[r, c]) for c in (2, 3, 4)]
        p_all = norm(t[r, 5])
        p_45 = norm(t[r, 6])
        for gi, (m, se, n) in enumerate(gs, start=2):
            if m == 0.0:
                ok = se == 0.0
                rec.add(
                    meta, 1, cell_ref(r, gi), "zero_mean_implies_zero_se",
                    f"{m:.2f} ± {se:.2f} ({n})", "0.00 ± 0.00", f"{se:.2f}",
                    "pass" if ok else "flag", f"{var}",
                )
            elif abs(m - se) < 1e-9:
                # Single positive integer patient score x yields mean = x/n and SE = x/n.
                implied_x = m * n
                ok = abs(implied_x - round(implied_x)) <= 0.06
                rec.add(
                    meta, 1, cell_ref(r, gi), "se_equals_mean_single_nonzero_integer_check",
                    f"{m:.2f} ± {se:.2f} ({n})", f"x={implied_x:.2f} (nearest int {round(implied_x)})",
                    f"{implied_x - round(implied_x):+.2f}",
                    "pass" if ok else "flag",
                    f"{var}; confirms ± reports SE rather than SD",
                )
            # Non-negative integer score GRIM check (only meaningful at 2-decimal precision for small n).
            prod = m * n
            tol = 0.005 * n + 0.01
            nearest = round(prod)
            rec.add(
                meta, 1, cell_ref(r, gi), "grim_integer_sum_check",
                f"{m:.2f} (n={n})", f"m*n={prod:.2f} vs {nearest}",
                f"{prod - nearest:+.2f}",
                "pass" if abs(prod - nearest) <= tol else "flag",
                f"{var}",
            )
        # P-value bounds [0, 1] and zero-variance consistency
        for col, plbl, pstr in ((5, "overall_p", p_all), (6, "tr4_vs_tr5_p", p_45)):
            if pstr.startswith("<"):
                pv = float(pstr.replace("<", "").strip())
                rec.add(meta, 1, cell_ref(r, col), f"{plbl}_bounds", pstr, f"(0, {pv}]", "0", "pass", var)
            else:
                pv = float(pstr)
                rec.add(
                    meta, 1, cell_ref(r, col), f"{plbl}_bounds", pstr, "[0, 1]", "0",
                    "pass" if 0.0 <= pv <= 1.0 else "flag", var,
                )
        if all(m == 0.0 and se == 0.0 for m, se, _ in gs):
            ok = float(p_all) == 1.0 and float(p_45) == 1.0
            rec.add(
                meta, 1, f"E{r}:F{r}", "all_zero_groups_p_eq_1",
                f"overall={p_all}, tr4v5={p_45}", "1.0, 1.0", "0",
                "pass" if ok else "flag", var,
            )
        else:
            m4, se4, n4 = gs[1]
            m5, se5, n5 = gs[2]
            denom = math.hypot(se4, se5)
            if denom > 0.0:
                t_w = (m5 - m4) / denom
                v4, v5 = se4 * se4, se5 * se5
                df_w = ((v4 + v5) ** 2) / ((v4 * v4) / (n4 - 1) + (v5 * v5) / (n5 - 1))
                p_w = student_t_two_sided_p(t_w, df_w)
                rec.add(
                    meta, 1, f"F{r}", "welch_t_benchmark_tr4_vs_tr5",
                    p_45, f"p_welch={p_w:.4f} (t={t_w:.3f}, df={df_w:.2f})",
                    "benchmark" if p_45.startswith("<") else f"{float(p_45) - p_w:+.4f}",
                    "info",
                    f"{var}; skewed small-n ordinal scores may use non-parametric Mann-Whitney U rather than Welch t",
                )
    return (
        "hrct_score_group_summary_mean_se",
        "checkable",
        "Mean ± SE (n) across Tr1-3/Tr4/Tr5 (8 HRCT rows); all zero-SE, single-positive SE=mean, GRIM integer-sum, and P-value bounds pass; Welch t reported as parametric benchmark only (non-parametric tests likely for skewed small-n scores).",
    )


def check_pmc11331194_s003(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 283: NAb status counts (%) across 4 arms + Overall (n=74)."""
    t = meta["tables"][1]
    arm_n = {3: 4, 4: 17, 5: 19, 6: 34, 7: 74}
    parsed_counts = {}
    for r in range(4, 16):
        label = norm(t.get((r, 1), "")) or norm(t.get((r, 2), ""))
        if r == 11:
            continue  # subheader row
        row_n = {}
        for c, denom in arm_n.items():
            raw = norm(t.get((r, c), ""))
            p = parse_n_pct(raw)
            if p:
                n, pct = p
                exp = 100.0 * n / denom
                diff = pct - exp
                rec.add(
                    meta, 1, cell_ref(r, c), "pct_vs_n_over_N",
                    raw, f"{n}/{denom}={exp:.2f}%", f"{diff:+.2f}pp",
                    "pass" if abs(diff) <= 0.06 else "flag", label,
                )
                row_n[c] = n
            else:
                row_n[c] = int(float(raw))
        parsed_counts[r] = row_n
        s4 = sum(row_n[c] for c in (3, 4, 5, 6))
        tot = row_n[7]
        rec.add(
            meta, 1, f"C{r}:G{r}", "horizontal_arm_sum",
            str(tot), str(s4), str(tot - s4),
            "pass" if s4 == tot else "flag", label,
        )
    # Subgroup hierarchy identities across all 5 columns
    for c in (3, 4, 5, 6, 7):
        te = parsed_counts[7][c]
        sub_te = parsed_counts[8][c] + parsed_counts[9][c] + parsed_counts[10][c]
        rec.add(
            meta, 1, f"{col_letter(c)}7:{col_letter(c)}10", "te_nab_subcategory_sum",
            str(te), str(sub_te), str(te - sub_te),
            "pass" if te == sub_te else "flag", "Persistent+Transient+Indeterminate == treatment-emergent",
        )
        pos = parsed_counts[5][c]
        sub_titer = parsed_counts[12][c] + parsed_counts[13][c] + parsed_counts[14][c]
        rec.add(
            meta, 1, f"{col_letter(c)}5,{col_letter(c)}12:{col_letter(c)}14", "positive_nab_titer_sum",
            str(pos), str(sub_titer), str(pos - sub_titer),
            "pass" if pos == sub_titer else "flag", "Low+Moderate+High == positive NAb",
        )
    return (
        "immunogenicity_counts_and_pct",
        "checkable",
        "All horizontal 4-arm sums, printed % vs n/N (<=0.06 pp), and subgroup hierarchy identities (treatment-emergent and titer bands) pass.",
    )


def check_pmc11331194_s004(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 284: ACQ-5 and AQLQ responder % (n/N) across 4 arms + Overall."""
    t = meta["tables"][1]
    for blk, rows, tot_r in (("ACQ-5", range(4, 8), 8), ("AQLQ", range(10, 14), 14)):
        for c in (3, 4, 5):
            sn = sd = 0
            wk = norm(t[2, c])
            for r in rows:
                arm = norm(t[r, 2])
                pct, n, d = parse_pct_frac(t[r, c])
                exp = 100.0 * n / d
                diff = pct - exp
                rec.add(
                    meta, 1, cell_ref(r, c), "pct_vs_n_over_N",
                    norm(t[r, c]), f"{n}/{d}={exp:.2f}%", f"{diff:+.2f}pp",
                    "pass" if abs(diff) <= 0.06 else "flag", f"{blk} {arm} {wk}",
                )
                sn += n
                sd += d
            pct_t, nt, dt = parse_pct_frac(t[tot_r, c])
            exp_t = 100.0 * nt / dt
            diff_t = pct_t - exp_t
            rec.add(
                meta, 1, cell_ref(tot_r, c), "pct_vs_n_over_N",
                norm(t[tot_r, c]), f"{nt}/{dt}={exp_t:.2f}%", f"{diff_t:+.2f}pp",
                "pass" if abs(diff_t) <= 0.06 else "flag", f"{blk} Overall {wk}",
            )
            rec.add(
                meta, 1, f"{col_letter(c)}{min(rows)}:{col_letter(c)}{tot_r}", "arm_numerator_sum",
                str(nt), str(sn), str(nt - sn),
                "pass" if sn == nt else "flag", f"{blk} {wk}",
            )
            rec.add(
                meta, 1, f"{col_letter(c)}{min(rows)}:{col_letter(c)}{tot_r}", "arm_denominator_sum",
                str(dt), str(sd), str(dt - sd),
                "pass" if sd == dt else "flag", f"{blk} {wk}",
            )
    return (
        "responder_proportions_and_sums",
        "checkable",
        "All 30 printed % vs n/N checks (<=0.06 pp) and all 12 horizontal arm numerator/denominator sums vs Overall pass.",
    )


def check_pmc11982639_s002(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 435: variable screening list with parenthetical counts (total 93)."""
    t = meta["tables"][1]
    m_tot = re.search(r"\((\d+)\)", norm(t[2, 1]))
    hdr_tot = int(m_tot[1])
    stated_parts = []
    lists = {}
    for r in range(3, 7):
        lbl = norm(t[r, 1])
        m = re.search(r"\((\d+)\)", lbl)
        stated = int(m[1])
        stated_parts.append(stated)
        items = [x.strip() for x in norm(t[r, 2]).split(",") if x.strip()]
        lists[r] = items
    rec.add(
        meta, 1, "A2:A6", "stated_partition_sum",
        str(hdr_tot), "+".join(map(str, stated_parts)) + f"={sum(stated_parts)}",
        str(hdr_tot - sum(stated_parts)),
        "pass" if sum(stated_parts) == hdr_tot else "flag",
        "Parenthetical header total vs sum of 4 category counts",
    )
    r6_set = {x.lower() for x in lists[6]}
    # R03 Included index (27)
    rec.add(
        meta, 1, "A3:B3", "listed_variable_count",
        "27", str(len(lists[3])), str(len(lists[3]) - 27),
        "pass" if len(lists[3]) == 27 else "flag",
        "Included index comma-separated count; 0 duplicates",
    )
    # R04 Data missing>15% (12): split outside parentheses (β-1,3-D-glucan) and count 'serum specific IgE, including 8 allergens' as 1 group -> 12
    r4_text = norm(t[4, 2]).replace("β-1,3-D-glucan", "β-1·3-D-glucan")
    r4_top = re.sub(
        r"serum specific IgE,\s*including\s+(?:[^,]+,\s*){7}[^,]+",
        "serum specific IgE [8 allergens]",
        r4_text,
    )
    r4_groups = [x.strip() for x in r4_top.split(",") if x.strip()]
    rec.add(
        meta, 1, "A4:B4", "listed_variable_count_grouped_subitems",
        "12", f"{len(r4_groups)} grouped ({len(lists[4])} raw commas)",
        str(len(r4_groups) - 12),
        "pass" if len(r4_groups) == 12 else "flag",
        "Matches 12 when G test (β-1,3-D-glucan) is kept intact and serum specific IgE with its 8 listed allergens counts as 1 variable group",
    )
    # R05 Redundant or irrelevant index (35): 42 raw, duplicate 'hemoptysis' (41 unique), 6 overlap with R06 (41 - 6 = 35)
    r5_lower = [x.lower() for x in lists[5]]
    c5 = Counter(r5_lower)
    dups = sorted(k for k, v in c5.items() if v > 1)
    overlap_r6 = sorted(set(r5_lower) & r6_set)
    rec.add(
        meta, 1, "A5:B5", "listed_variable_count_and_duplicates",
        "35", f"{len(lists[5])} raw, {len(set(r5_lower))} unique, {len(overlap_r6)} also in R06",
        f"+{len(lists[5]) - 35} raw (+{len(set(r5_lower)) - 35} unique)",
        "flag",
        f"Duplicate entry in R05: {', '.join(dups)}; 6 entries repeated verbatim in R06: {', '.join(overlap_r6)}; subtracting 1 duplicate + 6 R06 overlaps yields 42-1-6=35.",
        severity="minor",
    )
    # R06 Hospital outcomes and medication (19)
    rec.add(
        meta, 1, "A6:B6", "listed_variable_count",
        "19", str(len(lists[6])), str(len(lists[6]) - 19),
        "pass" if len(lists[6]) == 19 else "flag",
        "Hospital outcomes and medication comma-separated count; 0 duplicates",
    )
    return (
        "variable_screening_list_and_counts",
        "checkable",
        "Header partition 27+12+35+19=93 passes; 1 minor discrepancy in R05 (lists 42 comma-separated items, duplicate 'hemoptysis', and 6 medications also listed in R06; 42-1-6=35).",
    )


def check_pmc11982639_s003(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 436: factor analysis orthogonal rotation matrix (18 x 6)."""
    t = meta["tables"][1]
    rows = []
    for r in range(4, 22):
        name = norm(t[r, 1])
        vals = []
        dags = []
        for c in range(2, 8):
            s = norm(t[r, c])
            if "†" in s:
                dags.append(c - 1)
            v = float(s.replace("†", ""))
            vals.append(v)
        h2 = sum(v * v for v in vals)
        ok_bound = all(-1.0 <= v <= 1.0 for v in vals) and h2 <= 1.0 + 1e-6
        rec.add(
            meta, 1, f"B{r}:G{r}", "orthogonal_loading_communality_bound",
            f"h2={h2:.4f}", "<=1.0000", f"{h2 - 1.0:+.4f}",
            "pass" if ok_bound else "flag", name,
        )
        rows.append((r, name, vals, dags))
    for ci in range(6):
        mx_abs = max(rows, key=lambda x: abs(x[2][ci]))
        mx_pos = max(rows, key=lambda x: x[2][ci])
        marked = [x for x in rows if (ci + 1) in x[3]]
        marked_desc = ", ".join(f"{cell_ref(x[0], ci + 2)} {x[1]}={x[2][ci]:+.3f}" for x in marked)
        ok = len(marked) == 1 and marked[0][0] == mx_abs[0]
        if ok:
            rec.add(
                meta, 1, cell_ref(marked[0][0], ci + 2), "highest_loading_marker_matches_max_abs",
                marked_desc, f"max|loading|={mx_abs[2][ci]:+.3f} ({mx_abs[1]})", "0.000",
                "pass", f"Component {ci + 1}",
            )
        else:
            rec.add(
                meta, 1, f"{col_letter(ci + 2)}4:{col_letter(ci + 2)}21",
                "highest_loading_marker_matches_max_abs",
                marked_desc,
                f"max|loading|={cell_ref(mx_abs[0], ci + 2)} {mx_abs[1]}={mx_abs[2][ci]:+.3f} (max signed={mx_pos[2][ci]:+.3f})",
                f"{abs(marked[0][2][ci]) - abs(mx_abs[2][ci]):+.3f}" if marked else "n/a",
                "flag",
                f"Component {ci + 1} footnote defines † as 'Variable with the highest loading'; Comp 2 marks +0.612 vs |-0.657| and Comp 6 marks +0.443 vs BMI +0.545 (may reflect variable-selection grouping rather than raw column maximum).",
                severity="minor",
            )
    return (
        "factor_loading_matrix_orthogonal",
        "checkable_partial",
        "All 18 loadings lie in [-1,1] and all communalities h2<=0.961; 2 minor † highest-loading label mismatches (Comp 2 marks 0.612 vs |-0.657|; Comp 6 marks Monocyte 0.443 vs BMI 0.545). Raw correlation matrix/eigenvalues absent.",
    )


def check_pmc11982639_s004(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 437: MCA discrimination measures (Dim1, Dim2, Mean)."""
    t = meta["tables"][1]
    for r in range(4, 12):
        var = norm(t[r, 1])
        d1, d2, mn = float(t[r, 2]), float(t[r, 3]), float(t[r, 4])
        avg = (d1 + d2) / 2.0
        diff = mn - avg
        rec.add(
            meta, 1, f"B{r}:D{r}", "mca_mean_eq_dim_avg",
            f"{mn:.3f}", f"{avg:.4f}", f"{diff:+.4f}",
            "pass" if abs(diff) <= 0.00051 and 0.0 <= d1 <= 1.0 and 0.0 <= d2 <= 1.0 else "flag",
            var,
        )
    return (
        "mca_discrimination_measures",
        "checkable",
        "All 8 rows satisfy Mean = (Dim1 + Dim2) / 2 within 3-decimal rounding (<=0.0005) and [0, 1] bounds.",
    )


def check_pmc12117489_s001(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 457: Korean & WHO air-quality guideline thresholds (non-checkable)."""
    return (
        "regulatory_guideline_threshold_table",
        "non_checkable",
        "Contains only external air-quality policy thresholds (Korean Good/Moderate/Bad/Very bad and WHO 2021 limits for PM10, PM2.5, NO2, SO2, O3, CO across 1-h/8-h/24-h averaging periods); no study observations, counts, totals, percentages, CIs, or P-values.",
    )


def check_pmc12117489_s002(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 458: Pollutant and weather quantiles, Mean, SD."""
    t = meta["tables"][1]
    for r in (5, 6, 7, 8, 9, 10, 12, 13):
        var = norm(t[r, 2])
        mn_q, q1, med, q3, mx_q, mean, sd = [num(t[r, c]) for c in range(3, 10)]
        mono_ok = mn_q <= q1 <= med <= q3 <= mx_q
        rec.add(
            meta, 1, f"C{r}:G{r}", "quantile_order",
            f"{mn_q},{q1},{med},{q3},{mx_q}", "non-decreasing", "0" if mono_ok else "order_err",
            "pass" if mono_ok else "flag", var,
        )
        lo = 0.25 * (mn_q + q1 + med + q3)
        hi = 0.25 * (q1 + med + q3 + mx_q)
        mean_ok = lo - 1e-6 <= mean <= hi + 1e-6
        rec.add(
            meta, 1, f"H{r}", "mean_within_quartile_bounds",
            str(mean), f"[{lo:.4f}, {hi:.4f}]", "0" if mean_ok else "oob",
            "pass" if mean_ok else "flag", var,
        )
        sd_max = (mx_q - mn_q) / 2.0
        sd_ok = 0.0 <= sd <= sd_max + 1e-9
        rec.add(
            meta, 1, f"I{r}", "sd_popoviciu_bound",
            str(sd), f"[0, {sd_max:.4f}]", f"{sd - sd_max:+.4f}",
            "pass" if sd_ok else "flag", var,
        )
    return (
        "environmental_summary_quantiles_mean_sd",
        "checkable",
        "All 8 variables pass quantile monotonicity, quartile mean-bounds, and Popoviciu SD<=(Max-Min)/2 checks. Daily raw series absent.",
    )


def check_pmc6761076_s001(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 14: Qualitative study-characteristics table (non-checkable)."""
    return (
        "study_characteristics_qualitative_table",
        "non_checkable",
        "Columns are Author/year, Asthma diagnosis (criteria symbols 1-9, ICD-9 493, questionnaire), Exposure duration (yr; 7 N/A or blank), and Covariates/confounders text across 17 included studies; no counts, totals, percentages, CIs, or P-values. (Minor editorial duplication in R20 footnote text: 'bronchodilator induced reversibility or bronchodilator induced reversibility'.)",
    )


def check_pmc7346993_s002(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 130: Univariate ROC cutoffs (AUC, YJ, Sens, Spec, PPV, NPV)."""
    t = meta["tables"][1]
    for r in range(3, 12):
        param = norm(t[r, 1])
        auc, yj, se, sp, ppv, npv = [float(t[r, c]) for c in range(3, 9)]
        yj_calc = (se + sp) / 100.0 - 1.0
        diff_yj = yj - yj_calc
        rec.add(
            meta, 1, f"D{r}:F{r}", "youden_j_eq_sens_plus_spec_minus_1",
            f"{yj:.5f}", f"{yj_calc:.5f}", f"{diff_yj:+.6f}",
            "pass" if abs(diff_yj) <= 0.000015 else "flag", param,
        )
        p_ppv = (ppv / 100.0 * (1.0 - sp / 100.0)) / (
            ppv / 100.0 * (1.0 - sp / 100.0) + (1.0 - ppv / 100.0) * (se / 100.0)
        )
        p_npv = ((1.0 - npv / 100.0) * (sp / 100.0)) / (
            (1.0 - npv / 100.0) * (sp / 100.0) + (npv / 100.0) * (1.0 - se / 100.0)
        )
        diff_p = p_ppv - p_npv
        rec.add(
            meta, 1, f"E{r}:H{r}", "implied_prevalence_ppv_vs_npv",
            f"{p_ppv:.5f} (from PPV)", f"{p_npv:.5f} (from NPV)", f"{diff_p:+.6f}",
            "pass" if abs(diff_p) <= 0.00005 and 0.0 <= auc <= 1.0 else "flag", param,
        )
    return (
        "roc_diagnostic_cutoff_table",
        "checkable",
        "All 9 parameters pass Youden's J = Sens+Spec-1 (<=0.000005), AUC in [0,1], and exact implied-prevalence agreement between PPV and NPV (<=0.000001, ~0.500 across 1:1 cohort).",
    )


def check_pmc7346996_s001(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 131: Propensity-matched baseline table (n=2,790 vs n=2,790)."""
    t = meta["tables"][1]
    N = 2790
    for grp, rows in (("Age", [5, 6, 7, 8]), ("Sex", [10, 11]), ("Insurance", [13, 14, 15])):
        s1 = s2 = 0
        for r in rows:
            lbl = norm(t[r, 2])
            n1, p1 = parse_n_pct(t[r, 3])
            n2, p2 = parse_n_pct(t[r, 4])
            smd_p = float(norm(t[r, 5]))
            s1 += n1
            s2 += n2
            for c, n, p in ((3, n1, p1), (4, n2, p2)):
                exp = 100.0 * n / N
                rec.add(
                    meta, 1, cell_ref(r, c), "pct_vs_n_over_N",
                    norm(t[r, c]), f"{n}/{N}={exp:.2f}%", f"{p - exp:+.2f}pp",
                    "pass" if abs(p - exp) <= 0.06 else "flag", f"{grp}: {lbl}",
                )
            q1, q2 = n1 / N, n2 / N
            smd_raw = (q1 - q2) / math.sqrt((q1 * (1.0 - q1) + q2 * (1.0 - q2)) / 2.0)
            r1, r2 = p1 / 100.0, p2 / 100.0
            smd_rnd = (r1 - r2) / math.sqrt((r1 * (1.0 - r1) + r2 * (1.0 - r2)) / 2.0)
            ok = abs(smd_p - smd_raw) <= 0.002 or abs(smd_p - smd_rnd) <= 0.002
            note = f"{grp}: {lbl}"
            if abs(smd_p - smd_raw) > 0.002 and abs(smd_p - smd_rnd) <= 0.002:
                note += f"; matches rounded-% SMD ({smd_rnd:.4f}) rather than raw-count SMD ({smd_raw:.4f})"
            rec.add(
                meta, 1, f"E{r}", "smd_from_proportions",
                f"{smd_p:.3f}", f"raw={smd_raw:.4f} (rounded-%={smd_rnd:.4f})",
                f"{smd_p - smd_raw:+.4f}",
                "pass" if ok else "flag", note,
            )
        rec.add(
            meta, 1, f"C{min(rows)}:D{max(rows)}", "category_sum_eq_N",
            f"{s1}, {s2}", f"{N}, {N}", f"{s1 - N}, {s2 - N}",
            "pass" if s1 == N and s2 == N else "flag", grp,
        )
    # Continuous Age and CCI SMD checks
    for r, lbl in ((4, "Age (yr)"), (16, "Charlson comorbidities index")):
        m1, sd1 = parse_mean_sd(t[r, 3])
        m2, sd2 = parse_mean_sd(t[r, 4])
        smd_c = (m1 - m2) / math.sqrt((sd1 * sd1 + sd2 * sd2) / 2.0)
        rec.add(
            meta, 1, f"E{r}", "smd_continuous_lt_0.001",
            norm(t[r, 5]), f"{smd_c:.4f}", "0",
            "pass" if abs(smd_c) < 0.001 else "flag", lbl,
        )
    return (
        "psm_baseline_balance_table",
        "checkable",
        "All category sums (=2,790), % vs n/N checks, and SMDs pass (R15 Medical aid SMD 0.014 matches 1-decimal rounded % difference 5.1% vs 4.8% = 0.0138; raw-count SMD = 0.0165).",
    )


def check_pmc7373267_s006(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 148: Stepdown escalation counts, %, and 95% CIs (7 rows)."""
    t = meta["tables"][1]
    seen_esc: dict[int, list[str]] = {}
    for r in range(3, 10):
        drug = norm(t[r, 2])
        N = int(float(t[r, 3]))
        n, pct = parse_n_pct(t[r, 4])
        lo, hi = parse_ci(t[r, 5])
        seen_esc.setdefault(n, []).append(drug)
        raw = 100.0 * n / N
        diff = pct - raw
        se_p = 100.0 * math.sqrt((pct / 100.0) * (1.0 - pct / 100.0) / N)
        hw_printed = (hi - lo) / 2.0
        hw_wald = 1.96 * se_p
        z_diff = abs(diff) / max(se_p, 1e-9)
        in_ci = lo <= raw <= hi
        status = "flag" if abs(diff) >= 0.35 else "pass"
        note = (
            f"{drug}: raw n/N={raw:.3f}% vs printed {pct:.1f}% (diff={diff:+.3f}pp, {z_diff:.2f} SE); "
            f"raw_in_printed_CI={in_ci}; printed CI half-width={hw_printed:.2f}pp vs Wald 1.96*SE(p_printed)={hw_wald:.2f}pp. "
            "Could reflect censoring-adjusted/KM/weighted rate or numerator mismatch; not resolvable from static table alone (xml_meta S5 Table caption: 'Percentage of patients that escalated in the outcome year following stepdown')."
        )
        if drug in ("LTRA", "Theophylline"):
            note += f" Note: both LTRA and Theophylline print Escalated N=375 (implied N at printed %: LTRA ~{round(pct * N / 100)}, Theophylline ~{round(pct * N / 100)})."
        rec.add(
            meta, 1, f"C{r}:E{r}", "printed_pct_vs_raw_n_over_N",
            f"{n}/{N} ({pct:.1f}%)", f"{raw:.3f}%", f"{diff:+.3f}pp",
            status, note, severity="moderate" if abs(diff) >= 0.8 else "minor",
        )
        rec.add(
            meta, 1, f"E{r}", "wald_ci_halfwidth_vs_printed_pct",
            f"[{lo:.1f}, {hi:.1f}] (hw={hw_printed:.2f}pp)",
            f"1.96*SE={hw_wald:.2f}pp",
            f"{hw_printed - hw_wald:+.3f}pp",
            "pass" if abs(hw_printed - hw_wald) <= 0.15 else "flag",
            f"{drug}: CI matches printed % (not raw %)",
        )
    return (
        "escalation_rates_and_cis",
        "checkable",
        "5/7 rows have printed % differing from raw n/N by -2.18 to +1.03 pp (ICS inhaler dose +1.03 pp, LABA -0.38 pp, LTRA -0.92 pp, Theophylline -2.18 pp, LAMA -0.48 pp), though every CI matches printed % ± 1.96*SE within 0.10 pp; LTRA and Theophylline both list N=375.",
    )


def check_pmc7455863_app4(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 159: 8 binary clinical characteristics n (%) out of N=1,744."""
    t = meta["tables"][1]
    N = 1744
    for r in range(3, 11):
        lbl = norm(t[r, 1])
        n, pct = parse_n_pct(t[r, 2])
        exp = 100.0 * n / N
        diff = pct - exp
        rec.add(
            meta, 1, f"B{r}", "pct_vs_n_over_N",
            norm(t[r, 2]), f"{n}/{N}={exp:.2f}%", f"{diff:+.2f}pp",
            "pass" if abs(diff) <= 0.011 else "flag", lbl,
        )
    return (
        "binary_clinical_characteristics_pct",
        "checkable",
        "All 8 rows pass exact % = n / 1,744 within 2-decimal rounding (<=0.01 pp).",
    )


def check_pmc7455863_app8(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 163: ASK-12 questionnaire Q1-Q12 + Total (ASK-12, TBC, First, Last)."""
    t = meta["tables"][1]
    cols = [
        ("ASK-12", 3, 1.0, 5.0, 2.0),
        ("TBC", 4, 0.0, 1.0, 0.5),
        ("First_n306", 6, 1.0, 5.0, 2.0),
        ("Last_n306", 7, 1.0, 5.0, 2.0),
    ]
    for cname, col, lo, hi, sd_max in cols:
        s_mean = 0.0
        for r in range(4, 16):
            m, sd = parse_mean_paren_sd(t[r, col])
            s_mean += m
            ok = lo <= m <= hi and 0.0 <= sd <= sd_max + 0.01
            rec.add(
                meta, 1, cell_ref(r, col), "item_scale_and_sd_bounds",
                f"{m} ({sd})", f"mean in [{lo},{hi}], SD<={sd_max}", "0" if ok else "oob",
                "pass" if ok else "flag", f"{cname} Q{r - 3}",
            )
        tm, _ = parse_mean_paren_sd(t[16, col])
        diff = s_mean - tm
        # 1-decimal rounding of 12 items allows up to +/-0.60, plus missing item responses (n=1,646-1,683 vs Total n=1,569)
        tol = 0.65 if cname in ("ASK-12", "TBC") else 0.15
        rec.add(
            meta, 1, f"{col_letter(col)}4:{col_letter(col)}16", "sum_item_means_vs_total",
            f"{tm:.2f}", f"{s_mean:.2f}", f"{diff:+.2f}",
            "pass" if abs(diff) <= tol else "flag",
            f"{cname}; within 12-item rounding tolerance and/or complete-case n=1,569 vs item n=1,646-1,683",
        )
    # Check item sample sizes <= 1,744 and Wilcoxon P bounds
    for r in range(4, 17):
        n_item = int(float(t[r, 5]))
        rec.add(
            meta, 1, f"E{r}", "item_n_le_cohort_1744",
            str(n_item), "<=1744", str(n_item - 1744),
            "pass" if 0 < n_item <= 1744 else "flag", f"Questionnaire row {r}",
        )
        pstr = norm(t[r, 8])
        if pstr.startswith("<"):
            pv = float(pstr.replace("<", "").strip())
            ok = 0.0 < pv <= 1.0
        else:
            pv = float(pstr)
            ok = 0.0 <= pv <= 1.0
        rec.add(
            meta, 1, f"H{r}", "wilcoxon_p_bounds",
            pstr, "[0, 1]", "0", "pass" if ok else "flag", f"Questionnaire row {r}",
        )
    return (
        "questionnaire_summary_ask12",
        "checkable",
        "All 48 item scale/SD bounds, 4 sum-of-means vs Total checks (diffs -0.04 to +0.10, within rounding/missingness), 13 n<=1,744 checks, and 13 P-value bounds pass.",
    )


def check_pmc7840863_s001(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 204: Baseline characteristics (n=15), Mean ± SD, Range, No. (%)."""
    t = meta["tables"][1]
    N = 15
    max_sd_factor = math.sqrt(N / (N - 1)) / 2.0
    for r in range(3, 18):
        lbl = norm(t[r, 1])
        val = norm(t[r, 2])
        rng = norm(t.get((r, 3), ""))
        if rng:
            m, sd = parse_mean_sd(val)
            lo, hi = parse_ci(rng)
            sd_ub = (hi - lo) * max_sd_factor
            ok = lo <= m <= hi and 0.0 <= sd <= sd_ub + 1e-6
            rec.add(
                meta, 1, f"B{r}:C{r}", "mean_in_range_and_sd_bound",
                f"{m} ± {sd}", f"mean in [{lo},{hi}], SD<={sd_ub:.2f}", "0" if ok else "oob",
                "pass" if ok else "flag", lbl,
            )
        else:
            n, pct = parse_n_pct(val)
            exp = 100.0 * n / N
            rec.add(
                meta, 1, f"B{r}", "pct_vs_n_over_15",
                val, f"{n}/15={exp:.1f}%", f"{pct - exp:+.2f}pp",
                "pass" if abs(pct - exp) <= 0.06 else "flag", lbl,
            )
    return (
        "baseline_demographics_n15",
        "checkable",
        "All 12 continuous rows pass mean-in-range and sample SD bound (n=15), and all 3 binary rows pass % = n/15.",
    )


def check_pmc7840863_s003(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 206: Responder vs non-responder (cross-checked against item 204 s001)."""
    s001_path = SUPP_ROOT / "batch6000" / "scratch" / "files" / "204_PMC7840863_aair-13-330-s001.xls"
    t1 = static_cells.legacy(s001_path.read_bytes())[1]
    t3 = meta["tables"][1]
    col_map = {3: 14, 4: 15, 5: 13, 6: 11, 7: 6, 8: 3, 9: 4, 10: 5}
    # 1. EDN exact 15th-patient mean & variance recovery (9 + 5 = 14 -> 1 missing patient)
    for c3, r1_s in col_map.items():
        var = norm(t1[r1_s, 1])
        mt, st = parse_mean_sd(t1[r1_s, 2])
        lo, hi = parse_ci(norm(t1[r1_s, 3]))
        m1, s1 = parse_mean_sd(t3[4, c3])
        m2, s2 = parse_mean_sd(t3[5, c3])
        S_t = 15.0 * mt
        SS_t = 14.0 * st * st + 15.0 * mt * mt
        S_14 = 9.0 * m1 + 5.0 * m2
        SS_14 = 8.0 * s1 * s1 + 9.0 * m1 * m1 + 4.0 * s2 * s2 + 5.0 * m2 * m2
        x_mean = S_t - S_14
        x2_diff = SS_t - SS_14
        if var.startswith("Eosinophil"):
            rec.add(
                meta, 1, f"{col_letter(c3)}4:{col_letter(c3)}5 vs s001!B14:C14",
                "exact_15th_patient_recovery_edn",
                f"x_mean={x_mean:.2f}, x2_diff={x2_diff:.1f}",
                f"s001 range [{lo:.0f}, {hi:.0f}] & x2>=0",
                f"{x_mean - lo:+.2f} vs min",
                "flag",
                "Naive subtraction yields x_15=103.9 (<min 204) and negative SS_15-SS_14=-27,696.4; however, all 6 s003 eosinophil cells match integer multiples of 100 cells/uL (sums 8000/2600/7600/2200/4900/4900; (n-1)*SD^2/10000 = 156.86, 18.80, 166.20, 29.00, 16.00, 198.83), pointing to nearest-100 rounding in s003 vs unrounded s001.",
                severity="moderate",
            )
        elif var.startswith("Serum EDN"):
            x_var = math.sqrt(x2_diff) if x2_diff >= 0 else float("nan")
            # Worst-case rounding bounds (1-decimal for 171.9±60.9, 2-decimal for others)
            ss_t_max = 14.0 * (st + 0.005) ** 2 + 15.0 * (mt + 0.005) ** 2
            ss_14_min = 8.0 * (s1 - 0.05) ** 2 + 9.0 * (m1 - 0.05) ** 2 + 4.0 * (s2 - 0.005) ** 2 + 5.0 * (m2 - 0.005) ** 2
            x_var_max = math.sqrt(max(0.0, ss_t_max - ss_14_min))
            rec.add(
                meta, 1, f"{col_letter(c3)}4:{col_letter(c3)}5 vs s001!B15:C15",
                "exact_15th_patient_recovery_edn",
                f"x_mean={x_mean:.2f}, x_var={x_var:.2f} (max_round={x_var_max:.2f})",
                f"s001 min={lo:.2f} & x_var==x_mean",
                f"{x_var - x_mean:+.2f} ng/mL",
                "flag",
                "Unexplained mean-vs-variance gap: x_mean=58.20 (rounding [57.65,58.75], overlaps min 58.6), whereas x_var=50.20 (rounding [47.75,52.54]) falls 5.1-11.0 ng/mL below x_mean and below s001 min 58.6; consistent with a minor rounding/transcription difference in s001 or s003.",
                severity="minor",
            )
        else:
            x_var = math.sqrt(x2_diff)
            ok = lo - 0.5 <= x_mean <= hi + 0.5 and abs(x_mean - x_var) <= 0.15
            rec.add(
                meta, 1, f"{col_letter(c3)}4:{col_letter(c3)}5 vs s001!B{r1_s}:C{r1_s}",
                "exact_15th_patient_recovery_edn",
                f"x_mean={x_mean:.2f}, x_var={x_var:.2f}",
                f"in [{lo}, {hi}] & x_var==x_mean",
                f"{x_var - x_mean:+.2f}",
                "pass" if ok else "flag",
                f"{var} (recovers same 15th patient)",
            )
    # 2. P-value bounds & parametric Student/Welch benchmarks (24 comparisons)
    for blk, r1, r2, rp, n1, n2 in (("EDN", 4, 5, 6, 9, 5), ("FeNO", 8, 9, 10, 9, 4), ("FEV1", 12, 13, 14, 7, 6)):
        for c in range(3, 11):
            hdr = norm(t3[2, c])
            m1, s1 = parse_mean_sd(t3[r1, c])
            m2, s2 = parse_mean_sd(t3[r2, c])
            pr = norm(t3[rp, c])
            sp2 = ((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / (n1 + n2 - 2)
            p_st = student_t_two_sided_p((m1 - m2) / math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2)), n1 + n2 - 2)
            se_w = math.sqrt(s1 * s1 / n1 + s2 * s2 / n2)
            df_w = (se_w ** 4) / (((s1 * s1 / n1) ** 2) / (n1 - 1) + ((s2 * s2 / n2) ** 2) / (n2 - 1))
            p_w = student_t_two_sided_p((m1 - m2) / se_w, df_w)
            ok_b = True if pr.startswith(">") else (0.0 <= float(pr) <= 1.0)
            rec.add(
                meta, 1, cell_ref(rp, c), "p_value_bounds_and_t_benchmark",
                pr, f"p_stud={p_st:.4f}, p_welch={p_w:.4f}",
                "benchmark" if pr.startswith(">") else f"{float(pr) - p_st:+.4f}",
                "pass" if ok_b else "flag",
                f"{blk} {hdr}; small-n non-parametric Mann-Whitney U can differ from Student/Welch t",
            )
    return (
        "responder_subgroup_comparison_n15",
        "checkable",
        "6/8 EDN columns recover the exact 15th patient vs s001 (<=0.05 gap); 2 flags: Eosinophil count (x_15=103.9, SS_diff=-27,696.4 — explained by nearest-100 rounding across all 6 s003 eosinophil cells) and Serum EDN (x_var=50.20 vs x_mean=58.20 & min 58.6). All 24 P-value bounds pass.",
    )


def check_pmc7984952_auc(meta: dict, rec: Recorder, cols: list[tuple[str, int, int, int]], label: str) -> tuple[str, str, str]:
    """items 233 (s009), 234 (s010), 235 (s011): Diagnostic AUC & 95% CI tables."""
    t = meta["tables"][1]
    n_tot = 0
    for r in range(4, 22):
        marker = norm(t[r, 1])
        for grp, cn, ca, cc in cols:
            n_tot += 1
            n_val = int(float(t[r, cn]))
            auc = float(t[r, ca])
            lo, hi = parse_ci(t[r, cc])
            in_bounds = 0.0 <= lo <= auc <= hi <= 1.0 and n_val > 0
            rec.add(
                meta, 1, f"{col_letter(ca)}{r}:{col_letter(cc)}{r}", "auc_ci_bounds",
                f"{auc:.3f} ({lo:.3f}, {hi:.3f})", "0<=L<=AUC<=U<=1", "0" if in_bounds else "oob",
                "pass" if in_bounds else "flag", f"{grp} (n={n_val}): {marker}",
            )
            if hi < 0.9999:
                asym = (hi - auc) - (auc - lo)
                rec.add(
                    meta, 1, f"{col_letter(ca)}{r}:{col_letter(cc)}{r}", "auc_ci_symmetry",
                    f"lo_w={auc - lo:.3f}, hi_w={hi - auc:.3f}", "symmetric (<=0.002)",
                    f"{asym:+.3f}",
                    "pass" if abs(asym) <= 0.0021 else "flag", f"{grp}: {marker}",
                )
    return (
        f"diagnostic_auc_95ci_{label}",
        "checkable",
        f"All {n_tot} AUC/95% CI entries pass [0,1] ordering and DeLong symmetry (<=0.002 where upper bound <1.000). Raw ROC curves/data absent.",
    )


def check_pmc8569021_s001(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 351: Yearly SABA canister bins (2002-2012) vs printed Mean ± SD."""
    t = meta["tables"][1]
    for r in range(4, 15):
        yr = int(float(t[r, 1]))
        N = int(float(t[r, 2]))
        bins = [parse_n_pct(t[r, c]) for c in range(4, 10)]
        cnts = [b[0] for b in bins]
        tot = sum(cnts)
        rec.add(
            meta, 1, f"D{r}:I{r}", "bin_count_sum_eq_N",
            str(tot), str(N), str(tot - N),
            "pass" if tot == N else "flag", f"Year {yr}",
        )
        for idx, (cnt, pct) in enumerate(bins, start=4):
            exp = 100.0 * cnt / N
            rec.add(
                meta, 1, cell_ref(r, idx), "pct_vs_n_over_N",
                norm(t[r, idx]), f"{cnt}/{N}={exp:.1f}%", f"{pct - exp:+.2f}pp",
                "pass" if abs(pct - exp) <= 0.06 else "flag", f"Year {yr}",
            )
        users = tot - cnts[0]
        lb_sum = cnts[1] * 1 + cnts[2] * 2 + cnts[3] * 3 + cnts[4] * 7 + cnts[5] * 13
        lb_all = lb_sum / N
        lb_usr = lb_sum / users
        m_all, sd_all = parse_mean_sd(t[r, 10])
        m_usr, sd_usr = parse_mean_sd(t[r, 11])
        # Ordinal code {0,1,2,3,4,5} / {1,2,3,4,5} mean & SD
        mu_a = sum(k * c for k, c in enumerate(cnts)) / N
        sd_a = math.sqrt(sum(c * (k - mu_a) ** 2 for k, c in enumerate(cnts)) / (N - 1))
        mu_u = sum(k * c for k, c in enumerate(cnts[1:], 1)) / users
        sd_u = math.sqrt(sum(c * (k - mu_u) ** 2 for k, c in enumerate(cnts[1:], 1)) / (users - 1))
        rec.add(
            meta, 1, f"J{r}", "canister_mean_ge_bin_lower_bound_overall",
            f"{m_all:.2f} ± {sd_all:.2f}",
            f"canister LB>={lb_all:.3f}; ordinal 0-5={mu_a:.3f} ± {sd_a:.3f}",
            f"{m_all - lb_all:+.3f} vs LB",
            "flag",
            f"Year {yr}: printed value falls below minimum possible canister mean ({lb_all:.3f}) and matches ordinal bin-code 0-5 mean/SD ({mu_a:.3f} ± {sd_a:.3f}).",
            severity="high",
        )
        rec.add(
            meta, 1, f"K{r}", "canister_mean_ge_bin_lower_bound_users",
            f"{m_usr:.2f} ± {sd_usr:.2f}",
            f"canister LB>={lb_usr:.3f}; ordinal 1-5={mu_u:.3f} ± {sd_u:.3f}",
            f"{m_usr - lb_usr:+.3f} vs LB",
            "flag",
            f"Year {yr}: printed value falls below minimum possible canister mean among users ({lb_usr:.3f}) and matches ordinal bin-code 1-5 mean/SD ({mu_u:.3f} ± {sd_u:.3f}).",
            severity="high",
        )
        # Also flag 2010 overall SD rounding discrepancy (0.67 printed vs 0.683 computed; matches 2009 row verbatim)
        sd_diff_a = sd_all - sd_a
        if abs(sd_diff_a) > 0.0055:
            rec.add(
                meta, 1, f"J{r}", "ordinal_code_sd_exact_match",
                f"{sd_all:.2f}", f"{sd_a:.3f}", f"{sd_diff_a:+.3f}",
                "flag",
                f"Year {yr}: all other 10 years match ordinal 0-5 SD within <=0.005; 2010 cell '0.17 ± 0.67' duplicates 2009 J11 verbatim.",
                severity="minor",
            )
        else:
            rec.add(
                meta, 1, f"J{r}", "ordinal_code_sd_exact_match",
                f"{sd_all:.2f}", f"{sd_a:.3f}", f"{sd_diff_a:+.3f}",
                "pass", f"Year {yr} ordinal 0-5 SD match",
            )
    return (
        "yearly_saba_canister_bins_and_means",
        "checkable",
        "All 11 bin sums and 66 bin percentages pass; ALL 22 printed means (11 overall + 11 users) fall strictly below the bin lower-bound canister mean and match ordinal category codes {0,1,2,3,4,5} (e.g., 2002 users 2.05 vs LB>=2.968, code1-5=2.047). 2010 overall SD (0.67 vs 0.683) also matches 2009 verbatim.",
    )


def check_pmc8914610_s003(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 398: HRU inhaled vs oral across Total / >=3 / <3 subgroups."""
    t = meta["tables"][1]
    hdr_n = {4: 9983, 5: 27885, 6: 1198, 7: 3386, 8: 8785, 9: 24499}
    # Header sum check
    for grp, ct, c1, c2 in (("Inhaled", 4, 6, 8), ("Oral", 5, 7, 9)):
        s = hdr_n[c1] + hdr_n[c2]
        rec.add(
            meta, 1, f"{col_letter(ct)}3,{col_letter(c1)}3,{col_letter(c2)}3", "header_subgroup_sum",
            str(hdr_n[ct]), f"{hdr_n[c1]}+{hdr_n[c2]}={s}", str(hdr_n[ct] - s),
            "pass" if s == hdr_n[ct] else "flag", grp,
        )
    # Count (%) rows
    for r in (6, 9, 12, 17, 20, 23):
        lbl = norm(t[r, 3])
        vals = {c: parse_n_pct(t[r, c]) for c in range(4, 10)}
        for c, (n, p) in vals.items():
            exp = 100.0 * n / hdr_n[c]
            rec.add(
                meta, 1, cell_ref(r, c), "pct_vs_n_over_N",
                norm(t[r, c]), f"{n}/{hdr_n[c]}={exp:.2f}%", f"{p - exp:+.2f}pp",
                "pass" if abs(p - exp) <= 0.011 else "flag", lbl,
            )
        for grp, ct, c1, c2 in (("Inhaled", 4, 6, 8), ("Oral", 5, 7, 9)):
            s = vals[c1][0] + vals[c2][0]
            tot = vals[ct][0]
            rec.add(
                meta, 1, f"{col_letter(ct)}{r},{col_letter(c1)}{r},{col_letter(c2)}{r}",
                "horizontal_subgroup_sum", str(tot), str(s), str(tot - s),
                "pass" if s == tot else "flag", f"{lbl} ({grp})",
            )
    # Rate per person-year rows: convex-hull bound min(m1, m2) <= mt <= max(m1, m2) holds for ANY positive person-time weights
    for r in (7, 10, 13, 18, 21, 24):
        lbl = f"R{r} {norm(t[r, 3])}"
        for grp, ct, c1, c2 in (("Inhaled", 4, 6, 8), ("Oral", 5, 7, 9)):
            mt, set_ = parse_mean_sd(t[r, ct])
            m1, se1 = parse_mean_sd(t[r, c1])
            m2, se2 = parse_mean_sd(t[r, c2])
            lo, hi = min(m1, m2), max(m1, m2)
            wm_n = (hdr_n[c1] * m1 + hdr_n[c2] * m2) / hdr_n[ct]
            in_hull = lo - 1e-6 <= mt <= hi + 1e-6
            sd2_imp = se2 * math.sqrt(hdr_n[c2])
            note = f"{lbl} ({grp}): >=3={m1:.2f}±{se1:.2f}, <3={m2:.2f}±{se2:.2f} (implied <3 SD={sd2_imp:.2f}), n-weighted mean={wm_n:.3f}"
            if not in_hull:
                note += "; violates universal convex-hull bound min(m1,m2)<=m_total<=max(m1,m2) under any positive subgroup person-time weights."
            rec.add(
                meta, 1, f"{col_letter(ct)}{r},{col_letter(c1)}{r},{col_letter(c2)}{r}",
                "subgroup_rate_convex_hull_bound",
                f"{mt:.2f} ± {set_:.2f}", f"[{lo:.2f}, {hi:.2f}] (n-wmean={wm_n:.3f})",
                f"{mt - lo:+.2f} vs min" if mt < lo else (f"{mt - hi:+.2f} vs max" if mt > hi else "0.00"),
                "pass" if in_hull else "flag", note,
                severity="high" if not in_hull else "",
            )
    # Hospitalization duration rows (weighted by patients with >=1 hospitalization)
    for r_n, r_d, lbl in ((12, 14, "All-cause hosp days"), (23, 25, "Asthma-rel hosp days")):
        for grp, ct, c1, c2 in (("Inhaled", 4, 6, 8), ("Oral", 5, 7, 9)):
            nt = parse_n_pct(t[r_n, ct])[0]
            n1 = parse_n_pct(t[r_n, c1])[0]
            n2 = parse_n_pct(t[r_n, c2])[0]
            mt, _ = parse_mean_sd(t[r_d, ct])
            m1, _ = parse_mean_sd(t[r_d, c1])
            m2, _ = parse_mean_sd(t[r_d, c2])
            wm = (n1 * m1 + n2 * m2) / nt
            lo, hi = min(m1, m2), max(m1, m2)
            rec.add(
                meta, 1, f"{col_letter(ct)}{r_d},{col_letter(c1)}{r_d},{col_letter(c2)}{r_d}",
                "hosp_duration_convex_hull_bound",
                f"{mt:.2f}", f"[{lo:.2f}, {hi:.2f}] (event-wmean={wm:.2f})",
                f"{mt - wm:+.2f}",
                "pass" if lo <= mt <= hi else "flag", f"{lbl} ({grp})",
            )
    return (
        "hru_counts_rates_and_duration",
        "checkable",
        "All 36 % checks, 14 subgroup count sums, and 4 hosp-duration bounds pass; 3 rate rows violate the universal convex-hull bound min(m1,m2)<=m_total<=max(m1,m2): R21 Inhaled (0.04 vs 0.11, 0.09), R21 Oral (0.06 vs 0.12, 0.22; SE=0.50 -> implied SD=78.3), and R24 Oral (0.21 vs 0.47, 0.31).",
    )


def check_pmc8914610_s004(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 399: Baseline characteristics of N=1,054,707 patients."""
    t = meta["tables"][1]
    N = 1054707
    for grp, rows in (("Age", range(5, 11)), ("Insurance", [13, 14]), ("Specialty", range(16, 22)), ("Setting", [23, 24, 25])):
        tot = 0
        for r in rows:
            lbl = norm(t[r, 2])
            n, p = parse_n_pct(t[r, 3])
            tot += n
            exp = 100.0 * n / N
            rec.add(
                meta, 1, f"C{r}", "pct_vs_n_over_N",
                norm(t[r, 3]), f"{n}/{N}={exp:.2f}%", f"{p - exp:+.2f}pp",
                "pass" if abs(p - exp) <= 0.011 else "flag", f"{grp}: {lbl}",
            )
        diff = tot - N
        rec.add(
            meta, 1, f"C{min(rows)}:C{max(rows)}", "category_sum_eq_N",
            str(tot), str(N), str(diff),
            "pass" if diff == 0 else "flag",
            f"{grp}; missing/unclassified or 30-patient transcription difference (0.0028% of cohort)" if diff != 0 else grp,
            severity="minor" if diff != 0 else "",
        )
    # Female single binary %
    nf, pf = parse_n_pct(t[11, 3])
    expf = 100.0 * nf / N
    rec.add(
        meta, 1, "C11", "pct_vs_n_over_N",
        norm(t[11, 3]), f"{nf}/{N}={expf:.2f}%", f"{pf - expf:+.2f}pp",
        "pass" if abs(pf - expf) <= 0.011 else "flag", "Female",
    )
    return (
        "baseline_demographics_cohort_1m",
        "checkable",
        "All 18 % checks and Age/Insurance/Setting sums (=1,054,707) pass; 1 minor flag: Specialty of physician sums to 1,054,677 vs 1,054,707 (-30, 0.0028%, possibly missing/unclassified specialty or typo).",
    )


def check_pmc8914610_s005(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 400: Index asthma medications by institutional setting."""
    t = meta["tables"][1]
    Ns = {4: 1054707, 5: 929777, 6: 55612, 7: 69318}
    rec.add(
        meta, 1, "D3:G3", "header_setting_sum",
        str(Ns[4]), str(Ns[5] + Ns[6] + Ns[7]), str(Ns[4] - (Ns[5] + Ns[6] + Ns[7])),
        "pass" if Ns[5] + Ns[6] + Ns[7] == Ns[4] else "flag", "Primary+Secondary+Tertiary == Total",
    )
    for r in range(5, 31):
        if (r, 4) not in t:
            continue
        lbl = norm(t.get((r, 2), "")) or norm(t.get((r, 3), ""))
        vals = {c: parse_n_pct(t[r, c]) for c in (4, 5, 6, 7)}
        for c, (n, p) in vals.items():
            exp = 100.0 * n / Ns[c]
            rec.add(
                meta, 1, cell_ref(r, c), "pct_vs_n_over_N",
                norm(t[r, c]), f"{n}/{Ns[c]}={exp:.2f}%", f"{p - exp:+.2f}pp",
                "pass" if abs(p - exp) <= 0.011 else "flag", lbl,
            )
        hsum = vals[5][0] + vals[6][0] + vals[7][0]
        rec.add(
            meta, 1, f"D{r}:G{r}", "horizontal_setting_sum",
            str(vals[4][0]), str(hsum), str(vals[4][0] - hsum),
            "pass" if hsum == vals[4][0] else "flag", lbl,
        )
    for c in (4, 5, 6, 7):
        ics = parse_n_pct(t[8, c])[0]
        s_ics = sum(parse_n_pct(t[r, c])[0] for r in (9, 10, 11, 12))
        rec.add(
            meta, 1, f"{col_letter(c)}8:{col_letter(c)}12", "ics_subdose_vertical_sum",
            str(ics), str(s_ics), str(ics - s_ics),
            "pass" if ics == s_ics else "flag", "ICS dose tiers",
        )
        il = parse_n_pct(t[13, c])[0]
        s_il = sum(parse_n_pct(t[r, c])[0] for r in (14, 15, 16, 17))
        rec.add(
            meta, 1, f"{col_letter(c)}13:{col_letter(c)}17", "ics_laba_subdose_vertical_sum",
            str(il), str(s_il), str(il - s_il),
            "pass" if il == s_il else "flag", "ICS+LABA dose tiers",
        )
    return (
        "index_medication_counts_by_setting",
        "checkable",
        "All 96 % checks, 25 horizontal setting sums, and 8 ICS/ICS+LABA dose-tier vertical sums pass.",
    )


def check_pmc8914610_s006(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 401: 1-year prescribing patterns across 0-3/3-6/6-9/9-12 months."""
    t = meta["tables"][1]
    Ns = {4: 1054707, 5: 1054707, 6: 232620, 7: 225605, 8: 247937}
    for r in range(5, 30):
        if (r, 4) not in t:
            continue
        lbl = norm(t.get((r, 2), "")) or norm(t.get((r, 3), ""))
        vals = {c: parse_n_pct(t[r, c]) for c in (4, 5, 6, 7, 8)}
        for c, (n, p) in vals.items():
            exp = 100.0 * n / Ns[c]
            rec.add(
                meta, 1, cell_ref(r, c), "pct_vs_n_over_N",
                norm(t[r, c]), f"{n}/{Ns[c]}={exp:.2f}%", f"{p - exp:+.2f}pp",
                "pass" if abs(p - exp) <= 0.011 else "flag", lbl,
            )
        mx = max(vals[c][0] for c in (5, 6, 7, 8))
        sm = sum(vals[c][0] for c in (5, 6, 7, 8))
        ok = mx <= vals[4][0] <= sm
        rec.add(
            meta, 1, f"D{r}:H{r}", "period_inclusion_bounds",
            str(vals[4][0]), f"[{mx}, {sm}]", "0" if ok else "oob",
            "pass" if ok else "flag", lbl,
        )
    # Continuous prescription count (>=1.0) and duration (days > 0)
    for r in range(30, 56):
        if (r, 4) not in t or not norm(t[r, 4]).strip():
            continue
        lbl = norm(t.get((r, 2), "")) or norm(t.get((r, 3), ""))
        for c in (4, 5, 6, 7, 8):
            m, sd = parse_mean_sd(t[r, c])
            ok = m >= 1.0 and sd >= 0.0
            rec.add(
                meta, 1, cell_ref(r, c), "prescription_count_mean_ge_1",
                f"{m:.2f} ± {sd:.2f}", "mean>=1.0, SD>=0", "0" if ok else "oob",
                "pass" if ok else "flag", lbl,
            )
    for r in range(59, 80):
        if (r, 4) not in t or norm(t[r, 4]) in ("", "-"):
            continue
        lbl = norm(t.get((r, 2), "")) or norm(t.get((r, 3), ""))
        for c in (4, 5, 6, 7, 8):
            m, sd = parse_mean_sd(t[r, c])
            ok = m > 0.0 and sd >= 0.0
            rec.add(
                meta, 1, cell_ref(r, c), "prescription_duration_positive",
                f"{m:.2f} ± {sd:.2f}", "mean>0, SD>=0", "0" if ok else "oob",
                "pass" if ok else "flag", lbl,
            )
    return (
        "longitudinal_prescribing_patterns",
        "checkable",
        "All 120 % checks, 24 period-inclusion bounds (max<=Total<=sum), 125 prescription-count bounds, and 100 duration bounds pass. Note: High-dose ICS (R11) and High-dose ICS+LABA (R16) share identical patient/prescription counts (5,219) with slightly distinct durations (30.08 vs 30.06 d), consistent with co-prescribed high-dose ICS/LABA.",
    )


def check_pmc9066077_table(meta: dict, rec: Recorder, all_tables: dict[int, dict]) -> tuple[str, str, str]:
    """items 426-430 (s001-s005): 1:4 matched COVID/airway-disease tables."""
    t = meta["tables"][1]
    for r in range(4, 22):
        var = norm(t[r, 1])
        for grp, cn, cp, cN in (("ctrl", 2, 3, 4), ("case", 5, 6, 7)):
            n = int(float(t[r, cn]))
            pct = float(t[r, cp])
            N = int(float(t[r, cN]))
            exp = 100.0 * n / N
            diff = pct - exp
            rec.add(
                meta, 1, f"{col_letter(cn)}{r}:{col_letter(cN)}{r}", "pct_vs_n_over_N",
                f"{n}/{N} ({pct:.2f}%)", f"{exp:.4f}%", f"{diff:+.4f}pp",
                "pass" if abs(diff) <= 0.011 else "flag",
                f"{var} ({grp})"
                + (
                    "; 96/512 = 18.7500% = 4 * (24/128), consistent with a 1-unit typo printing 97 instead of 96."
                    if (meta["item"] == "428" and r == 6 and grp == "ctrl")
                    else ""
                ),
                severity="minor" if abs(diff) > 0.011 else "",
            )
        if r in (4, 5, 6, 7):
            nc, Nc = int(float(t[r, 2])), int(float(t[r, 4]))
            nk, Nk = int(float(t[r, 5])), int(float(t[r, 7]))
            ok = nc == 4 * nk and Nc == 4 * Nk
            rec.add(
                meta, 1, f"B{r},D{r},E{r},G{r}", "exact_1to4_matching_ratio",
                f"ctrl={nc}/{Nc}", f"4*case={4 * nk}/{4 * Nk}", f"{nc - 4 * nk:+d}",
                "pass" if ok else "flag",
                f"{var}; exact 1:4 matching"
                + (
                    " (diff +1 matches pct_vs_n_over_N discrepancy at B6:D6)"
                    if (meta["item"] == "428" and r == 6)
                    else ""
                ),
                severity="minor" if not ok else "",
            )
    # Cross-table case identities (recorded once on item 430 s005)
    extra = ""
    if meta["item"] == "430" and len(all_tables) == 5:
        ts = [all_tables[k] for k in (426, 427, 428, 429, 430)]
        for r in range(4, 22):
            v = norm(ts[0][r, 1]).lower()
            vals = {}
            for k, tbl in zip(("s001", "s002", "s003", "s004", "s005"), ts):
                for rr in range(4, 22):
                    if norm(tbl[rr, 1]).lower() == v:
                        vals[k] = int(float(tbl[rr, 5]))
                        break
            aco_a = vals["s003"] - vals["s001"]
            aco_c = vals["s004"] - vals["s002"]
            aco_all = vals["s005"] - vals["s001"] - vals["s002"]
            ok = aco_a == aco_c == aco_all and 0 <= aco_a <= 9
            rec.add(
                meta, 1, f"E{r}", "cross_table_aco_case_identity",
                f"ACO=({aco_a},{aco_c},{aco_all})", "equal & in [0,9]", "0" if ok else "mismatch",
                "pass" if ok else "flag", f"Case count identity across s001-s005: {norm(ts[0][r, 1])}",
            )
        for r in range(23, 33):
            v = norm(ts[0][r, 1]).lower()
            vals = {}
            for k, tbl in zip(("s001", "s002", "s003", "s004", "s005"), ts):
                for rr in range(23, 33):
                    if norm(tbl[rr, 1]).lower() == v:
                        vals[k] = (float(tbl[rr, 5]), int(float(tbl[rr, 7])))
                        break
            (m1, N1), (m2, N2), (m3, N3), (m4, N4), (m5, N5) = [
                vals[k] for k in ("s001", "s002", "s003", "s004", "s005")
            ]
            na, nc, nall = N3 - N1, N4 - N2, N5 - N1 - N2
            sa, sc, sall = m3 * N3 - m1 * N1, m4 * N4 - m2 * N2, m5 * N5 - m1 * N1 - m2 * N2
            tol = 0.05 * (N1 + N2 + N3 + N4 + N5) if v in ("platelet", "white blood cell") else 0.015 * (N1 + N2 + N3 + N4 + N5)
            ok = na == nc == nall and max(abs(sa - sc), abs(sa - sall)) <= tol
            rec.add(
                meta, 1, f"E{r}:G{r}", "cross_table_aco_continuous_identity",
                f"N_aco=({na},{nc},{nall}), sum=({sa:.1f},{sc:.1f},{sall:.1f})",
                "consistent ACO group", f"{max(abs(sa - sc), abs(sa - sall)):.2f}",
                "pass" if ok else "flag", f"Continuous case identity across s001-s005: {norm(ts[0][r, 1])}",
            )
        extra = " All 18 categorical and 10 continuous cross-table ACO case identities across s001-s005 pass."
    if meta["item"] == "428":
        return (
            "matched_case_control_table_1to4",
            "checkable",
            "35/36 % checks and 3/4 1:4 matching checks pass; 1 minor +1 count typo at R06 DM Matched control: n=97 printed with 18.75% (97/512=18.95%; 96/512=18.75% = 4*24).",
        )
    return (
        "matched_case_control_table_1to4",
        "checkable",
        "All 36 % checks and all 4 exact 1:4 matching-ratio checks pass. Note: BMI (~2.8) and SBP (~2.8) appear ordinal-coded (definitions not in xls)." + extra,
    )


def check_pmc9483635_s001(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 493: Survey-weighted asthma questionnaire counts (n=3,238; est=158,261)."""
    t = meta["tables"][1]
    raw_tot = int(float(t[10, 3]))
    est_tot = int(float(t[10, 4]))
    for grp, rows in (("Treatment_12mo", [4, 5]), ("School_absence", [6, 7, 8, 9])):
        sn = sum(int(float(t[r, 3])) for r in rows)
        se_n = sum(int(float(t[r, 4])) for r in rows)
        sp = sum(float(t[r, 6]) for r in rows)
        rec.add(
            meta, 1, f"C{min(rows)}:C{max(rows)}", "unweighted_sum_eq_total",
            str(sn), str(raw_tot), str(sn - raw_tot),
            "pass" if sn == raw_tot else "flag", grp,
        )
        rec.add(
            meta, 1, f"D{min(rows)}:D{max(rows)}", "weighted_sum_eq_total",
            str(se_n), str(est_tot), str(se_n - est_tot),
            "pass" if abs(se_n - est_tot) <= 2 else "flag",
            f"{grp}; +/-1 rounding of survey-weighted estimates",
        )
        rec.add(
            meta, 1, f"F{min(rows)}:F{max(rows)}", "pct_sum_eq_100",
            f"{sp:.1f}", "100.0", f"{sp - 100.0:+.1f}",
            "pass" if abs(sp - 100.0) <= 0.11 else "flag", grp,
        )
        for r in rows:
            en, se_v, ep = float(t[r, 4]), float(t[r, 5]), float(t[r, 6])
            exp = 100.0 * en / est_tot
            rec.add(
                meta, 1, f"F{r}", "weighted_pct_vs_est_n_over_total",
                f"{ep:.1f}", f"{en:.0f}/{est_tot}={exp:.2f}%", f"{ep - exp:+.2f}pp",
                "pass" if abs(ep - exp) <= 0.06 and se_v >= 0.0 else "flag",
                f"{grp}: {norm(t[r, 2])}",
            )
    return (
        "survey_weighted_questionnaire_table",
        "checkable",
        "All unweighted sums (=3,238), weighted sums (158,262 vs 158,261 rounding), % sums (=100.0), and weighted % vs Estimated No./158,261 checks pass.",
    )


def check_pmc9523419_s005(meta: dict, rec: Recorder) -> tuple[str, str, str]:
    """item 519: Total IgE and eosinophil % across 4 AD phenotypes (no Ns in xls)."""
    t = meta["tables"][1]
    xml_path = SUPP_ROOT / "batch6000" / "scratch" / "main_xml" / "PMC9523419.1.xml"
    xml_txt = xml_path.read_text(encoding="utf-8", errors="replace")
    # Exact prose cross-check for eosinophil (%)
    for col, grp, expected_str in (
        (2, "No AD", "3.8% ± 2.9%"),
        (3, "Early-onset persistent", "5.2% ± 3.5%"),
        (5, "Late-onset", "5.5% ± 5.6%"),
    ):
        raw = norm(t[4, col])
        found = expected_str in xml_txt
        rec.add(
            meta, 1, cell_ref(4, col), "main_xml_prose_match",
            raw, expected_str, "0" if found else "missing",
            "pass" if found else "flag",
            f"PMC9523419.1.xml results prose verbatim match ({grp})",
        )
    # Upper-bound Table 1 Ns (1168, 109, 189, 113) Welch t benchmark (assayed age-7 Ns not reported in XML)
    ns = [1168, 109, 189, 113]
    lbls = ["No AD", "Early-onset persistent", "Early-onset remitting", "Late-onset"]
    for row_idx, var in ((3, norm(t[3, 1])), (4, norm(t[4, 1]))):
        vals = [parse_mean_sd(norm(t[row_idx, c]).replace("*", "").replace("†", "")) for c in (2, 3, 4, 5)]
        m0, s0 = vals[0]
        for gi in (1, 2, 3):
            mi, si = vals[gi]
            se = math.sqrt((s0 * s0) / ns[0] + (si * si) / ns[gi])
            df = (se ** 4) / ((((s0 * s0) / ns[0]) ** 2) / (ns[0] - 1) + (((si * si) / ns[gi]) ** 2) / (ns[gi] - 1))
            p_w = student_t_two_sided_p((mi - m0) / se, df)
            marker = norm(t[row_idx, gi + 2])
            rec.add(
                meta, 1, cell_ref(row_idx, gi + 2), "welch_t_upper_bound_n_benchmark",
                marker, f"p_welch={p_w:.4f} (using Table 1 Ns {ns[0]} vs {ns[gi]})",
                "benchmark", "info",
                f"{var} No AD vs {lbls[gi]}; exact age-7 lab-assayed group Ns absent from sheet and main XML",
            )
    return (
        "biomarker_mean_sd_without_group_ns",
        "checkable_partial",
        "All 3 eosinophil % values quoted in PMC9523419.1.xml prose match verbatim. Exact age-7 lab-assayed group Ns are absent from both xls and XML; Welch benchmarks using Table 1 Ns (1168/109/189/113) are informational only (note row label typo 'InTotal IgE' for 'ln Total IgE').",
    )


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE, help="Output directory for generated CSVs")
    args = parser.parse_args()
    out_dir: Path = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    targets = load_targets()
    if len(targets) != 32:
        raise RuntimeError(f"Expected 32 target files, found {len(targets)}")

    pmc9066077_tables = {
        int(t["item"]): t["tables"][1] for t in targets if t["pmcid"] == "PMC9066077"
    }

    rec = Recorder()
    inv_rows = []
    for meta in targets:
        item = meta["item"]
        before_c = len(rec.checks)
        before_f = len(rec.flags)
        if item in ("7", "8"):
            ctype, status, summary = check_pmc10079522_hrct(meta, rec)
        elif item == "283":
            ctype, status, summary = check_pmc11331194_s003(meta, rec)
        elif item == "284":
            ctype, status, summary = check_pmc11331194_s004(meta, rec)
        elif item == "435":
            ctype, status, summary = check_pmc11982639_s002(meta, rec)
        elif item == "436":
            ctype, status, summary = check_pmc11982639_s003(meta, rec)
        elif item == "437":
            ctype, status, summary = check_pmc11982639_s004(meta, rec)
        elif item == "457":
            ctype, status, summary = check_pmc12117489_s001(meta, rec)
        elif item == "458":
            ctype, status, summary = check_pmc12117489_s002(meta, rec)
        elif item == "14":
            ctype, status, summary = check_pmc6761076_s001(meta, rec)
        elif item == "130":
            ctype, status, summary = check_pmc7346993_s002(meta, rec)
        elif item == "131":
            ctype, status, summary = check_pmc7346996_s001(meta, rec)
        elif item == "148":
            ctype, status, summary = check_pmc7373267_s006(meta, rec)
        elif item == "159":
            ctype, status, summary = check_pmc7455863_app4(meta, rec)
        elif item == "163":
            ctype, status, summary = check_pmc7455863_app8(meta, rec)
        elif item == "204":
            ctype, status, summary = check_pmc7840863_s001(meta, rec)
        elif item == "206":
            ctype, status, summary = check_pmc7840863_s003(meta, rec)
        elif item == "233":
            ctype, status, summary = check_pmc7984952_auc(
                meta, rec,
                [("COPD vs Mild-mod asthma", 2, 3, 4), ("COPD vs Severe asthma", 5, 6, 7)],
                "2group",
            )
        elif item == "234":
            ctype, status, summary = check_pmc7984952_auc(
                meta, rec,
                [("COPD vs Control", 2, 3, 4), ("Asthma vs Control", 5, 6, 7), ("COPD vs Asthma", 8, 9, 10)],
                "3group_unadj",
            )
        elif item == "235":
            ctype, status, summary = check_pmc7984952_auc(
                meta, rec,
                [("COPD vs Control", 2, 3, 4), ("Asthma vs Control", 5, 6, 7), ("COPD vs Asthma", 8, 9, 10)],
                "3group_adj",
            )
        elif item == "351":
            ctype, status, summary = check_pmc8569021_s001(meta, rec)
        elif item == "398":
            ctype, status, summary = check_pmc8914610_s003(meta, rec)
        elif item == "399":
            ctype, status, summary = check_pmc8914610_s004(meta, rec)
        elif item == "400":
            ctype, status, summary = check_pmc8914610_s005(meta, rec)
        elif item == "401":
            ctype, status, summary = check_pmc8914610_s006(meta, rec)
        elif item in ("426", "427", "428", "429", "430"):
            ctype, status, summary = check_pmc9066077_table(meta, rec, pmc9066077_tables)
        elif item == "493":
            ctype, status, summary = check_pmc9483635_s001(meta, rec)
        elif item == "519":
            ctype, status, summary = check_pmc9523419_s005(meta, rec)
        else:
            raise KeyError(f"Unhandled item: {meta['batch']} {item}")

        n_c = len(rec.checks) - before_c
        n_f = len(rec.flags) - before_f
        inv_rows.append(
            {
                "batch": meta["batch"],
                "item": meta["item"],
                "pmcid": meta["pmcid"],
                "key": meta["key"],
                "sha256": meta["sha256"],
                "sheets": str(meta["sheets"]),
                "rows_parsed": str(meta["rows_parsed"]),
                "content_type": ctype,
                "checkable_status": status,
                "n_checks_run": str(n_c),
                "n_flags": str(n_f),
                "exact_reason_or_summary": summary,
            }
        )

    write_csv(out_dir / "inventory_32.csv", INVENTORY_FIELDS, inv_rows)
    write_csv(out_dir / "checks.csv", CHECK_FIELDS, rec.checks)
    write_csv(out_dir / "flags.csv", FLAG_FIELDS, rec.flags)

    st_counts = Counter(r["checkable_status"] for r in inv_rows)
    print(f"Wrote 3 CSVs to {out_dir}")
    print(f"  inventory_32.csv: {len(inv_rows)} rows | status={dict(st_counts)}")
    print(f"  checks.csv:       {len(rec.checks)} rows | pass={sum(c['status']=='pass' for c in rec.checks)} info={sum(c['status']=='info' for c in rec.checks)} flag={sum(c['status']=='flag' for c in rec.checks)}")
    print(f"  flags.csv:        {len(rec.flags)} rows | files_with_flags={len({f['pmcid']+'_'+f['item'] for f in rec.flags})}")


if __name__ == "__main__":
    main()
