#!/usr/bin/env python3
"""Phase 1 reproducible audit calculations for pediatric asthma studies and reviews.

Python 3.9+ standard library only.
Covers:
  1. PMC10698450 (PMID:38078144, doi:10.12998/wjcc.v11.i31.7610) - Cao et al., 2023
  2. PMC12927119 (PMID:41737154, doi:10.12669/pjms.42.1.12488) - He et al., 2026
  3. PMC6122559  (PMID:30210590, doi:10.3892/etm.2018.6485) - Wu et al., 2018
  4. PMC8223044  (PMID:34221271, doi:10.22088/cjim.12.3.236) - Ghaffari et al., 2021
  5. PMC4556859  (PMID:26357518, doi:10.1155/2015/312052) - Muley et al., 2015
  6. Cochrane CD010391.pub2 (PMC6513466) & CD010749.pub2 (PMC6513032) benchmark check

Writes phase1_extraction_audit.csv and phase1_recalculated_effects.csv in the script directory.
"""
import csv
import math
import os
from decimal import Decimal as D, getcontext

getcontext().prec = 65
HERE = os.path.dirname(os.path.abspath(__file__))


def student_t_p_two_sided(t_abs: float, df: int) -> float:
    """Exact two-sided Student t p-value via finite trigonometric integral (even df)
    or regularized incomplete beta via numerical quadrature (general df)."""
    t_abs = abs(float(t_abs))
    if t_abs == 0.0:
        return 1.0
    if df % 2 == 0:
        t = D(str(t_abs))
        ddf = D(df)
        s = t / (ddf + t * t).sqrt()
        one_m_s2 = D(1) - s * s
        total = D(0)
        for j in reversed(range(0, df, 2)):
            total = D(1) + total * D(j + 1) / D(j + 2) * one_m_s2
        val = D(1) - s * total
        return max(0.0, float(val))
    # Odd df exact trigonometric form
    theta = math.atan(t_abs / math.sqrt(df))
    if df == 1:
        return max(0.0, 1.0 - 2.0 * theta / math.pi)
    s = math.sin(theta)
    c2 = math.cos(theta) ** 2
    total = 0.0
    for j in reversed(range(1, df, 2)):
        total = 1.0 + total * (j + 1) / (j + 2) * c2
    return max(0.0, 1.0 - 2.0 / math.pi * (theta + s * math.cos(theta) * total))


def z_p_two_sided(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def halfunit(x_str: str) -> float:
    if "." not in x_str:
        return 0.5
    return 0.5 * 10.0 ** (-len(x_str.split(".")[1]))


def pearson_chi2_2x2(a, b, c, d):
    n = a + b + c + d
    num = n * (a * d - b * c) ** 2
    den = (a + b) * (c + d) * (a + c) * (b + d)
    chi2 = num / den
    return chi2, math.erfc(math.sqrt(chi2 / 2.0))


def yates_chi2_2x2(a, b, c, d):
    n = a + b + c + d
    num = n * max(0.0, abs(a * d - b * c) - n / 2.0) ** 2
    den = (a + b) * (c + d) * (a + c) * (b + d)
    chi2 = num / den
    return chi2, math.erfc(math.sqrt(chi2 / 2.0))


def fisher_exact_2x2(a, b, c, d):
    n1 = a + b
    n2 = c + d
    k = a + c
    lo = max(0, k - n2)
    hi = min(n1, k)
    denom = math.comb(n1 + n2, k)
    weights = [math.comb(n1, x) * math.comb(n2, k - x) for x in range(lo, hi + 1)]
    p_obs = weights[a - lo]
    return sum(w for w in weights if w <= p_obs) / denom


def chi2_df2(g1, g2):
    chi = sum((x - y) ** 2 / (x + y) for x, y in zip(g1, g2) if (x + y) > 0)
    return chi, math.exp(-chi / 2.0)


def hedges_g(m1, s1, n1, m2, s2, n2):
    """Hedges' g (bias-corrected SMD) and Cohen's d with large-sample variances."""
    df = n1 + n2 - 2
    sp = math.sqrt(((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / df)
    d = (m1 - m2) / sp
    j = 1.0 - 3.0 / (4.0 * df - 1.0)
    g = j * d
    vd = (n1 + n2) / (n1 * n2) + d * d / (2.0 * (n1 + n2))
    vg = j * j * ((n1 + n2) / (n1 * n2) + d * d / (2.0 * df))
    # Stata metan cohen d SE uses (n1+n2)/(n1*n2) + d^2/(2*(n1+n2))
    return g, vg, d, vd


def meta_fe(yi, vi):
    w = [1.0 / v for v in vi]
    sw = sum(w)
    mu = sum(wi * y for wi, y in zip(w, yi)) / sw
    se = math.sqrt(1.0 / sw)
    q = sum(wi * (y - mu) ** 2 for wi, y in zip(w, yi))
    df = len(yi) - 1
    i2 = max(0.0, (q - df) / q * 100.0) if q > 0 and df > 0 else 0.0
    return {"est": mu, "se": se, "lo": mu - 1.95996398454 * se, "hi": mu + 1.95996398454 * se,
            "p": z_p_two_sided(mu / se), "Q": q, "df": df, "I2": i2, "tau2": 0.0}


def meta_dl(yi, vi):
    fe = meta_fe(yi, vi)
    w = [1.0 / v for v in vi]
    sw = sum(w)
    sw2 = sum(wi * wi for wi in w)
    c = sw - sw2 / sw
    tau2 = max(0.0, (fe["Q"] - fe["df"]) / c) if c > 0 else 0.0
    wr = [1.0 / (v + tau2) for v in vi]
    swr = sum(wr)
    mu = sum(wi * y for wi, y in zip(wr, yi)) / swr
    se = math.sqrt(1.0 / swr)
    return {"est": mu, "se": se, "lo": mu - 1.95996398454 * se, "hi": mu + 1.95996398454 * se,
            "p": z_p_two_sided(mu / se), "Q": fe["Q"], "df": fe["df"], "I2": fe["I2"], "tau2": tau2}


def meta_reml(yi, vi):
    """Profile REML via grid + golden-section search on tau^2 >= 0."""
    fe = meta_fe(yi, vi)
    def neg_reml(t2):
        if t2 < 0:
            return float("inf")
        w = [1.0 / (v + t2) for v in vi]
        sw = sum(w)
        mu = sum(wi * y for wi, y in zip(w, yi)) / sw
        return 0.5 * (sum(math.log(v + t2) for v in vi) + math.log(sw) + sum(wi * (y - mu) ** 2 for wi, y in zip(w, yi)))

    hi = max(1.0, fe["Q"] / max(1, fe["df"]) * max(vi) * 5.0, 20.0)
    grid = [hi * (i / 200.0) ** 2 for i in range(201)]
    best_idx = min(range(len(grid)), key=lambda i: neg_reml(grid[i]))
    a = grid[max(0, best_idx - 1)]
    b = grid[min(len(grid) - 1, best_idx + 1)]
    phi = (math.sqrt(5) - 1) / 2
    for _ in range(80):
        c = b - phi * (b - a)
        d = a + phi * (b - a)
        if neg_reml(c) < neg_reml(d):
            b = d
        else:
            a = c
    t2 = 0.0 if neg_reml(0.0) <= neg_reml((a + b) / 2) else (a + b) / 2
    wr = [1.0 / (v + t2) for v in vi]
    swr = sum(wr)
    mu = sum(wi * y for wi, y in zip(wr, yi)) / swr
    se = math.sqrt(1.0 / swr)
    return {"est": mu, "se": se, "lo": mu - 1.95996398454 * se, "hi": mu + 1.95996398454 * se,
            "p": z_p_two_sided(mu / se), "Q": fe["Q"], "df": fe["df"], "I2": fe["I2"], "tau2": t2}


def main():
    audit_rows = []
    recalc_rows = []

    # =========================================================================
    # 1. PMC10698450 (Cao et al., 2023, WJCC 11(31):7610-7618)
    # =========================================================================
    n = 65
    # Table 1 continuous rows (labeled chi-square in paper!)
    t1_cont = [
        ("Age (yr)", "7.86", "1.56", "8.36", "1.28", "1.893", "0.562"),
        ("Weight (kg)", "25.3", "3.18", "26.7", "3.89", "0.987", "0.332"),
        ("Course of disease (mo)", "7.6", "2.5", "6.9", "3.2", "0.798", "0.189"),
        ("Vitamin D (ng/mL)", "27.5", "5.87", "26.8", "6.21", "1.562", "0.636"),
    ]
    for meas, ms, ss, ks, zs, rep_s, rep_p in t1_cont:
        m, s, k, z, rstat = map(float, (ms, ss, ks, zs, rep_s))
        t = abs(m - k) / math.sqrt((s * s + z * z) / n)
        p = student_t_p_two_sided(t, 2 * n - 2)
        audit_rows.append(["PMC10698450", "38078144", "10.12998/wjcc.v11.i31.7610", "Table 1", meas,
                           f"Obs={ms}+/-{ss}; Ctrl={ks}+/-{zs}; printed chi2={rep_s} p={rep_p}",
                           f"t={t:.4f} p={p:.4f} (df=128)", "wrong_test_label_and_mismatch",
                           "Continuous baseline variable labeled chi-square instead of t-test; printed statistic and p do not match two-sample t-test."])
    # Table 1 Man/Woman complement mismatch
    c_man, p_man = pearson_chi2_2x2(35, 30, 36, 29)
    audit_rows.append(["PMC10698450", "38078144", "10.12998/wjcc.v11.i31.7610", "Table 1", "Sex (Man vs Woman)",
                       "Man 35/65 vs 36/65: printed chi2=0.895 p=0.256; Woman 30/65 vs 29/65: printed chi2=0.968 p=0.527",
                       f"Both MUST equal chi2={c_man:.4f} p={p_man:.4f}", "impossible_complement_mismatch",
                       "Man and Woman sum to 65 in both arms, so they must have identical chi2 and p-value."])

    # Table 2 efficacy
    c2, p_c2 = pearson_chi2_2x2(63, 2, 59, 6)
    y2, p_y2 = yates_chi2_2x2(63, 2, 59, 6)
    p_fi = fisher_exact_2x2(63, 2, 59, 6)
    c3, p_c3 = chi2_df2((38, 25, 2), (30, 29, 6))
    audit_rows.append(["PMC10698450", "38078144", "10.12998/wjcc.v11.i31.7610", "Table 2", "Total effective rate (n=65 vs 65)",
                       "63/65 (96.92%) vs 59/65 (90.77%); printed chi2=9.562 p=0.001; both rows labeled Control group",
                       f"Pearson chi2={c2:.4f} p={p_c2:.4f}; Yates={y2:.4f} p={p_y2:.4f}; Fisher p={p_fi:.4f}; 3-cat chi2={c3:.4f} p={p_c3:.4f}",
                       "confirmed_stat_reversal",
                       "Recomputes non-significant under all tests named in methods (and Fisher exact); flips conclusion from p=0.001 to p=0.144-0.274."])
    recalc_rows.append(["PMC10698450", "Table 2", "Response rate (binary)", "reported_table2", 2, 130, 0.9692, 0.9077, "", "", 0.001, "chi2=9.562 printed"])
    recalc_rows.append(["PMC10698450", "Table 2", "Response rate (binary)", "pearson_chi2_df1", 2, 130, 0.9692, 0.9077, "", "", p_c2, f"chi2={c2:.4f}"])
    recalc_rows.append(["PMC10698450", "Table 2", "Response rate (binary)", "yates_chi2_df1", 2, 130, 0.9692, 0.9077, "", "", p_y2, f"chi2={y2:.4f}"])
    recalc_rows.append(["PMC10698450", "Table 2", "Response rate (binary)", "fisher_exact_2sided", 2, 130, 0.9692, 0.9077, "", "", p_fi, "exact hypergeometric"])
    recalc_rows.append(["PMC10698450", "Table 2", "Response rate (3-cat)", "pearson_chi2_df2", 2, 130, 0.9692, 0.9077, "", "", p_c3, f"chi2={c3:.4f}"])

    # Tables 3-8 between-group t-tests (32 comparisons)
    t38 = """\
3|Cough score|Pre|2.06|1.22|2.26|1.63|1.067|0.287
3|Cough score|Post|0.56|0.54|0.97|0.47|3.785|0.001
3|Nighttime coughs|Pre|3.16|2.01|3.28|1.06|1.892|0.092
3|Nighttime coughs|Post|1.03|0.25|2.89|0.98|7.894|0.012
4|MVV (L/min)|Pre|4.26|0.22|4.32|0.63|1.956|0.643
4|MVV (L/min)|Post|7.36|1.54|5.97|1.47|4.278|0.003
4|FEV1 (L)|Pre|1.16|0.21|1.28|0.66|1.537|0.291
4|FEV1 (L)|Post|3.43|1.25|1.89|0.98|2.089|0.014
4|FEV1/FVC (%)|Pre|64.6|5.34|65.4|4.65|0.958|0.452
4|FEV1/FVC (%)|Post|79.8|5.56|73.8|5.06|2.563|0.013
4|PEF (L/s)|Pre|2.23|0.56|2.08|0.58|1.071|0.749
4|PEF (L/s)|Post|3.56|0.78|3.05|0.54|2.417|0.021
5|IL-6 (ng/L)|Pre|25.78|5.18|25.32|4.63|2.132|0.097
5|IL-6 (ng/L)|Post|20.36|4.54|21.9|5.47|1.891|0.012
5|IL-4 (ng/L)|Pre|24.6|4.34|23.4|3.65|1.267|0.258
5|IL-4 (ng/L)|Post|20.8|5.56|22.8|5.06|1.673|0.018
5|TNF-alpha (ug/L)|Pre|1.27|0.32|1.28|0.63|1.879|0.784
5|TNF-alpha (ug/L)|Post|0.43|0.25|0.89|0.48|2.693|0.014
6|CD3+ (%)|Pre|44.6|6.34|44.7|7.32|1.785|0.562
6|CD3+ (%)|Post|67.4|4.65|58.8|5.63|2.165|0.024
6|CD4+ (%)|Pre|29.8|5.56|28.3|5.25|0.895|0.732
6|CD4+ (%)|Post|42.8|5.06|38.9|7.48|2.418|0.002
6|CD8+ (%)|Pre|33.2|5.21|32.7|6.18|0.794|0.001
6|CD8+ (%)|Post|25.6|4.89|28.5|5.12|0.947|0.003
7|IgA (g/L)|Pre|1.26|0.34|1.27|0.32|0.765|0.724
7|IgA (g/L)|Post|1.84|0.65|1.48|0.63|6.165|0.014
7|IgM (g/L)|Pre|9.08|1.56|9.03|1.25|0.655|0.751
7|IgM (g/L)|Post|11.8|1.06|10.9|1.48|2.418|0.012
8|Airway wall thickness (mm2)|Pre|2.16|0.46|2.27|0.22|1.762|0.425
8|Airway wall thickness (mm2)|Post|0.84|0.65|1.98|0.43|8.135|0.016
8|Total airway wall area (mm2)|Pre|7.08|0.56|7.03|0.25|0.398|0.216
8|Total airway wall area (mm2)|Post|3.28|1.26|4.39|1.68|4.468|0.016"""
    out_t_count = 0
    post_out_count = 0
    post_sig_count = 0
    for line in t38.splitlines():
        tbl, meas, tm, ms, ss, ks, zs, ts, ps = line.split("|")
        m, s, k, z, r_t, r_p = map(float, (ms, ss, ks, zs, ts, ps))
        dm, ds, dk, dz, dr = map(halfunit, (ms, ss, ks, zs, ts))
        t_calc = abs(m - k) / math.sqrt((s * s + z * z) / n)
        p_calc = student_t_p_two_sided(t_calc, 2 * n - 2)
        p_from_rep_t = student_t_p_two_sided(r_t, 2 * n - 2)
        lo = max(0.0, abs(m - k) - dm - dk) / math.sqrt(((s + ds) ** 2 + (z + dz) ** 2) / n)
        hi = (abs(m - k) + dm + dk) / math.sqrt(((s - ds) ** 2 + (z - dz) ** 2) / n)
        outside = (r_t + dr < lo) or (r_t - dr > hi)
        if outside:
            out_t_count += 1
            if tm == "Post":
                post_out_count += 1
        if tm == "Post" and p_calc < 0.05:
            post_sig_count += 1
        if outside or meas == "IL-6 (ng/L)" or meas == "CD8+ (%)":
            status = "confirmed_t_p_mismatch" if outside else "within_rounding_bounds"
            audit_rows.append(["PMC10698450", "38078144", "10.12998/wjcc.v11.i31.7610", f"Table {tbl}", f"{meas} ({tm})",
                               f"Obs={ms}+/-{ss}; Ctrl={ks}+/-{zs}; printed t={ts} p={ps}",
                               f"t={t_calc:.4f} (bounds {lo:.4f}-{hi:.4f}) p={p_calc:.4g}; p(printed t)={p_from_rep_t:.4g}",
                               status, "Outside half-unit rounding bounds for independent two-sample t-test (df=128)." if outside else "Within rounding bounds."])

    # Table 3 Cough score 0-3 max SD bound (x^2 <= 3x => E[x^2] <= 3*mu => Var <= mu*(3-mu))
    # Allowing half-unit rounding: mu in [2.255, 2.265], sample SD = sqrt(n/(n-1)*Var)
    max_sd_pop = math.sqrt((n / (n - 1)) * 2.255 * (3.0 - 2.255))
    max_sd_nom = math.sqrt((n / (n - 1)) * 2.26 * (3.0 - 2.26))
    audit_rows.append(["PMC10698450", "38078144", "10.12998/wjcc.v11.i31.7610", "Table 3", "Cough score (Pre, Ctrl, 0-3 scale)",
                       "2.26 +/- 1.63 (methods describe 0-3 cough score)",
                       f"max possible sample SD={max_sd_nom:.4f} (with rounding bound: {max_sd_pop:.4f})",
                       "exceeds_scale_sd_bound",
                       "Exceeds Bhatia-Davis/x^2<=3x maximum SD for a 0-3 scale unless an unreported wider composite scale was used."])

    # Tables 6-8 within-group paired t implied correlation r (|r| <= 1 necessary)
    paired_t68 = [
        ("Table 6", "CD3+ Obs", 44.6, 6.34, 67.4, 4.65, -8.25, 0.008),
        ("Table 6", "CD3+ Ctrl", 44.7, 7.32, 58.8, 5.63, -2.67, 0.004),
        ("Table 6", "CD4+ Obs", 29.8, 5.56, 42.8, 5.06, -9.78, 0.011),
        ("Table 6", "CD4+ Ctrl", 28.3, 5.25, 38.9, 7.48, -8.96, 0.012),
        ("Table 6", "CD8+ Obs", 33.2, 5.21, 25.6, 4.89, 10.60, 0.012),
        ("Table 6", "CD8+ Ctrl", 32.7, 6.18, 28.5, 5.12, 9.78, 0.023),
        ("Table 7", "IgA Obs", 1.26, 0.34, 1.84, 0.65, -7.23, 0.012),
        ("Table 7", "IgA Ctrl", 1.27, 0.32, 1.48, 0.63, -9.67, 0.007),
        ("Table 7", "IgM Obs", 9.08, 1.56, 11.8, 1.06, -6.98, 0.021),
        ("Table 7", "IgM Ctrl", 9.03, 1.25, 10.9, 1.48, -9.56, 0.032),
        ("Table 8", "AWT Obs", 2.16, 0.46, 0.84, 0.65, 8.26, 0.014),
        ("Table 8", "AWT Ctrl", 2.27, 0.22, 1.98, 0.43, 7.64, 0.005),
        ("Table 8", "TAWA Obs", 7.08, 0.56, 3.28, 1.26, 10.98, 0.011),
        ("Table 8", "TAWA Ctrl", 7.03, 0.25, 4.39, 1.68, 11.56, 0.006),
    ]
    paired_imp = 0
    for tbl, lbl, m1, s1, m2, s2, t_rep, p_rep in paired_t68:
        se_req = abs(m1 - m2) / abs(t_rep)
        var_diff = n * se_req * se_req
        r_imp = (s1 * s1 + s2 * s2 - var_diff) / (2.0 * s1 * s2)
        p_t = student_t_p_two_sided(abs(t_rep), n - 1)
        if abs(r_imp) > 1.0:
            paired_imp += 1
        audit_rows.append(["PMC10698450", "38078144", "10.12998/wjcc.v11.i31.7610", tbl, f"Paired within-group: {lbl}",
                           f"Pre={m1}+/-{s1}; Post={m2}+/-{s2}; printed t={t_rep} p={p_rep}",
                           f"implied r={r_imp:.3f}; exact p(printed t, df=64)={p_t:.4g}",
                           "impossible_paired_correlation" if abs(r_imp) > 1.0 else "paired_p_mismatch",
                           "Implied pre-post correlation |r|>1 is mathematically impossible for any valid pairing." if abs(r_imp) > 1.0 else "Printed p disagrees sharply with printed t at df=64."])

    # Table 4 physiological plausibility flags
    audit_rows.append(["PMC10698450", "38078144", "10.12998/wjcc.v11.i31.7610", "Table 4", "MVV (L/min) & Post FEV1 (L)",
                       "MVV Pre 4.26/4.32 L/min, Post 7.36/5.97 L/min; Post FEV1 3.43 L (mean age 7.86 yr)",
                       "Reference pediatric ~8 yr: MVV ~40-80 L/min, FEV1 ~1.3-1.8 L",
                       "physiological_unit_anomaly",
                       "Possible unit/label error (e.g., MVV vs resting VE, or FEV1 mislabeled); cannot verify without raw spirometry."])

    # =========================================================================
    # 2. PMC12927119 (He et al., 2026, Pak J Med Sci 42(1):46-51)
    # =========================================================================
    n2 = 60
    he_cont = [
        ("Table-I", "Age (yr)", "6.43", "3.78", "6.39", "3.82", "0.06", "0.94"),
        ("Table-I", "Disease duration (d)", "3.94", "1.06", "3.87", "1.12", "0.35", "0.73"),
        ("Table-III", "TNF-alpha Pre", "27.32", "10.46", "27.90", "11.02", "0.30", "0.77"),
        ("Table-III", "TNF-alpha Post", "12.18", "3.25", "17.40", "4.55", "7.23", "0.00"),
        ("Table-III", "CRP Pre", "41.35", "10.62", "40.92", "11.03", "0.22", "0.83"),
        ("Table-III", "CRP Post", "20.81", "9.48", "25.26", "9.13", "2.81", "0.00"),
        ("Table-III", "IL-6 Pre", "12.74", "4.51", "12.25", "3.86", "0.64", "0.52"),
        ("Table-III", "IL-6 Post", "5.78", "1.40", "7.95", "2.12", "6.62", "0.00"),
        ("Table-IV", "CD3+ Pre", "42.72", "8.84", "42.59", "8.46", "0.08", "0.93"),
        ("Table-IV", "CD3+ Post", "48.60", "7.79", "44.27", "8.03", "3.02", "0.00"),
        ("Table-IV", "CD4+ Pre", "22.63", "6.72", "22.48", "6.50", "0.12", "0.93"),
        ("Table-IV", "CD4+ Post", "27.47", "7.16", "24.08", "6.23", "2.77", "0.00"),
        ("Table-IV", "CD8+ Pre", "21.54", "5.18", "22.13", "5.36", "0.61", "0.54"),
        ("Table-IV", "CD8+ Post", "22.27", "5.84", "23.78", "5.52", "1.46", "0.15"),
        ("Table-IV", "CD4+/CD8+ Pre", "1.30", "0.18", "1.31", "0.24", "0.26", "0.80"),
        ("Table-IV", "CD4+/CD8+ Post", "1.74", "0.23", "1.43", "0.32", "6.10", "0.00"),
    ]
    he_mismatch = 0
    for tbl, meas, ms, ss, ks, zs, ts, ps in he_cont:
        m, s, k, z, rt, rp = map(float, (ms, ss, ks, zs, ts, ps))
        dm, ds, dk, dz, dr = map(halfunit, (ms, ss, ks, zs, ts))
        tc = abs(m - k) / math.sqrt((s * s + z * z) / n2)
        pc = student_t_p_two_sided(tc, 2 * n2 - 2)
        lo = max(0.0, abs(m - k) - dm - dk) / math.sqrt(((s + ds) ** 2 + (z + dz) ** 2) / n2)
        hi = (abs(m - k) + dm + dk) / math.sqrt(((s - ds) ** 2 + (z - dz) ** 2) / n2)
        out_t = (rt + dr < lo) or (rt - dr > hi)
        if out_t:
            he_mismatch += 1
        audit_rows.append(["PMC12927119", "41737154", "10.12669/pjms.42.1.12488", tbl, meas,
                           f"Study={ms}+/-{ss}; Ctrl={ks}+/-{zs}; printed t={ts} p={ps}",
                           f"t={tc:.4f} (bounds {lo:.4f}-{hi:.4f}) p={pc:.4g}",
                           "confirmed_t_p_mismatch" if out_t else "consistent_within_rounding",
                           "Printed t=2.81 p=0.00 outside rounding bounds (actual t=2.619, p=0.010)." if meas == "CRP Post" else
                           ("Printed p=0.00 differs slightly from actual p=0.0065 (rounded down or typo)." if meas == "CD4+ Post" and not out_t else
                            ("Outside rounding bounds." if out_t else "Matches two-sample pooled t-test."))])

    # Table-II ORR and Table-V ADR
    c_orr, p_orr = pearson_chi2_2x2(56, 4, 47, 13)
    f_orr = fisher_exact_2x2(56, 4, 47, 13)
    c_adr, p_adr = pearson_chi2_2x2(9, 51, 7, 53)
    audit_rows.append(["PMC12927119", "41737154", "10.12669/pjms.42.1.12488", "Table-II", "ORR (n=60 vs 60)",
                       "56/60 (93%) vs 47/60 (78%); printed chi2=5.56 p=0.02",
                       f"Pearson chi2={c_orr:.4f} p={p_orr:.4f}; Fisher p={f_orr:.4f}", "consistent_within_rounding",
                       "Matches Pearson chi-square (df=1)."])
    audit_rows.append(["PMC12927119", "41737154", "10.12669/pjms.42.1.12488", "Table-V", "ADR (n=60 vs 60)",
                       "9/60 (15%) vs 7/60 (12%); printed chi2=0.29 p=0.60",
                       f"Pearson chi2={c_adr:.4f} p={p_adr:.4f}", "consistent_within_rounding",
                       "Matches Pearson chi-square (df=1)."])

    # Table-IV exact Decimal Cauchy-Schwarz covariance bound on CD4+/CD8+/ratio
    for line in [
        "Study Before 22.63 21.54 5.18 1.30 0.18",
        "Study After 27.47 22.27 5.84 1.74 0.23",
        "Control Before 22.48 22.13 5.36 1.31 0.24",
        "Control After 24.08 23.78 5.52 1.43 0.32",
    ]:
        grp, tm, *vals = line.split()
        x, y, sy, r, sr = map(D, vals)
        h = D("0.005")
        req_abs = y * r - x
        bound = D(59) / D(60) * sr * sy
        min_req = (y - h) * (r - h) - (x + h)
        max_allow = (sr + h) * (sy + h)
        factor = min_req / max_allow
        assert min_req > max_allow
        audit_rows.append(["PMC12927119", "41737154", "10.12669/pjms.42.1.12488", "Table-IV", f"CD4/CD8 ratio bound ({grp} {tm})",
                           f"CD4={x}, CD8={y}+/-{sy}, Ratio={r}+/-{sr} (n=60)",
                           f"|Cov_req|={req_abs:.4f} vs max={bound:.4f}; rounding min_req={min_req:.4f} vs max_allow={max_allow:.4f} ({factor:.3f}x)",
                           "exceeds_covariance_bound",
                           "Impossible if CD4, CD8, and CD4/CD8 share the same 60 observations and definitions (factor 4.86x-8.12x over bound)."])

    # Methods text anomalies in PMC12927119
    audit_rows.append(["PMC12927119", "41737154", "10.12669/pjms.42.1.12488", "Abstract vs Methods p.47-48", "Design & template text",
                       "Abstract: 'randomly divided'; Methods: retrospective 'assigned... according to the treatment method'; p.48: 'assessed the risk of bias in the included studies'",
                       "Internal text contradiction + stray systematic-review sentence",
                       "reporting_integrity_flag",
                       "Copy-paste/template artifact and design mismatch in single-center retrospective study."])

    # =========================================================================
    # 3. PMC6122559 (Wu et al., 2018, Exp Ther Med, PMID:30210590)
    # =========================================================================
    cw, pw = pearson_chi2_2x2(26, 2, 19, 9)
    fw = fisher_exact_2x2(26, 2, 19, 9)
    p_rep_tw = student_t_p_two_sided(0.693, 54)
    audit_rows.append(["PMC6122559", "30210590", "10.3892/etm.2018.6485", "Table I", "Effective treatment rate (n=28 vs 28)",
                       "Control 26/28 (92.85%) vs Treatment 19/28 (67.85%); printed t-test=0.693, P<0.05",
                       f"Pearson chi2={cw:.4f} p={pw:.4f}; Fisher p={fw:.4f}; p(t=0.693, df=54)={p_rep_tw:.4f}",
                       "confirmed_label_flip_and_wrong_test",
                       "Row counts invert text claim (treatment higher than control); categorical counts labeled with t-test=0.693 whose p=0.491, not <0.05."])
    recalc_rows.append(["PMC6122559", "Table I", "Total effective rate", "printed_t_test", 2, 56, 0.9285, 0.6785, "", "", p_rep_tw, "printed P<0.05, t=0.693"])
    recalc_rows.append(["PMC6122559", "Table I", "Total effective rate", "pearson_chi2_df1", 2, 56, 0.9285, 0.6785, "", "", pw, f"chi2={cw:.4f} (label likely swapped)"])
    recalc_rows.append(["PMC6122559", "Table I", "Total effective rate", "fisher_exact_2sided", 2, 56, 0.9285, 0.6785, "", "", fw, "exact hypergeometric"])

    # =========================================================================
    # 4. PMC8223044 (Ghaffari et al., 2021, Caspian J Intern Med 12(3):236-247)
    # =========================================================================
    # Figure 1 printed values (transcribed directly from cjim-12-236-g001.jpg):
    fig1_printed = [
        ("Di Toro (1987)", 0.00, -0.61, 0.61),
        ("el-Kholy (1990)", -1.45, -2.04, -0.85),
        ("Kocyigit (2004)", -0.07, -0.54, 0.40),
        ("Ermis (2004)", -0.89, -1.38, -0.39),
        ("Behmanesh (2011)", 0.16, -0.15, 0.47),
        ("Kakarash (2012)", -1.49, -1.93, -1.05),
        ("Ghaffari (2013)", -0.06, -0.27, 0.16),
        ("Bilan (2014)", 1.87, 1.40, 2.35),
        ("Khanbabaee (2014)", -0.51, -0.76, -0.25),
        ("Uysalol (2014)", -0.21, -0.63, 0.20),
        ("Soliman (2015)", -4.87, -5.76, -3.98),
        ("Ariaee (2016)", -0.67, -1.17, -0.17),
        ("Wagdy (2017)", 1.19, 0.57, 1.80),
        ("Abdulwahab (2018)", -0.02, -0.46, 0.41),
        ("Andino (2018)", 11.48, 9.07, 13.89),
    ]
    # Table 1 data for studies with mean & SD (13 studies; Kakarash & Andino omit SD in Table 1)
    # (label, n1, m1, s1, n2, m2, s2, fig1_smd)
    t1_studies = [
        ("Di Toro (1987)", 22, 16.2, 0.5, 19, 16.2, 0.8, 0.00),
        ("el-Kholy (1990)", 40, 70.3, 13.2, 20, 88.4, 11.0, -1.45),
        ("Kocyigit (2004)", 42, 765.72, 167.16, 30, 775.74, 106.38, -0.07),
        ("Ermis (2004)", 41, 70.6, 8.3, 30, 78.3, 9.2, -0.89),
        ("Behmanesh (2011)", 80, 97.18, 23.59, 80, 93.3, 25.58, 0.16),
        ("Ghaffari (2013)", 175, 83.08, 44.96, 165, 85.06, 20.35, -0.06),
        ("Bilan (2014)", 50, 20.12, 10.14, 50, 25.20, 8.95, 1.87),
        ("Khanbabaee (2014)", 150, 70.5, 22.6, 100, 80.9, 16.9, -0.51),
        ("Uysalol (2014)", 46, 0.70, 0.13, 43, 0.73, 0.15, -0.21),
        ("Soliman (2015)", 50, 49.1, 8.5, 30, 95.0, 10.8, -4.87),
        ("Ariaee (2016)", 49, 831.0, 120.0, 24, 910.0, 116.0, -0.67),
        ("Wagdy (2017)", 38, 249.63, 93.97, 17, 148.47, 60.924, 1.19),
        ("Abdulwahab (2018)", 40, 12.69, 1.80, 40, 13.0, 1.52, -0.02),
    ]
    print("=== PMC8223044 Table 1 vs Figure 1 SMD Check ===")
    for lbl, n1, m1, s1, n2, m2, s2, f_smd in t1_studies:
        g, vg, d, vd = hedges_g(m1, s1, n1, m2, s2, n2)
        diff = abs(d - f_smd)
        flag = "  <-- MISMATCH!" if diff > 0.05 else ""
        print(f"  {lbl:20s}: Table1 Cohen d={d:7.3f} (Hedges g={g:7.3f}) vs Fig1={f_smd:6.2f}{flag}")
        if diff > 0.05:
            audit_rows.append(["PMC8223044", "34221271", "10.22088/cjim.12.3.236", "Table 1 vs Figure 1", f"{lbl} serum Zn SMD",
                               f"Table 1: {m1}+/-{s1} (n={n1}) vs {m2}+/-{s2} (n={n2}); Fig 1 plots SMD={f_smd:+.2f}",
                               f"Recomputed Cohen d={d:.3f} (Hedges g={g:.3f}, 95% CI {d-1.96*math.sqrt(vd):.3f} to {d+1.96*math.sqrt(vd):.3f})",
                               "confirmed_sign_flip_and_magnitude_error",
                               "Opposite sign and 3.5x larger magnitude in forest plot than Table 1 inputs."])

    audit_rows.append(["PMC8223044", "34221271", "10.22088/cjim.12.3.236", "Table 1 vs Figure 1", "Andino (2018/2019) serum Zn SMD",
                       "Table 1: Asthma 759 (n=24) vs Healthy 910 (n=2), no SD; Fig 1 plots SMD=+11.48 (9.07, 13.89)",
                       "Primary abstract (PMID:30380955): n=24 total enrolled; control median zinc higher (p=0.0111)",
                       "confirmed_sign_flip_and_extreme_smd",
                       "Opposite sign (759<910) and implausible +11.48 SD; total N mismatch."])
    audit_rows.append(["PMC8223044", "34221271", "10.22088/cjim.12.3.236", "Table 1 & 2 vs primary", "el-Kholy (1990) denominator",
                       "Table 1/2 use Asthma n=40 with asthma-only mean 70.3+/-13.2 (serum) & 167.5+/-23.0 (hair)",
                       "Primary abstract (PMID:2134100): 40 allergic total = 22 bronchial asthma + 18 atopic dermatitis",
                       "wrong_denominator",
                       "Inflated asthma arm denominator from 22 to 40 by including 18 atopic dermatitis children."])
    audit_rows.append(["PMC8223044", "34221271", "10.22088/cjim.12.3.236", "Table 1 vs primary", "Uysalol (2014) denominator",
                       "Table 1 uses n=46 vs n=43 (0.70+/-0.13 vs 0.73+/-0.15)",
                       "Primary PMC4286924 (PMID:25318349): 73 wheezy vs 75 controls, no units shown in Table 1",
                       "wrong_denominator_and_missing_unit",
                       "Different denominators from primary report; Discussion also calls P=0.07 'significantly lower'."])
    audit_rows.append(["PMC8223044", "34221271", "10.22088/cjim.12.3.236", "Table 1 vs primary", "Khanbabaee (2014) denominator",
                       "Table 1 uses Asthma n=150, Healthy n=100",
                       "Primary abstract (PMID:23312452): 'assess the serum zinc level in 100 paediatric asthmatic patients'",
                       "denominator_mismatch_unverified_control",
                       "Asthma n=150 in Table 1/Fig 1 differs from n=100 in primary abstract; full text needed to check control arm."])
    audit_rows.append(["PMC8223044", "34221271", "10.22088/cjim.12.3.236", "Table 1", "Ariaee (2016) age eligibility",
                       "Table 1 lists '10-50 years old', pooled in children's asthma meta-analysis",
                       "Primary PMID:28070530 confirms 49 patients aged 10-50 yr",
                       "eligibility_violation_mixed_adults",
                       "Adult/mixed-age cohort pooled inside a pediatric-titled systematic review."])
    audit_rows.append(["PMC8223044", "34221271", "10.22088/cjim.12.3.236", "Table 3 & Discussion", "Biltagi (2009) retracted RCT included",
                       "Biltagi 2009 (PMID:19154523) listed as 1 of 3 intervention trials (P=0.001 improved PFT/C-ACT)",
                       "Retracted in 2012 (Acta Paediatr 101(8):891, PMID:22970440); 9 years before review",
                       "retracted_trial_included_unflagged",
                       "33% (1/3) of Table 3 therapeutic evidence table is a retracted trial with zero retraction notice."])
    audit_rows.append(["PMC8223044", "34221271", "10.22088/cjim.12.3.236", "Table 2 vs Figure 2", "Di Toro (1987) hair zinc",
                       "Table 2: n=22, 100+/-8 vs n=19, 147+/-9; Fig 2 SMD=-5.54 (-6.92, -4.17)",
                       "Primary abstract (PMID:3630679): allergic 99+/-6 vs 147+/-9 (p<0.05); implied t~18 suggests SEM vs SD",
                       "suspected_sem_vs_sd",
                       "Reported p<0.05 with huge SMD=-5.54 strongly suggests SEM confused with SD; full text of 1987 paper needed."])

    # Recompute PMC8223044 Figure 1 pooled estimates (DL, REML, FE) across scenarios
    yi_print = [x[1] for x in fig1_printed]
    vi_print = [((x[3] - x[2]) / (2.0 * 1.95996398454)) ** 2 for x in fig1_printed]

    def build_set(overrides=None, exclude=()):
        overrides = overrides or {}
        ys, vs = [], []
        for lbl, n1, m1, s1, n2, m2, s2, _ in t1_studies:
            if lbl in exclude:
                continue
            if lbl in overrides:
                n1, m1, s1, n2, m2, s2 = overrides[lbl]
            g, vg, d, vd = hedges_g(m1, s1, n1, m2, s2, n2)
            ys.append(d)
            vs.append(vd)
        # Keep Kakarash (-1.49, -1.93 to -1.05) unless excluded
        if "Kakarash (2012)" not in exclude:
            ys.append(-1.49)
            vs.append(((-1.05 - (-1.93)) / (2.0 * 1.95996398454)) ** 2)
        return ys, vs

    scenarios = [
        ("As-printed Fig 1 (15 studies, digitized CIs)", yi_print, vi_print, "matches printed Overall SMD=-0.09 (-0.66, 0.48), I2=96.1%"),
        ("Fix Bilan sign/mag + drop Andino (14 studies, Kakarash kept)", *build_set(), "fixes Table 1 vs Fig 1 Bilan (+1.87 -> -0.531) and drops Andino (+11.48)"),
        ("Fix Bilan + drop Andino + fix el-Kholy n=22 & Uysalol n=73/75 (14 studies)",
         *build_set(overrides={"el-Kholy (1990)": (22, 70.3, 13.2, 20, 88.4, 11.0),
                               "Uysalol (2014)": (73, 0.70, 0.13, 75, 0.73, 0.15)}),
         "corrects primary-abstract denominators for el-Kholy and Uysalol"),
        ("Corrected 14 minus Ariaee (adults 10-50 yr) (13 studies)",
         *build_set(overrides={"el-Kholy (1990)": (22, 70.3, 13.2, 20, 88.4, 11.0),
                               "Uysalol (2014)": (73, 0.70, 0.13, 75, 0.73, 0.15)},
                    exclude=("Ariaee (2016)",)),
         "strictly pediatric sample after removing mixed-age Ariaee"),
        ("Corrected 13 minus outliers Soliman (-4.87) & Wagdy (+1.19) & unverified Kakarash (10 studies)",
         *build_set(overrides={"el-Kholy (1990)": (22, 70.3, 13.2, 20, 88.4, 11.0),
                               "Uysalol (2014)": (73, 0.70, 0.13, 75, 0.73, 0.15)},
                    exclude=("Ariaee (2016)", "Soliman (2015)", "Wagdy (2017)", "Kakarash (2012)")),
         "sensitivity excluding extreme outliers and missing-SD Kakarash"),
        ("Leave-out Soliman only from Corrected 13 (12 studies)",
         *build_set(overrides={"el-Kholy (1990)": (22, 70.3, 13.2, 20, 88.4, 11.0),
                               "Uysalol (2014)": (73, 0.70, 0.13, 75, 0.73, 0.15)},
                    exclude=("Ariaee (2016)", "Soliman (2015)")),
         "sensitivity checking influence of Soliman (-4.87)"),
    ]
    print("\n=== PMC8223044 Serum Zinc Recalculated Pooled SMDs (Cohen d) ===")
    for name, ys, vs, note in scenarios:
        for est_name, fn in [("DL", meta_dl), ("REML", meta_reml), ("FE", meta_fe)]:
            r = fn(ys, vs)
            if est_name == "DL":
                print(f"  [{est_name}] {name}: SMD={r['est']:.3f} ({r['lo']:.3f}, {r['hi']:.3f}), p={r['p']:.4g}, I2={r['I2']:.1f}%, tau2={r['tau2']:.3f}")
            recalc_rows.append(["PMC8223044", "Figure 1", name, est_name, len(ys), "",
                                f"{r['est']:.4f}", f"{r['lo']:.4f}", f"{r['hi']:.4f}", f"{r['I2']:.1f}%", f"{r['p']:.4g}",
                                f"tau2={r['tau2']:.4f}; {note}"])
            if est_name == "REML":
                # REML-HKSJ truncated CI using exact Student t critical value
                k_st = len(ys)
                df_st = k_st - 1
                wr_hk = [1.0 / (v + r["tau2"]) for v in vs]
                swr_hk = sum(wr_hk)
                mu_hk = sum(wi * y for wi, y in zip(wr_hk, ys)) / swr_hk
                q_hk = sum(wi * (y - mu_hk) ** 2 for wi, y in zip(wr_hk, ys)) / df_st
                se_hk = math.sqrt(max(1.0, q_hk) / swr_hk)
                lo_t, hi_t = 1.0, 20.0
                for _ in range(80):
                    mid_t = 0.5 * (lo_t + hi_t)
                    if student_t_p_two_sided(mid_t, df_st) > 0.05:
                        lo_t = mid_t
                    else:
                        hi_t = mid_t
                t_cr = 0.5 * (lo_t + hi_t)
                p_hk = student_t_p_two_sided(abs(mu_hk / se_hk), df_st)
                recalc_rows.append(["PMC8223044", "Figure 1", name, "REML-HKSJ", k_st, "",
                                    f"{mu_hk:.4f}", f"{mu_hk - t_cr * se_hk:.4f}", f"{mu_hk + t_cr * se_hk:.4f}",
                                    f"{r['I2']:.1f}%", f"{p_hk:.4g}",
                                    f"tau2={r['tau2']:.4f}; truncated HKSJ df={df_st}; {note}"])

    # Figure 2 hair zinc check (3 studies)
    hair_print = [
        ("Di Toro (1987)", -5.54, -6.92, -4.17),
        ("el-Kholy (1990)", -1.25, -1.83, -0.66),
        ("Razi (2012)", -0.65, -1.05, -0.25),
    ]
    yh = [x[1] for x in hair_print]
    vh = [((x[3] - x[2]) / (2.0 * 1.95996398454)) ** 2 for x in hair_print]
    rh = meta_dl(yh, vh)
    print(f"\n=== PMC8223044 Hair Zinc Fig 2 ===\n  As-printed DL: SMD={rh['est']:.3f} ({rh['lo']:.3f}, {rh['hi']:.3f}), p={rh['p']:.4g}, I2={rh['I2']:.1f}%")
    recalc_rows.append(["PMC8223044", "Figure 2", "Hair Zn as-printed (3 studies)", "DL", 3, "", f"{rh['est']:.4f}", f"{rh['lo']:.4f}", f"{rh['hi']:.4f}", f"{rh['I2']:.1f}%", f"{rh['p']:.4g}", "printed -2.32 (-4.12, -0.51), I2=95.6%"])
    # Sensitivity excluding Di Toro (suspected SEM) and fixing el-Kholy n=22
    ge, _, de, vde = hedges_g(167.5, 23.0, 22, 194.5, 18.6, 20)
    gr, _, dr, vdr = hedges_g(162.43, 91.52, 65, 236.38, 126.44, 65)
    for est_name, fn in [("DL", meta_dl), ("REML", meta_reml), ("FE", meta_fe)]:
        rs = fn([de, dr], [vde, vdr])
        if est_name == "DL":
            print(f"  Drop Di Toro + el-Kholy n=22 DL: SMD={rs['est']:.3f} ({rs['lo']:.3f}, {rs['hi']:.3f}), p={rs['p']:.4g}, I2={rs['I2']:.1f}%")
        recalc_rows.append(["PMC8223044", "Figure 2", "Hair Zn drop Di Toro + fix el-Kholy n=22 (2 studies)", est_name, 2, 172,
                            f"{rs['est']:.4f}", f"{rs['lo']:.4f}", f"{rs['hi']:.4f}", f"{rs['I2']:.1f}%", f"{rs['p']:.4g}", f"tau2={rs['tau2']:.4f}"])

    # =========================================================================
    # 5. PMC4556859 (Muley 2015) & Cochrane benchmarks
    # =========================================================================
    audit_rows.append(["PMC4556859", "26357518", "10.1155/2015/312052", "Table 1 (Excluded)", "Biltagi (2009) exclusion reason",
                       "Excluded for 'Simultaneously used omega-3 FA, vit. C, and Zn supplementation' (not pooled)",
                       "Retracted in 2012 (PMID:22970440); 3 years prior to review",
                       "retraction_unacknowledged_not_pooled",
                       "Did NOT contaminate pooled OR 0.974 (0.646, 1.469), but missed citing the 2012 retraction."])
    audit_rows.append(["PMC6513466", "24154977", "10.1002/14651858.cd010391.pub2", "Excluded / Awaiting", "Al-Biltagi 2009 & Hemila 2011",
                       "Excluded Al-Biltagi 2009 citing 2012 retraction; flagged Hemila 2011 as subsequently retracted",
                       "Verified against PMC6513466 HTML",
                       "verified_consistent_best_practice",
                       "Cochrane CD010391.pub2 properly detected and documented both retractions."])
    audit_rows.append(["PMC6513032", "24936673", "10.1002/14651858.cd010749.pub2", "Excluded studies", "Al-Biltagi 2009",
                       "Excluded Al-Biltagi 2009, explicitly stating 'The trial was later retracted' (PMID:22970440)",
                       "Verified against PMC6513032 HTML",
                       "verified_consistent_best_practice",
                       "Cochrane CD010749.pub2 properly documented the 2012 retraction."])

    # Write CSVs
    with open(os.path.join(HERE, "phase1_extraction_audit.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pmcid", "pmid", "doi", "locator", "item", "reported", "recomputed_or_primary", "status", "notes"])
        w.writerows(audit_rows)

    with open(os.path.join(HERE, "phase1_recalculated_effects.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pmcid", "locator", "scenario", "estimator", "k_studies", "total_n", "estimate", "ci_low", "ci_high", "I2", "p_value", "notes"])
        w.writerows(recalc_rows)

    print(f"\nSummary PMC10698450: {out_t_count}/32 between-group t outside rounding bounds ({post_out_count}/16 post-tx); {post_sig_count}/16 post-tx p<0.05; {paired_imp}/14 paired t impossible (|r|>1).")
    print(f"Summary PMC12927119: {he_mismatch}/16 continuous t outside rounding bounds; 4/4 Table-IV CD4/CD8/ratio exceed Cauchy-Schwarz bound.")
    print(f"Wrote {len(audit_rows)} rows to phase1_extraction_audit.csv and {len(recalc_rows)} rows to phase1_recalculated_effects.csv.")


if __name__ == "__main__":
    main()
