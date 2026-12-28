"""Offline static arithmetic checks for the 22 selected batch12000 workbooks.

Reads only local cached files in scratch/files/ via ../content/static_cells.py
(and ../remainder/continued.py as fallback for BIFF8 continued-SST streams).
Outputs checks.csv and flags.csv using the batch10000 schemas.

Usage:
    python3 -B verify.py [--out DIR]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
SUP = HERE.parent
FILES = HERE / "scratch" / "files"

sys.path.insert(0, str(SUP / "content"))
sys.path.insert(0, str(SUP / "remainder"))

import static_cells  # noqa: E402
import continued  # noqa: E402


def norm(val) -> str:
    if val is None:
        return ""
    return str(val).replace("\u2212", "-").replace("\xa0", " ").strip()


def parse_mean_sd(val):
    m = re.fullmatch(r"([+-]?[0-9]+(?:\.[0-9]+)?)\s*±\s*([0-9]+(?:\.[0-9]+)?)", norm(val))
    if not m:
        return None
    return float(m[1]), float(m[2])


def parse_npct(val):
    m = re.fullmatch(r"([0-9,]+)\s*\(\s*([0-9.]+)\s*%?\s*\)", norm(val).rstrip("*†‡"))
    if not m:
        return None
    return int(m[1].replace(",", "")), float(m[2])


def parse_frac_pct(val):
    m = re.fullmatch(r"([0-9,]+)\s*/\s*([0-9,]+)\s*\(\s*([0-9.]+)\s*%?\s*\)", norm(val))
    if not m:
        return None
    return int(m[1].replace(",", "")), int(m[2].replace(",", "")), float(m[3])


def parse_iqr(val):
    m = re.fullmatch(r"([0-9,.]+)\s*\(\s*([0-9,.]+)\s*[–-]\s*([0-9,.]+)\s*\)", norm(val))
    if not m:
        return None
    return (
        float(m[1].replace(",", "")),
        float(m[2].replace(",", "")),
        float(m[3].replace(",", "")),
    )


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    if x > (a + 1.0) / (a + b + 2.0):
        return 1.0 - betainc(b, a, 1.0 - x)
    lbeta = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    front = math.exp(math.log(x) * a + math.log(1.0 - x) * b - lbeta) / a
    tiny = 1e-30
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, 200):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-12:
            break
    return front * h


def student_t_p(t_abs: float, df: float) -> float:
    return betainc(df / 2.0, 0.5, df / (df + t_abs * t_abs))


def two_sample_p(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int) -> tuple[float, float]:
    sp2 = ((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / (n1 + n2 - 2)
    se_s = math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
    p_stud = student_t_p(abs(m1 - m2) / se_s, float(n1 + n2 - 2)) if se_s > 0 else 1.0
    v1, v2 = s1 * s1 / n1, s2 * s2 / n2
    se_w = math.sqrt(v1 + v2)
    df_w = ((v1 + v2) ** 2) / ((v1 * v1) / (n1 - 1) + (v2 * v2) / (n2 - 1)) if se_w > 0 else 1.0
    p_welch = student_t_p(abs(m1 - m2) / se_w, df_w) if se_w > 0 else 1.0
    return p_stud, p_welch


def pearson_p(r: float, n: int) -> float:
    if abs(r) >= 1.0:
        return 0.0
    t_abs = abs(r) * math.sqrt((n - 2) / (1.0 - r * r))
    return student_t_p(t_abs, float(n - 2))


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    n = a + b + c + d
    r1, r2, c1 = a + b, c + d, a + c

    def log_p(x: int) -> float:
        return (
            math.lgamma(r1 + 1) + math.lgamma(r2 + 1) + math.lgamma(c1 + 1) + math.lgamma(n - c1 + 1)
            - math.lgamma(n + 1) - math.lgamma(x + 1) - math.lgamma(r1 - x + 1)
            - math.lgamma(c1 - x + 1) - math.lgamma(r2 - c1 + x + 1)
        )

    p0 = math.exp(log_p(a))
    lo, hi = max(0, c1 - r2), min(r1, c1)
    return min(1.0, sum(math.exp(log_p(x)) for x in range(lo, hi + 1) if math.exp(log_p(x)) <= p0 * (1.0 + 1e-7)))


def chi2_p(a: int, b: int, c: int, d: int) -> float:
    n = a + b + c + d
    r1, r2, c1, c2 = a + b, c + d, a + c, b + d
    stat = 0.0
    for obs, row_t, col_t in ((a, r1, c1), (b, r1, c2), (c, r2, c1), (d, r2, c2)):
        exp = row_t * col_t / n
        if exp > 0:
            stat += (obs - exp) ** 2 / exp
    return math.erfc(math.sqrt(stat / 2.0))


def infer_denom(k: int, pct: float, n_max: int) -> int:
    if k == 0:
        return n_max
    return min(range(k, n_max + 1), key=lambda d: abs(100.0 * k / d - pct))


def check_p_str(p_str: str, *candidates: float, tol: float = 0.05) -> bool:
    s = norm(p_str)
    if s.startswith("<"):
        thresh = float(s[1:].strip())
        return any(c < thresh * 1.5 for c in candidates)
    p_rep = float(s)
    return any(abs(c - p_rep) <= tol for c in candidates)


def two_sample_p_feasible(p_str: str, m1: float, s1: float, n1: int, m2: float, s2: float, n2: int, eps: float) -> tuple[bool, float, float]:
    ps, pw = two_sample_p(m1, s1, n1, m2, s2, n2)
    d_lo = max(0.0, abs(m1 - m2) - 2.0 * eps)
    d_hi = abs(m1 - m2) + 2.0 * eps
    s1_lo, s2_lo = max(s1 - eps, 1e-6), max(s2 - eps, 1e-6)
    s1_hi, s2_hi = s1 + eps, s2 + eps
    p_lo_s, p_lo_w = two_sample_p(d_hi, s1_lo, n1, 0.0, s2_lo, n2)
    p_hi_s, p_hi_w = two_sample_p(d_lo, s1_hi, n1, 0.0, s2_hi, n2)
    s = norm(p_str)
    if s.startswith("<"):
        thresh = float(s[1:].strip())
        return (min(p_lo_s, p_lo_w) < thresh * 1.5), ps, pw
    p_rep = float(s)
    ok = (p_lo_s <= p_rep <= p_hi_s) or (p_lo_w <= p_rep <= p_hi_w)
    return ok, ps, pw


class CheckRecorder:
    def __init__(self) -> None:
        self.counts: dict[tuple[str, str, str], int] = Counter()
        self.flag_counts: dict[tuple[str, str, str], int] = Counter()
        self.flags: list[list] = []

    def check(self, item: str, pmcid: str, rule: str, ok: bool, cell: str = "", severity: str = "minor", detail: str = "") -> None:
        key = (item, pmcid, rule)
        self.counts[key] += 1
        if not ok:
            self.flag_counts[key] += 1
            self.flags.append([item, pmcid, rule, cell, severity, detail])

    def write(self, out_dir: Path) -> None:
        out_dir.mkdir(parents=True, exist_ok=True)
        chk_rows = sorted(
            ([it, pmc, rule, n, self.flag_counts.get((it, pmc, rule), 0)] for (it, pmc, rule), n in self.counts.items()),
            key=lambda x: (int(x[0]), x[2]),
        )
        with (out_dir / "checks.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["item", "pmcid", "rule", "comparisons", "flags"])
            w.writerows(chk_rows)
        with (out_dir / "flags.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["item", "pmcid", "rule", "cell", "severity", "detail"])
            w.writerows(self.flags)


def load_workbook(row: dict) -> dict[int, dict[tuple[int, int], object]]:
    item = int(row["item"])
    pmcid = row["pmcid"]
    leaf = Path(row["key"]).name
    p = FILES / f"{item:03d}_{pmcid}_{leaf}"
    blob = p.read_bytes()
    sha = hashlib.sha256(blob).hexdigest()
    if sha != row["sha256"]:
        raise ValueError(f"SHA-256 mismatch for {p}: {sha} != {row['sha256']}")
    if p.suffix.lower() == ".xlsx":
        return static_cells.modern(blob)
    try:
        return static_cells.legacy(blob)
    except ValueError as exc:
        if "continued strings" in str(exc).lower():
            return continued.parse(blob)
        raise


def verify_item_36(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in range(4, 10):
        age = norm(s[(r, 1)])
        for grp, cm, cf, ct in (("CC", 2, 3, 4), ("NC", 5, 6, 7), ("HC", 8, 9, 10)):
            mm, sm = parse_mean_sd(s[(r, cm)])
            mf, sf = parse_mean_sd(s[(r, cf)])
            mt, st = parse_mean_sd(s[(r, ct)])
            ok_mean = (min(mm, mf) - 0.005) <= mt <= (max(mm, mf) + 0.005)
            rec.check(
                item, pmcid, "eq5d_mean_range", ok_mean, f"R{r}C{ct}", "moderate",
                f"{age} {grp}: Total mean {mt} outside [{min(mm, mf)}, {max(mm, mf)}]",
            )
            for c, lbl, sd_val in ((cm, "Male", sm), (cf, "Female", sf), (ct, "Total", st)):
                ok_sd = sd_val <= 0.30
                detail = (
                    f"{age} {grp} {lbl}: printed {norm(s[(r, c)])} (SD={sd_val}; adjacent "
                    f"M={sm}, F={sf}, T={st}); consistent with a decimal-place/digit typo"
                )
                rec.check(item, pmcid, "eq5d_sd_bounds", ok_sd, f"R{r}C{c}", "high", detail)


def verify_item_37(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    n1, n2 = 137, 63
    for r in (3, 5, 23, 51, 52):
        var = norm(s[(r, 1)])
        m1, s1 = parse_mean_sd(s[(r, 3)])
        m2, s2 = parse_mean_sd(s[(r, 4)])
        eps = 0.005 if r == 51 else 0.05
        p_str = norm(s[(r, 5)])
        ok, ps, pw = two_sample_p_feasible(p_str, m1, s1, n1, m2, s2, n2, eps)
        t_se = abs(m1 - m2) / math.sqrt(s1 * s1 + s2 * s2)
        p_se = student_t_p(t_se, float(n1 + n2 - 2))
        rec.check(
            item, pmcid, "continuous_p_sd", ok, f"R{r}C3:C5", "moderate",
            f"{var}: {m1}±{s1} (n={n1}) vs {m2}±{s2} (n={n2}), printed P={p_str}; "
            f"assuming SD gives Student P={ps:.2e}, Welch P={pw:.2e}; if SE instead of SD, "
            f"t={t_se:.2f}, P={p_se:.3f} (skew/non-parametric test also possible)",
        )

    # Check footnote missing-data counts for comorbidity (*), symptom (†), and lab (‡) blocks
    fn_missing = {
        11: 0, 12: 0, 13: 1, 14: 2, 15: 1, 16: 1, 17: 1, 18: 1, 19: 1, 20: 1, 21: 1, 22: 1,
        27: 3, 28: 4, 29: 2, 30: 2,
        32: 64, 33: 36, 34: 66, 35: 143, 36: 152, 37: 24,
    }
    for r in range(4, 51):
        lbl = norm(s.get((r, 2)) or s.get((r, 1)))
        for c, n_hdr in ((3, n1), (4, n2)):
            raw = norm(s.get((r, c)))
            if not raw or "±" in raw:
                continue
            parsed = parse_npct(raw)
            if parsed is None:
                rec.check(
                    item, pmcid, "npct_format", False, f"R{r}C{c}", "note",
                    f"{lbl} (col {c}): printed bare numeric {raw!r} rather than n (%)",
                )
                continue
            k, pct = parsed
            if k == 0:
                ok_d = pct == 0.0
            else:
                d_match = infer_denom(k, pct, n_hdr)
                ok_d = abs(100.0 * k / d_match - pct) <= 0.06
            rec.check(
                item, pmcid, "npct_denom_feasible", ok_d, f"R{r}C{c}", "moderate",
                f"{lbl}: printed {raw} not within ±0.06 pp of any k/d for d<={n_hdr}",
            )

        if r in fn_missing:
            p1 = parse_npct(s.get((r, 3)))
            p2 = parse_npct(s.get((r, 4)))
            if p1 and p2:
                k1, pct1 = p1
                k2, pct2 = p2
                cands1 = [d for d in range(max(k1, 1), n1 + 1) if abs(100.0 * k1 / d - pct1) <= 0.06] if k1 > 0 else list(range(1, n1 + 1))
                cands2 = [d for d in range(max(k2, 1), n2 + 1) if abs(100.0 * k2 / d - pct2) <= 0.06] if k2 > 0 else list(range(1, n2 + 1))
                target_sum = 200 - fn_missing[r]
                ok_miss = any((d1 + d2) == target_sum for d1 in cands1 for d2 in cands2)
                rec.check(
                    item, pmcid, "missing_footnote_match", ok_miss, f"R{r}C3:C4", "minor",
                    f"{lbl}: printed {norm(s[(r, 3)])} and {norm(s[(r, 4)])}; implied denominators "
                    f"d1={cands1[:4]}, d2={cands2[:4]} (missing {200 - cands1[0] - cands2[0]}) vs "
                    f"footnote missing={fn_missing[r]} (omitted from footnote *)",
                )

    for r in (4, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 27, 28, 29, 30, 32, 33, 34, 35, 36, 37, 38, 40, 41, 42, 43, 45, 46, 47, 48, 49, 50):
        p_str = norm(s.get((r, 5)))
        p1 = parse_npct(s.get((r, 3)))
        p2 = parse_npct(s.get((r, 4)))
        if not (p_str and p1 and p2):
            continue
        k1, pct1 = p1
        k2, pct2 = p2
        d1 = infer_denom(k1, pct1, n1)
        d2 = infer_denom(k2, pct2, n2)
        pf = fisher_two_sided(k1, d1 - k1, k2, d2 - k2)
        pc = chi2_p(k1, d1 - k1, k2, d2 - k2)
        rec.check(
            item, pmcid, "categorical_p_check", check_p_str(p_str, pf, pc, tol=0.06), f"R{r}C5", "minor",
            f"R{r}: {k1}/{d1} vs {k2}/{d2}, printed P={p_str}, Fisher={pf:.3f}, chi2={pc:.3f}",
        )


def verify_item_38(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    expected_totals = {
        (15, 2): 197, (12, 2): 196, (18, 2): 198, (21, 2): 198,
        (3, 6): 136, (6, 6): 164, (9, 6): 134, (12, 6): 57, (15, 6): 48, (18, 6): 176,
    }
    for col_lbl, col_val, col_p in ((2, 3, 4), (6, 7, 8)):
        for r in range(3, 27):
            p_str = norm(s.get((r, col_p)))
            if not p_str:
                continue
            l1, l2 = norm(s[(r + 1, col_lbl)]), norm(s[(r + 2, col_lbl)])
            n1 = int(re.search(r"n\s*=\s*(\d+)", l1)[1])
            n2 = int(re.search(r"n\s*=\s*(\d+)", l2)[1])
            m1, s1 = parse_mean_sd(s[(r + 1, col_val)])
            m2, s2 = parse_mean_sd(s[(r + 2, col_val)])
            ok_p, ps, pw = two_sample_p_feasible(p_str, m1, s1, n1, m2, s2, n2, 0.005)
            rec.check(
                item, pmcid, "continuous_p_sd", ok_p, f"R{r}C{col_p}", "minor",
                f"{norm(s.get((r, col_lbl - 1)))}: {m1}±{s1} (n={n1}) vs {m2}±{s2} (n={n2}), "
                f"printed P={p_str}, Student P={ps:.3f}, Welch P={pw:.3f}",
            )
            if (r, col_lbl) in expected_totals:
                exp_n = expected_totals[(r, col_lbl)]
                rec.check(
                    item, pmcid, "cross_table_counts", (n1 + n2) == exp_n, f"R{r}C{col_lbl}", "moderate",
                    f"sum n={n1}+{n2}={n1 + n2} vs Item 37 footnote total {exp_n}",
                )


def verify_pmed_ci(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    pat = re.compile(r"([+-]?[0-9.]+)\s*\(\s*([+-]?[0-9.]+)\s+to\s+([+-]?[0-9.]+)\s*\)(\*?)")
    for (r, c), val in sorted(s.items()):
        m = pat.fullmatch(norm(val))
        if not m:
            continue
        est, lo, hi = float(m[1]), float(m[2]), float(m[3])
        star = m[4] == "*"
        rec.check(
            item, pmcid, "ci_containment", lo <= est <= hi, f"R{r}C{c}", "high",
            f"estimate {est} outside [{lo}, {hi}]",
        )
        sig_ci = (lo > 0.0) or (hi < 0.0)
        rec.check(
            item, pmcid, "ci_significance_star", star == sig_ci, f"R{r}C{c}", "minor",
            f"printed {norm(val)} star={star} vs CI excludes zero={sig_ci}",
        )


def verify_item_69(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for c, n_hdr in ((2, 27), (3, 36), (4, 208)):
        a, b = map(int, norm(s[(4, c)]).split(":"))
        rec.check(item, pmcid, "sex_ratio_sum", (a + b) == n_hdr, f"R4C{c}", "moderate", f"{a}+{b}!={n_hdr}")
    for (r, c), val in sorted(s.items()):
        raw = norm(val)
        fp = parse_frac_pct(raw)
        if fp:
            k, d, pct = fp
            exp = 100.0 * k / d
            rec.check(
                item, pmcid, "fraction_pct", abs(exp - pct) <= 0.06, f"R{r}C{c}", "moderate",
                f"printed {raw} vs {exp:.2f}%",
            )
            continue
        iqr = parse_iqr(raw)
        if iqr:
            med, q1, q3 = iqr
            rec.check(
                item, pmcid, "iqr_order", q1 <= med <= q3, f"R{r}C{c}", "moderate",
                f"IQR ordering violated: {raw}",
            )


def verify_famd(item: str, pmcid: str, s: dict, row_var: int, row_cum: int, col_end: int, rec: CheckRecorder) -> None:
    cum = 0.0
    for c in range(2, col_end + 1):
        cum += float(norm(s[(row_var, c)]))
        rep = float(norm(s[(row_cum, c)]))
        rec.check(
            item, pmcid, "famd_cumvar", abs(cum - rep) <= 0.01, f"R{row_cum}C{c}", "minor",
            f"cumulative sum {cum:.3f} vs printed {rep:.3f}",
        )


def verify_item_71(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    total_n = 0
    clusters = []
    for c in range(2, 7):
        m = re.search(r"n\s*=\s*(\d+),\s*([0-9.]+)%", norm(s[(2, c)]))
        n, pct = int(m[1]), float(m[2])
        total_n += n
        clusters.append((c, n, pct))
    rec.check(
        item, pmcid, "cluster_header_sum", total_n == 244, "R2C2:C6", "moderate",
        f"sum of clusters={total_n} vs CRSsNP+CRSwNP=244",
    )
    for c, n, pct in clusters:
        exp = 100.0 * n / total_n
        rec.check(
            item, pmcid, "cluster_header_sum", abs(exp - pct) <= 0.06, f"R2C{c}", "minor",
            f"printed {pct}% vs {n}/{total_n}={exp:.2f}%",
        )
        a, b = map(int, norm(s[(4, c)]).split(":"))
        rec.check(item, pmcid, "sex_ratio_sum", (a + b) == n, f"R4C{c}", "moderate", f"{a}+{b}!={n}")
    for (r, c), val in sorted(s.items()):
        raw = norm(val)
        fp = parse_frac_pct(raw)
        if fp:
            k, d, pct = fp
            exp = 100.0 * k / d
            rec.check(
                item, pmcid, "fraction_pct", abs(exp - pct) <= 0.06, f"R{r}C{c}", "moderate",
                f"printed {raw} vs {exp:.2f}%",
            )
            continue
        iqr = parse_iqr(raw)
        if iqr:
            med, q1, q3 = iqr
            rec.check(
                item, pmcid, "iqr_order", q1 <= med <= q3, f"R{r}C{c}", "moderate",
                f"IQR ordering violated: {raw}",
            )
    note_txt = norm(s[(30, 1)])
    rec.check(
        item, pmcid, "footnote_label", "IL-5, interleukin-8" not in note_txt, "R30C1", "note",
        "abbreviation footnote defines 'IL-5, interleukin-8' (mislabeled for interleukin-5)",
    )


def verify_item_72(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    # Group sizes from Item 71 (Total=244, Mild=Cluster 1=103, T3=Clusters 2+3+4=76, T2=Cluster 5=65)
    for col_p, col_r, label, n in ((2, 3, "Total", 244), (4, 5, "Mild", 103), (6, 7, "T3", 76), (8, 9, "T2", 65)):
        for r in range(4, 19):
            p_str = norm(s[(r, col_p)])
            r_val = float(norm(s[(r, col_r)]))
            p_calc = pearson_p(r_val, n)
            rec.check(
                item, pmcid, "corr_r_p_consistency", check_p_str(p_str, p_calc, tol=0.025), f"R{r}C{col_p}:C{col_r}", "minor",
                f"{label} (n={n}) r={r_val}: printed P={p_str} vs computed P={p_calc:.4f}",
            )


def verify_kcwc_simple(
    item: str, pmcid: str, s: dict, parent_r: int, sub_range: range, fn_r: int, rec: CheckRecorder
) -> None:
    n_tot = int(re.search(r"n\s*=\s*(\d+)", norm(s[(2, 3)]))[1])
    n_m = int(re.search(r"n\s*=\s*(\d+)", norm(s[(2, 5)]))[1])
    n_f = int(re.search(r"n\s*=\s*(\d+)", norm(s[(2, 7)]))[1])
    rec.check(item, pmcid, "col_sum_top_and_sub", (n_m + n_f) == n_tot, "R2C3:C7", "moderate", f"{n_m}+{n_f}!={n_tot}")

    top_rows = [r for r in range(4, parent_r + 1) if norm(s.get((r, 1)))]
    for lbl, cn, cp, denom in (("Total", 3, 4, n_tot), ("Male", 5, 6, n_m), ("Female", 7, 8, n_f)):
        col_sum = sum(int(float(norm(s[(r, cn)]))) for r in top_rows)
        rec.check(
            item, pmcid, "col_sum_top_and_sub", col_sum == denom, f"R4:R{parent_r}C{cn}", "high",
            f"{lbl} top-level sum={col_sum} vs header n={denom}",
        )
        p_sum = sum(int(float(norm(s[(r, cn)]))) for r in sub_range)
        p_val = int(float(norm(s[(parent_r, cn)])))
        rec.check(
            item, pmcid, "col_sum_top_and_sub", p_sum == p_val, f"R{sub_range.start}:R{sub_range.stop - 1}C{cn}", "high",
            f"{lbl} sub-row sum={p_sum} vs Others parent={p_val}",
        )

    for r in top_rows + list(sub_range):
        t = int(float(norm(s[(r, 3)])))
        m = int(float(norm(s[(r, 5)])))
        f = int(float(norm(s[(r, 7)])))
        rec.check(item, pmcid, "row_sum_mf", (m + f) == t, f"R{r}C3:C7", "high", f"{m}+{f}!={t}")
        is_top = r in top_rows
        for lbl, cn, cp in (("Total", 3, 4), ("Male", 5, 6), ("Female", 7, 8)):
            denom = {"Total": n_tot, "Male": n_m, "Female": n_f}[lbl] if is_top else int(float(norm(s[(parent_r, cn)])))
            nv = int(float(norm(s[(r, cn)])))
            pv = float(norm(s[(r, cp)]))
            exp = 100.0 * nv / denom if denom > 0 else 0.0
            rec.check(
                item, pmcid, "pct_check", abs(exp - pv) <= 0.06, f"R{r}C{cp}", "high",
                f"{lbl}: printed {pv}% vs {nv}/{denom}={exp:.2f}%",
            )

    fn_txt = norm(s[(fn_r, 1)])
    fn_n = int(re.search(r"n\s*=\s*(\d+)", fn_txt)[1])
    others_n = int(float(norm(s[(parent_r, 3)])))
    rec.check(
        item, pmcid, "footnote_n_match", fn_n == others_n, f"R{fn_r}C1", "minor",
        f"footnote reports n = {fn_n} vs Others total n = {others_n} (repeats table header total)",
    )


def verify_item_84(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    n_tot, n_m, n_f = 120, 118, 2
    rec.check(
        item, pmcid, "cohort_total_sum", (664 + 143 + 71 + 29 + 120) == 1027, "R2C4", "minor",
        "sum across s003-s007 != 1027",
    )
    groups = [
        ("Machine", 4, [5, 6, 7, 8, 9]),
        ("Electric", 11, [12, 13, 14, 15, 16]),
        ("Fire", 17, [18, 19, 20]),
        ("Telecom", 23, [24, 25]),
        ("Plan", 26, [27, 28]),
        ("CM", 31, [32, 33]),
        ("Other", 34, [35, 36, 37, 38, 39, 40]),
        ("Mach-Oth", 9, [10]),
        ("Fire-Oth", 20, [21, 22]),
        ("Plan-Oth", 28, [29, 30]),
        ("Other-Oth", 40, [41, 42, 43, 44, 45]),
    ]
    for name, pr, kids in groups:
        for lbl, cn in (("Total", 4), ("Male", 6), ("Female", 8)):
            pv = int(float(norm(s[(pr, cn)])))
            ks = sum(int(float(norm(s[(r, cn)]))) for r in kids)
            rec.check(item, pmcid, "hierarchy_sum", ks == pv, f"R{pr}C{cn}", "high", f"{name} {lbl}: kids={ks} vs parent={pv}")

    for lbl, cn, denom in (("Total", 4, n_tot), ("Male", 6, n_m), ("Female", 8, n_f)):
        top_sum = sum(int(float(norm(s[(r, cn)]))) for r in (4, 11, 17, 23, 26, 31, 34))
        rec.check(item, pmcid, "hierarchy_sum", top_sum == denom, f"R4..R34C{cn}", "high", f"{lbl} top_sum={top_sum} vs {denom}")

    for r in range(4, 46):
        t, m, f = int(float(norm(s[(r, 4)]))), int(float(norm(s[(r, 6)]))), int(float(norm(s[(r, 8)])))
        rec.check(item, pmcid, "row_sum_mf", (m + f) == t, f"R{r}C4:C8", "high", f"{m}+{f}!={t}")
        for lbl, cn, cp, denom in (("Total", 4, 5, n_tot), ("Male", 6, 7, n_m), ("Female", 8, 9, n_f)):
            nv = int(float(norm(s[(r, cn)])))
            pv = float(norm(s[(r, cp)]))
            exp = 100.0 * nv / denom
            rec.check(
                item, pmcid, "pct_check", abs(exp - pv) <= 0.06, f"R{r}C{cp}", "high",
                f"{lbl}: printed {pv}% vs {nv}/{denom}={exp:.2f}% (diff={pv - exp:+.2f} pp)",
            )


def verify_item_296(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    data: dict[str, dict[tuple[str, str], tuple[float, float, int]]] = {"SCCA1": {}, "SCCA2": {}}
    cur_bio = "SCCA1"
    for r in range(4, 24):
        b = norm(s.get((r, 1)))
        if b:
            cur_bio = b
        comp = norm(s[(r, 2)])
        a, grp_b = [x.strip() for x in comp.split(" vs. ")]
        diff = float(norm(s[(r, 3)]))
        lo, hi = map(float, re.findall(r"[+-]?[0-9.]+", norm(s[(r, 4)])))
        c6 = float(norm(s[(r, 6)]))
        data[cur_bio][(a, grp_b)] = (diff, c6, r)

        # Rounding-feasible linear symmetry check for Tukey log10 difference CI (±0.005 each)
        ok_sym = abs((lo + hi) - 2.0 * diff) <= 0.025
        rec.check(
            item, pmcid, "log10_ci_symmetry", ok_sym, f"R{r}C3:C4", "moderate",
            f"{cur_bio} {comp}: diff={diff:+.2f}, CI=[{lo:+.2f}, {hi:+.2f}]",
        )

        # Check C6 against 10^|diff| (geometric mean ratio implied by log10 difference)
        pred = 10.0 ** abs(diff)
        abs_err = abs(c6 - pred)
        ok_gm = abs_err <= 0.10
        sev = "high" if abs_err >= 1.0 else "moderate"
        rec.check(
            item, pmcid, "gm_ratio_consistency", ok_gm, f"R{r}C6", sev,
            f"{cur_bio} {comp}: printed {c6} vs 10^|{diff:.2f}|={pred:.2f} "
            f"(diff={c6 - pred:+.2f}, ratio={c6 / pred:.2f}x)",
        )

    nodes = ["Healthy", "BA", "AR", "AD 1", "AD 2"]
    for bio in ("SCCA1", "SCCA2"):
        d = data[bio]
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                for k in range(j + 1, len(nodes)):
                    a, b, c = nodes[i], nodes[j], nodes[k]
                    dab, rab, _ = d[(a, b)]
                    dbc, rbc, _ = d[(b, c)]
                    dac, rac, rc = d[(a, c)]
                    err_d = abs((dab + dbc) - dac)
                    rec.check(
                        item, pmcid, "log10_transitivity", err_d <= 0.02, f"R{rc}C3", "moderate",
                        f"{bio} {a}->{b}->{c}: {dab:+.2f}+{dbc:+.2f} vs {dac:+.2f}",
                    )
                    # Orient ratio as b/a based on sign of log10 difference (a - b)
                    gb_a = rab if dab < 0 else (1.0 / rab)
                    gc_b = rbc if dbc < 0 else (1.0 / rbc)
                    gc_a = rac if dac < 0 else (1.0 / rac)
                    ratio_err = (gb_a * gc_b) / gc_a
                    rec.check(
                        item, pmcid, "gm_ratio_transitivity", 0.85 <= ratio_err <= 1.18, f"R{rc}C6", "minor",
                        f"{bio} {a}->{b}->{c}: C6 implied product={gb_a * gc_b:.2f} vs direct={gc_a:.2f} (ratio={ratio_err:.2f}x)",
                    )


def verify_item_297(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for label, r_med, r_q1, r_q3, r_gm, r_hi, r_lo in (
        ("SCCA1", 4, 5, 6, 7, 8, 9),
        ("SCCA2", 10, 11, 12, 13, 14, 15),
    ):
        for c in range(3, 7):
            med, q1, q3 = float(norm(s[(r_med, c)])), float(norm(s[(r_q1, c)])), float(norm(s[(r_q3, c)]))
            rec.check(
                item, pmcid, "iqr_order", q1 <= med <= q3, f"R{r_med}:R{r_q3}C{c}", "moderate",
                f"{label} C{c}: {q1} <= {med} <= {q3} failed",
            )
            gm, hi, lo = float(norm(s[(r_gm, c)])), float(norm(s[(r_hi, c)])), float(norm(s[(r_lo, c)]))
            pred = math.sqrt(hi * lo)
            rec.check(
                item, pmcid, "gm_log_symmetry", abs(gm - pred) <= 0.02, f"R{r_gm}:R{r_lo}C{c}", "moderate",
                f"{label} C{c}: GM={gm} vs sqrt({hi}*{lo})={pred:.3f}",
            )


def verify_item_529(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    n = 241
    a, b = map(int, norm(s[(5, 3)]).split(":"))
    rec.check(item, pmcid, "sex_ratio_sum", (a + b) == n, "R5C3", "moderate", f"{a}+{b}!={n}")
    for r in (4, 7, 17, 18, 19, 26):
        med, q1, q3 = parse_iqr(s[(r, 3)])
        rec.check(item, pmcid, "iqr_order", q1 <= med <= q3, f"R{r}C3", "moderate", f"{norm(s[(r, 3)])}")
    for r in (8, 9, 10, 11, 12, 13, 14, 15, 25):
        pct = float(norm(s[(r, 3)]))
        best_k = min(range(n + 1), key=lambda k: abs(100.0 * k / n - pct))
        exp = 100.0 * best_k / n
        rec.check(
            item, pmcid, "pct_grid_n", abs(exp - pct) <= 0.06, f"R{r}C3", "minor",
            f"printed {pct}% nearest to {best_k}/{n}={exp:.2f}%",
        )


def verify_hr_sheet(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    pat = re.compile(r"([0-9.]+)\s*\(\s*([0-9.]+)\s*[–-]\s*([0-9.]+)\s*\)")
    eps = 0.005
    for (r, c), val in sorted(s.items()):
        m = pat.fullmatch(norm(val))
        if not m:
            continue
        est, lo, hi = map(float, m.groups())
        rec.check(
            item, pmcid, "hr_ci_containment", lo <= est <= hi, f"R{r}C{c}", "high",
            f"printed {norm(val)}: est outside [{lo}, {hi}]",
        )
        # Log-CI symmetry holds iff lo*hi == est^2; test overlap across ±0.005 2-decimal rounding boxes
        lo_prod = max(lo - eps, 1e-9) * max(hi - eps, 1e-9)
        hi_prod = (lo + eps) * (hi + eps)
        lo_e2 = max(est - eps, 1e-9) ** 2
        hi_e2 = (est + eps) ** 2
        ok_sym = not (hi_prod < lo_e2 or lo_prod > hi_e2)
        sym_hi = (est * est) / lo
        rec.check(
            item, pmcid, "hr_log_ci_symmetry", ok_sym, f"R{r}C{c}", "moderate",
            f"printed {norm(val)}: rounding box lo*hi max={hi_prod:.4f} vs est^2 min={lo_e2:.4f}; "
            f"symmetric upper bound={sym_hi:.3f} (check adjacent model columns)",
        )


def verify_item_587(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in range(4, 26):
        raw = norm(s.get((r, 4)))
        iqr = parse_iqr(raw)
        if iqr:
            med, q1, q3 = iqr
            rec.check(item, pmcid, "iqr_order", q1 <= med <= q3, f"R{r}C4", "moderate", f"{raw}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE)
    args = ap.parse_args()

    with (HERE / "digests.csv").open(encoding="utf-8", newline="") as f:
        digests = list(csv.DictReader(f))

    rec = CheckRecorder()
    for row in digests:
        it = str(row["item"])
        pmc = row["pmcid"]
        wb = load_workbook(row)
        s = wb[1]
        if it == "36":
            verify_item_36(it, pmc, s, rec)
        elif it == "37":
            verify_item_37(it, pmc, s, rec)
        elif it == "38":
            verify_item_38(it, pmc, s, rec)
        elif it in ("44", "45", "46"):
            verify_pmed_ci(it, pmc, s, rec)
        elif it == "69":
            verify_item_69(it, pmc, s, rec)
        elif it == "70":
            verify_famd(it, pmc, s, 19, 20, 7, rec)
        elif it == "71":
            verify_item_71(it, pmc, s, rec)
        elif it == "72":
            verify_item_72(it, pmc, s, rec)
        elif it == "80":
            verify_kcwc_simple(it, pmc, s, 23, range(24, 35), 35, rec)
        elif it == "81":
            verify_kcwc_simple(it, pmc, s, 16, range(17, 30), 30, rec)
        elif it == "82":
            verify_kcwc_simple(it, pmc, s, 13, range(14, 21), 21, rec)
        elif it == "83":
            verify_kcwc_simple(it, pmc, s, 5, range(6, 7), 7, rec)
        elif it == "84":
            verify_item_84(it, pmc, s, rec)
        elif it == "296":
            verify_item_296(it, pmc, s, rec)
        elif it == "297":
            verify_item_297(it, pmc, s, rec)
        elif it == "529":
            verify_item_529(it, pmc, s, rec)
        elif it == "530":
            verify_famd(it, pmc, s, 15, 16, 6, rec)
        elif it in ("585", "586"):
            verify_hr_sheet(it, pmc, s, rec)
        elif it == "587":
            verify_item_587(it, pmc, s, rec)
        else:
            raise ValueError(f"Unhandled item {it}")

    rec.write(args.out)
    total_cmp = sum(rec.counts.values())
    total_flg = len(rec.flags)
    print(f"CHECKS_ROWS: {len(rec.counts)}  COMPARISONS: {total_cmp}  FLAGS: {total_flg}")


if __name__ == "__main__":
    main()
