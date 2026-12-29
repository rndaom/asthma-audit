#!/usr/bin/env python3
"""Standalone numerical replication for direct-asthma-regression-4.

Recomputes published regression, correlation, contingency-table, and
summary-table quantities from the five sole-v1 PMC .1.xml records
(PMC1936296.1, PMC11140317.1, PMC12606916.1, PMC5872241.1, PMC5541452.1)
and the archived BMJ Open peer-review history for PMC5541452.1.

Requires only Python 3 standard library modules and reads no external files.
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

Z95 = 1.959963984540054

TABLE_CHECK_FIELDS = [
    "pmcid",
    "pmid",
    "doi",
    "queue_source",
    "queue_flag",
    "table_id",
    "row_label",
    "metric",
    "reported_values",
    "recomputed_values",
    "check_class",
    "delta_or_summary",
    "disposition",
    "notes",
]

ALT_EXP_FIELDS = [
    "pmcid",
    "pmid",
    "issue_ref",
    "candidate_explanation",
    "test_performed",
    "result",
    "supports_explanation",
    "remaining_gap",
]

NOTICE_FIELDS = [
    "pmcid",
    "pmid",
    "doi",
    "pubmed_comments_corrections",
    "crossref_updated_by",
    "crossref_update_to",
    "openalex_status",
    "pubmed_elink_cited_by",
    "crossref_cited_by",
    "citing_pmcs_total",
    "citing_pmcs_fetched",
    "citing_pmcs_404",
    "citing_no_pmcid",
    "citing_sr_ma_count",
    "flagged_value_propagated",
    "notes",
]


def norm_p_2s(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def _betacf(a: float, b: float, x: float) -> float:
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < 1e-300:
        d = 1e-300
    d = 1.0 / d
    h = d
    for m in range(1, 201):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        c = 1.0 + aa / c
        if abs(d) < 1e-300:
            d = 1e-300
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        c = 1.0 + aa / c
        if abs(d) < 1e-300:
            d = 1e-300
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-12:
            break
    return h


def t_p_2s(t: float, df: int) -> float:
    x = df / (df + t * t)
    a = df / 2.0
    b = 0.5
    bt = math.exp(
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def pearson_p_2s(r: float, n: int) -> float:
    if abs(r) >= 1.0:
        return 0.0
    t = abs(r) * math.sqrt((n - 2) / (1.0 - r * r))
    return t_p_2s(t, n - 2)


def chi2_p(x: float, df: int) -> float:
    a = df / 2.0
    y = x / 2.0
    if y <= 0.0:
        return 1.0
    gln = math.lgamma(a)
    if y < a + 1.0:
        ap = a
        s = 1.0 / a
        delta = s
        for _ in range(200):
            ap += 1.0
            delta *= y / ap
            s += delta
            if abs(delta) < abs(s) * 1e-12:
                break
        return 1.0 - s * math.exp(-y + a * math.log(y) - gln)
    b = y + 1.0 - a
    c = 1e300
    d = 1.0 / b
    h = d
    for i in range(1, 200):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < 1e-300:
            d = 1e-300
        c = b + an / c
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-12:
            break
    return math.exp(-y + a * math.log(y) - gln) * h


def chi2_2x2_or_rx2(rows: list[list[int]]) -> tuple[float, int, float]:
    r_tot = [sum(r) for r in rows]
    c_tot = [sum(rows[i][j] for i in range(len(rows))) for j in range(len(rows[0]))]
    n = sum(r_tot)
    stat = 0.0
    for i, r in enumerate(rows):
        for j, obs in enumerate(r):
            exp = r_tot[i] * c_tot[j] / n
            if exp > 0.0:
                stat += (obs - exp) ** 2 / exp
    df = (len(rows) - 1) * (len(rows[0]) - 1)
    return stat, df, chi2_p(stat, df)


def binom_2s(k: int, n: int) -> float:
    pk = math.comb(n, k) * (0.5 ** n)
    return sum(
        math.comb(n, j) * (0.5 ** n)
        for j in range(n + 1)
        if math.comb(n, j) * (0.5 ** n) <= pk + 1e-12
    )


def implied_n_for_r_p(r: float, target_p: float) -> tuple[int, float]:
    best_n = 4
    best_diff = 1e9
    for n in range(4, 301):
        diff = abs(pearson_p_2s(r, n) - target_p)
        if diff < best_diff:
            best_diff = diff
            best_n = n
    return best_n, best_diff


def add_row(rows: list[dict[str, str]], fields: list[str], data: dict[str, object]) -> None:
    row = {k: str(data[k]) for k in fields}
    rows.append(row)


def build_table_checks() -> list[dict[str, str]]:
    out: list[dict[str, str]] = []

    # 1. PMC1936296.1 (PMID:18360623, review-37500, beta_stat)
    meta1 = {
        "pmcid": "PMC1936296.1",
        "pmid": "18360623",
        "doi": "10.2147/tcrm.2007.3.1.157",
        "queue_source": "review-37500/REV37500-017",
        "queue_flag": "beta_stat",
    }
    t5_1936296 = [
        ("FREEDAYS", 0.0069, 0.0024, 2.85, 0.004),
        ("EXACERBATION", -0.0109, 0.0117, -0.93, 0.351),
        ("INFORMATION", -0.3447, 0.1039, -3.32, 0.001),
        ("EXPENSES", -0.0232, 0.0036, -6.51, 0.000),
        ("CONSTANT", -0.7936, 0.4990, -1.59, 0.112),
    ]
    for label, b, se, z_rep, p_rep in t5_1936296:
        zc = b / se
        pc = norm_p_2s(z_rep)
        disp = "consistent_rounding"
        add_row(out, TABLE_CHECK_FIELDS, {
            **meta1,
            "table_id": "Table 5",
            "row_label": label,
            "metric": "coeff/SE vs z and P>|z|",
            "reported_values": f"coeff={b:.4f}; SE={se:.4f}; z={z_rep:.2f}; P={p_rep:.3f}",
            "recomputed_values": f"coeff/SE={zc:.3f}; P(z_rep)={pc:.4f}",
            "check_class": "probit_z_p",
            "delta_or_summary": f"dz={zc - z_rep:+.3f}; dP={pc - p_rep:+.4f}",
            "disposition": disp,
            "notes": "Consistent within 4-decimal rounding of coeff and SE.",
        })

    t6_1936296 = [
        ("FREEDAYS", 0.0078, 0.0016, 4.92, 0.000),
        ("EXACERBATION", -0.0283, 0.0086, -3.28, 0.001),
        ("INFORMATION", -0.5011, 0.0702, -7.14, 0.000),
        ("EXPENSES", -0.0216, 0.0023, -9.53, 0.000),
        ("CONSTANT", -0.5264, 0.03134, -1.68, 0.093),
    ]
    for label, b, se, z_rep, p_rep in t6_1936296:
        zc = b / se
        zc_10 = b / (se * 10.0)
        pc = norm_p_2s(z_rep)
        if label == "CONSTANT":
            disp = "confirmed_discrepancy"
            notes = (
                "Primary flagged cell (REV37500-017). Extra zero after decimal in SE: "
                "printed 0.03134 yields coeff/SE=-16.796, whereas 0.3134 yields "
                f"{zc_10:.3f} (matching printed z=-1.68 and P=0.093)."
            )
            recomp = f"coeff/SE={zc:.3f}; coeff/(10*SE)={zc_10:.3f}; P(z_rep)={pc:.4f}"
            delta = f"dz={zc - z_rep:+.3f}; 10x_SE_dz={zc_10 - z_rep:+.3f}"
        else:
            disp = "consistent_rounding"
            notes = "Consistent within 4-decimal rounding of coeff and SE."
            recomp = f"coeff/SE={zc:.3f}; P(z_rep)={pc:.4f}"
            delta = f"dz={zc - z_rep:+.3f}; dP={pc - p_rep:+.4f}"
        add_row(out, TABLE_CHECK_FIELDS, {
            **meta1,
            "table_id": "Table 6",
            "row_label": label,
            "metric": "coeff/SE vs z and P>|z|",
            "reported_values": f"coeff={b:.4f}; SE={se}; z={z_rep:.2f}; P={p_rep:.3f}",
            "recomputed_values": recomp,
            "check_class": "probit_z_p",
            "delta_or_summary": delta,
            "disposition": disp,
            "notes": notes,
        })

    add_row(out, TABLE_CHECK_FIELDS, {
        **meta1,
        "table_id": "Table 2",
        "row_label": "FREEDAYS level 3",
        "metric": "text label vs numeric value label",
        "reported_values": "Decrease from 180 to 160; value_label=180",
        "recomputed_values": "expected value_label=160",
        "check_class": "additional_table_check",
        "delta_or_summary": "delta=20 days",
        "disposition": "confirmed_discrepancy",
        "notes": "Value label duplicates baseline 180 instead of 160; prose specifies decreases to 160 and 140.",
    })
    sev_sum = 35.7 + 40.5 + 4.8 + 19.9
    add_row(out, TABLE_CHECK_FIELDS, {
        **meta1,
        "table_id": "Table 4",
        "row_label": "Severity diagnosis by physician",
        "metric": "category percent sum",
        "reported_values": "35.7 + 40.5 + 4.8 + 19.9; cum=100",
        "recomputed_values": f"sum={sev_sum:.1f}; 81.0+19.9={81.0+19.9:.1f}",
        "check_class": "additional_table_check",
        "delta_or_summary": f"sum_minus_100={sev_sum - 100.0:+.1f}%",
        "disposition": "confirmed_discrepancy",
        "notes": "Prior cumulative is 81.0%, leaving 19.0%; 19.9 is consistent with a single-digit typo.",
    })
    for lbl, f_days, exac, info, rep_wtp in [
        ("Mean WTP (180/6/1)", 180, 6, 1, 1.65),
        ("Maximum WTP (220/6/1)", 220, 6, 1, 13.54),
        ("Minimum WTP (140/16/2)", 140, 16, 2, -29.80),
    ]:
        du = 0.0069 * (f_days - 180) - 0.0109 * (exac - 10) - 0.3447 * (info - 1)
        wtp = du / 0.0232
        add_row(out, TABLE_CHECK_FIELDS, {
            **meta1,
            "table_id": "Table 7",
            "row_label": lbl,
            "metric": "delta-utility / (-EXPENSES)",
            "reported_values": f"WTP={rep_wtp:.2f}",
            "recomputed_values": f"WTP_rounded_T5={wtp:.2f}",
            "check_class": "additional_table_check",
            "delta_or_summary": f"delta={wtp - rep_wtp:+.2f} USD",
            "disposition": "consistent_rounding",
            "notes": "Offset of ~0.23 USD matches unrounded Table 5 coefficients (excluding constant).",
        })

    # 2. PMC11140317.1 (PMID:38827874, review-10000, beta_exp)
    meta2 = {
        "pmcid": "PMC11140317.1",
        "pmid": "38827874",
        "doi": "10.12669/pjms.40.5.8581",
        "queue_source": "review-10000/REV10000-03",
        "queue_flag": "beta_exp",
    }
    t2_11140317 = [
        ("Any drug allergies", -0.108, 0.662, 0.870, 0.897, 0.245, 3.283),
        ("Any serious allergic reactions", 0.420, 0.625, 0.501, 0.657, 0.193, 2.235),
        ("Rhinitis: None", -1.954, 0.755, 0.010, 0.142, 0.032, 0.623),
        ("Rhinitis: Slight", -1.333, 0.690, 0.053, 0.264, 0.068, 1.020),
        ("Rhinitis: Moderate", 1.716, 0.741, 0.021, 5.562, 1.301, 23.779),
        ("Asthma: None", -2.513, 1.146, 0.028, 0.081, 0.009, 0.766),
        ("Asthma: Slight", -1.217, 1.137, 0.284, 0.296, 0.032, 2.746),
        ("Asthma: Moderate", 0.315, 1.135, 0.781, 1.370, 0.148, 12.676),
        ("Mother education: Primary and below", -1.484, 2.058, 0.471, 0.227, 0.004, 12.813),
        ("Mother education: Secondary", 1.537, 0.878, 0.080, 4.650, 0.833, 25.972),
        ("Mother education: High school", 1.454, 0.770, 0.059, 4.281, 0.946, 19.366),
        ("Mother education: Specialist", 1.376, 0.711, 0.053, 3.959, 0.982, 15.959),
        ("Mother education: Undergraduate", 0.956, 0.685, 0.163, 2.602, 0.679, 9.974),
        ("Distance: <0.5 hour", 0.492, 0.635, 0.439, 1.635, 0.471, 5.674),
        ("Distance: 0.5-1 hour", 0.488, 0.706, 0.490, 1.628, 0.408, 6.492),
        ("Parental awareness: No treatment", -2.754, 0.629, 0.000, 0.064, 0.019, 0.219),
        ("Parental awareness: Medication", -1.959, 0.555, 0.000, 0.141, 0.048, 0.418),
        ("Doctor recommends AIT", 1.658, 0.505, 0.001, 5.247, 1.952, 14.107),
    ]
    for label, b, se, p_rep, or_rep, lo_rep, hi_rep in t2_11140317:
        e_b = math.exp(b)
        e_lo = math.exp(b - Z95 * se)
        e_hi = math.exp(b + Z95 * se)
        pw = norm_p_2s(b / se)
        if label == "Any serious allergic reactions":
            en_b = math.exp(-b)
            en_lo = math.exp(-b - Z95 * se)
            en_hi = math.exp(-b + Z95 * se)
            add_row(out, TABLE_CHECK_FIELDS, {
                **meta2,
                "table_id": "Table-II",
                "row_label": label,
                "metric": "exp(B) and 95% CI vs printed Exp(B)",
                "reported_values": f"B={b:.3f}; SE={se:.3f}; P={p_rep:.3f}; Exp(B)={or_rep:.3f} ({lo_rep:.3f}-{hi_rep:.3f})",
                "recomputed_values": (
                    f"exp(B)={e_b:.3f} ({e_lo:.3f}-{e_hi:.3f}); "
                    f"exp(-B)={en_b:.3f} ({en_lo:.3f}-{en_hi:.3f}); P_wald={pw:.3f}"
                ),
                "check_class": "logistic_exp_b",
                "delta_or_summary": f"exp(B)-rep={e_b - or_rep:+.3f}; exp(-B)-rep={en_b - or_rep:+.3f}",
                "disposition": "confirmed_discrepancy",
                "notes": (
                    "Primary flagged cell (REV10000-03). Missing minus sign on B: "
                    "exp(-0.420)=0.657 with 95% CI 0.193-2.237 matches reported Exp(B) and CI; "
                    "direction in Table-I also shows lower willingness among Yes (61.6% vs 72.0%)."
                ),
            })
        else:
            add_row(out, TABLE_CHECK_FIELDS, {
                **meta2,
                "table_id": "Table-II",
                "row_label": label,
                "metric": "exp(B) and 95% CI vs printed Exp(B)",
                "reported_values": f"B={b:.3f}; SE={se:.3f}; P={p_rep:.3f}; Exp(B)={or_rep:.3f} ({lo_rep:.3f}-{hi_rep:.3f})",
                "recomputed_values": f"exp(B)={e_b:.3f} ({e_lo:.3f}-{e_hi:.3f}); P_wald={pw:.3f}",
                "check_class": "logistic_exp_b",
                "delta_or_summary": f"exp(B)-rep={e_b - or_rep:+.3f}; dP={pw - p_rep:+.3f}",
                "disposition": "consistent_rounding",
                "notes": "Consistent within 3-decimal rounding of B and SE.",
            })

    t1_11140317 = [
        ("Gender", [[88, 122], [94, 102]], 1.503, 0.220),
        ("Age", [[95, 105], [87, 119]], 1.138, 0.286),
        ("Allergens", [[48, 55], [134, 169]], 0.176, 0.675),
        ("Diagnosis", [[83, 101], [19, 33], [70, 86], [7, 3], [3, 1]], 5.485, 0.241),
        ("Rhinitis impact", [[67, 15], [102, 38], [9, 150], [4, 21]], 196.590, 0.000),
        ("Asthma impact", [[114, 41], [49, 46], [16, 123], [3, 14]], 120.910, 0.000),
        ("Adenoid hypertrophy", [[46, 74], [131, 145], [5, 5]], 2.930, 0.231),
        ("Food allergies", [[81, 110], [101, 114]], 0.853, 0.356),
        ("Drug allergy", [[40, 75], [142, 149]], 6.546, 0.011),
        ("Severe allergic reactions", [[51, 86], [131, 138]], 4.831, 0.028),
        ("Father age", [[4, 7], [130, 145], [47, 69], [1, 3]], 2.491, 0.477),
        ("Father education", [[8, 6], [25, 33], [47, 50], [82, 93], [20, 42]], 5.696, 0.223),
        ("Mother age", [[4, 10], [147, 172], [30, 42], [1, 0]], 3.220, 0.359),
        ("Mother education", [[22, 1], [27, 22], [34, 48], [29, 67], [61, 65], [9, 21]], 38.106, 0.000),
        ("Annual household income", [[11, 17], [53, 70], [54, 60], [64, 77]], 0.814, 0.846),
        ("Distance to hospital", [[123, 146], [31, 63], [28, 15]], 12.580, 0.002),
        ("Father allergic", [[71, 85], [111, 139]], 0.048, 0.826),
        ("Mother allergic", [[83, 108], [99, 116]], 0.275, 0.600),
        ("Parental awareness", [[77, 14], [93, 139], [12, 71]], 91.308, 0.000),
        ("Do doctors recommend", [[110, 17], [72, 207]], 130.747, 0.000),
    ]
    for label, mat, chi_rep, p_rep in t1_11140317:
        chi_c, df, p_c = chi2_2x2_or_rx2(mat)
        is_disc = abs(chi_c - chi_rep) > 0.05
        add_row(out, TABLE_CHECK_FIELDS, {
            **meta2,
            "table_id": "Table-I",
            "row_label": label,
            "metric": "Pearson chi2 from printed counts",
            "reported_values": f"chi2={chi_rep:.3f}; P={p_rep:.3f}",
            "recomputed_values": f"chi2={chi_c:.3f}; df={df}; P={p_c:.4f}",
            "check_class": "additional_table_check",
            "delta_or_summary": f"dchi2={chi_c - chi_rep:+.3f}",
            "disposition": "confirmed_discrepancy" if is_disc else "consistent_rounding",
            "notes": (
                "Recomputed 130.476 vs printed 130.747 is consistent with a digit transposition (.476 -> .747); P remains <0.0001."
                if is_disc
                else "Exact Pearson chi2 match to printed counts (n=182 vs 224)."
            ),
        })

    for label, nde, nie, mte in [
        ("Impact of Rhinitis", 26.25, 1.72, 45.29),
        ("Impact of Asthma", 10.71, 1.50, 16.12),
        ("Parental Awareness", 8.25, 1.76, 14.52),
        ("Drug Allergy", 1.30, 0.68, 0.89),
        ("Severe Allergic Reactions", 1.37, 0.70, 0.96),
    ]:
        prod = nde * nie
        add_row(out, TABLE_CHECK_FIELDS, {
            **meta2,
            "table_id": "Table-III",
            "row_label": label,
            "metric": "NDE * NIE vs MTE (with CDE==NDE)",
            "reported_values": f"CDE=NDE={nde:.2f}; NIE={nie:.2f}; MTE={mte:.2f}",
            "recomputed_values": f"NDE*NIE={prod:.2f}",
            "check_class": "additional_table_check",
            "delta_or_summary": f"diff={prod - mte:+.2f}",
            "disposition": "consistent_rounding",
            "notes": "Consistent with multiplicative mediation decomposition without exposure-mediator interaction (CDE=NDE).",
        })

    # 3. PMC12606916.1 (PMID:41219993, review-2500, beta_exp)
    meta3 = {
        "pmcid": "PMC12606916.1",
        "pmid": "41219993",
        "doi": "10.1186/s13052-025-02142-0",
        "queue_source": "review-2500/REV2500-74",
        "queue_flag": "beta_exp",
    }
    t6_12606916 = [
        ("Z-FEV1", -0.258, 0.088, 8.514, 0.004, 0.773, 0.650, 0.919),
        ("Sex", -0.100, 0.248, 0.162, 0.687, 0.905, 0.556, 1.472),
        ("Age", 0.383, 0.777, 0.243, 0.622, 0.612, 0.320, 6.719),
        ("Normal vs Severe", 0.169, 1.813, 0.009, 0.926, 1.184, 0.034, 41.332),
        ("Mild vs Severe", 0.397, 1.833, 0.047, 0.829, 1.488, 0.041, 54.086),
        ("Moderate vs Severe", 1.872, 1.855, 1.018, 0.313, 6.505, 0.171, 246.844),
    ]
    for label, b, se, w_rep, p_rep, or_rep, lo_rep, hi_rep in t6_12606916:
        e_b = math.exp(b)
        e_lo = math.exp(b - Z95 * se)
        e_hi = math.exp(b + Z95 * se)
        w_c = (b / se) ** 2
        p_c = norm_p_2s(b / se)
        gm = math.sqrt(lo_rep * hi_rep)
        if label == "Age":
            add_row(out, TABLE_CHECK_FIELDS, {
                **meta3,
                "table_id": "Table 6",
                "row_label": label,
                "metric": "exp(B), geometric mean of CI, Wald, p",
                "reported_values": f"B={b:.3f}; SE={se:.3f}; Wald={w_rep:.3f}; p={p_rep:.3f}; OR={or_rep:.3f} [{lo_rep:.3f}, {hi_rep:.3f}]",
                "recomputed_values": f"exp(B)={e_b:.3f}; geom_CI={gm:.3f}; 1/exp(B)={1.0/e_b:.3f}; CI=[{e_lo:.3f}, {e_hi:.3f}]; Wald={w_c:.3f}; p={p_c:.3f}",
                "check_class": "logistic_exp_b",
                "delta_or_summary": f"exp(B)-rep={e_b - or_rep:+.3f}; geom_CI-rep={gm - or_rep:+.3f}",
                "disposition": "confirmed_discrepancy",
                "notes": (
                    "Primary flagged cell (REV2500-74). Printed OR=0.612 conflicts with exp(0.383)=1.467 "
                    "and CI geometric mean=1.466; also not equal to 1/exp(0.383)=0.682. B, SE, Wald, p, and CI bounds are mutually consistent."
                ),
            })
        else:
            add_row(out, TABLE_CHECK_FIELDS, {
                **meta3,
                "table_id": "Table 6",
                "row_label": label,
                "metric": "exp(B), geometric mean of CI, Wald, p",
                "reported_values": f"B={b:.3f}; SE={se:.3f}; Wald={w_rep:.3f}; p={p_rep:.3f}; OR={or_rep:.3f} [{lo_rep:.3f}, {hi_rep:.3f}]",
                "recomputed_values": f"exp(B)={e_b:.3f}; geom_CI={gm:.3f}; CI=[{e_lo:.3f}, {e_hi:.3f}]; Wald={w_c:.3f}; p={p_c:.3f}",
                "check_class": "logistic_exp_b",
                "delta_or_summary": f"exp(B)-rep={e_b - or_rep:+.3f}; dW={w_c - w_rep:+.3f}",
                "disposition": "consistent_rounding",
                "notes": "Consistent within 3-decimal rounding of B and SE.",
            })

    extra_12606916 = [
        ("Table 1", "4-18 years 2005BDR- row total", "row sum vs printed total",
         "22 + 853; total=858 (57.4%)", f"22+853={22+853}; 875/1525={875/1525*100:.2f}%; 650+858={650+858}",
         "delta=-17 (650+875=1525)", "confirmed_discrepancy",
         "Row total prints 858 instead of 875; printed percentage 57.4% matches 875/1525."),
        ("Table 1", "<=5 years 2021BDR- column total", "column percent",
         "224 (56.3%) of n=368", f"224/368={224/368*100:.2f}% (207/368={207/368*100:.2f}%)",
         f"delta={56.3 - 224/368*100:+.2f}%", "confirmed_discrepancy",
         "Copies 56.3% from cell 207/368 directly above instead of 224/368=60.9%."),
        ("Table 1", "12-18 years 2005BDR- 2021BDR-", "cell percent",
         "90 (59.5%) of n=153", f"90/153={90/153*100:.2f}%",
         f"delta={59.5 - 90/153*100:+.2f}%", "confirmed_discrepancy",
         "90/153 rounds to 58.8%, not 59.5%."),
        ("Table 1", "McNemar exact p (<=5y, 12-18y, 6-11y, 4-18y)", "discordant pair ratio and exact binomial p",
         "OR=0.294 p<0.017; OR=0.200 p=0.039; OR=0.231 p<0.001; OR=0.239 p<0.001",
         f"5/17={5/17:.3f} p={binom_2s(5,22):.4f}; 2/10={2/10:.3f} p={binom_2s(2,12):.4f}; 15/65={15/65:.3f} p={binom_2s(15,80):.4f}; 22/92={22/92:.3f} p={binom_2s(22,114):.4f}",
         "exact binomial matches", "consistent_rounding",
         "Table 1 McNemar ORs and p-values match exact binomial two-sided discordant-pair tests."),
        ("Table 2", "<=5y Weight, FVC, Z-FVC (BDR+)", "mean diff vs printed 95% CI point estimate",
         "Weight: p=0.993, 0.993[-0.711,0.717]; FVC: p=0.488, 0.488[-0.089,0.043]; Z-FVC: p=0.908, 0.908[-0.39,0.30]",
         f"Weight diff={18.48-18.48:+.3f}; FVC diff={0.90-0.92:+.3f}; Z-FVC diff={0.04-0.06:+.3f}",
         "p-value pasted as point estimate in 3 rows", "confirmed_discrepancy",
         "All three rows print the p-value where the mean difference belongs; CIs bracket the true mean differences."),
        ("Table 2", "6-11y FEF75 N(%)<LLN (2021BDR-)", "cell percent",
         "280(445.1%) of n=621", f"280/621={280/621*100:.1f}%",
         "delta=+400.0% (extra leading 4)", "confirmed_discrepancy",
         "Typographical duplicated digit: 445.1% instead of 45.1%."),
        ("Table 2", "<=5y Z-FEF75 (2021BDR-)", "SD sign",
         "-1.40 ± -1.59", "SD must be >= 0 (1.59)",
         "negative SD printed", "confirmed_discrepancy",
         "Spurious minus sign before standard deviation."),
        ("Table 2", "6-11y Z-FEF25-75 (BDR-)", "mean diff inside 95% CI",
         "0.006[0.170,0.182]", "point est 0.006 outside [0.170, 0.182]; -0.170 symmetric",
         "missing minus on lower bound", "confirmed_discrepancy",
         "Midpoint of [-0.170, 0.182] is +0.006, matching printed point estimate."),
        ("Table 2", "12-18y Weight & <=5y Z-FEF25-75 (BDR+)", "row-duplicate mean-diff/CI",
         "12-18y Weight: 0.045[-4.270,4.359]; <=5y Z-FEF25-75: 0.038[-0.318,0.395]",
         f"12-18y Weight diff={49.00-49.34:+.2f}; <=5y Z-FEF25-75 diff={-1.36-(-1.39):+.2f}",
         "copied from immediately preceding row", "confirmed_discrepancy",
         "12-18y Weight copies 12-18y Height; <=5y Z-FEF25-75 copies <=5y Z-FEF75."),
        ("Table 3", "12-18y inconsistent header %", "percent of age stratum",
         "12(0.65%) (repeated in Results prose)", f"12/153={12/153*100:.2f}% (1/153={1/153*100:.2f}%)",
         f"delta={0.65 - 12/153*100:+.2f}%", "confirmed_discrepancy",
         "Results text also prints 0.65% for 12-18 years; 12/153 is 7.84%."),
        ("Table 3", "<=5y FEF75 N(%)<LLN", "denominator check",
         "63(38.4%) of 139; 8(4.9%) of 22", f"63/139={63/139*100:.1f}%, 8/22={8/22*100:.1f}% vs /164={63/164*100:.1f}%, {8/164*100:.1f}%",
         "wrong denominator (164 used)", "confirmed_discrepancy",
         "Both percentages divide by 164 rather than group sizes 139 and 22."),
        ("Table 3", "12-18y FEF75 & N(%)<LLN OR", "CI sign and decimal",
         "0.103[0.144,0.350]; OR=1.091[0.288,4127]", "mid(-0.144,0.350)=0.103; geom(0.288,4.127)=1.090",
         "dropped minus (-0.144) and decimal (4.127)", "confirmed_discrepancy",
         "Both entries are recoverable from the adjacent point estimates."),
        ("Table 5", "Z-FEV1 (2005+2021+ vs 2005-2021+)", "mean diff vs Table 4 and 95% CI",
         "0.213[2.37,3.25]", f"T4 diff={-1.27 - 1.54:+.2f}; CI mid={(2.37+3.25)/2:.2f}",
         "point est 0.213 outside CI; sign reversed vs T4", "confirmed_discrepancy",
         "0.213 appears in 3 rows of the same Table 5 column (Z-FVC, Z-FEV1, Z-FEF75); Table 4 difference is -2.81."),
        ("Table 7", "2005BDR+ Gamma (prose vs table)", "cross-check text vs Table 7",
         "Table 7: Gamma=0.186, p=0.002; Results prose: Gamma=0.125, p=0.001", "mismatch between prose and Table 7",
         "delta_gamma=0.061", "confirmed_discrepancy",
         "Same 2005BDR+ trend test prints different Gamma and p in text vs Table 7."),
        ("Table 8", "Mild (2005+2021-, n=92) & footnote", "percent sum and footnote stats",
         "Mild 27(33.0%); footnote: OR = -.142, p = -0.114 p < 0.003", f"27/92={27/92*100:.1f}%; col_sum={27.2+33.0+35.9+7.6:.1f}%",
         "delta=+3.7%; negative OR and negative p", "confirmed_discrepancy",
         "Printed footnote contains impossible negative OR and negative p-value, plus duplicated p < 0.003."),
    ]
    for tid, rl, metric, rep, rec, delta, disp, notes in extra_12606916:
        add_row(out, TABLE_CHECK_FIELDS, {
            **meta3,
            "table_id": tid,
            "row_label": rl,
            "metric": metric,
            "reported_values": rep,
            "recomputed_values": rec,
            "check_class": "additional_table_check",
            "delta_or_summary": delta,
            "disposition": disp,
            "notes": notes,
        })

    # 4. PMC5872241.1 (PMID:29599679, review-27500, ci_excludes_null)
    meta4 = {
        "pmcid": "PMC5872241.1",
        "pmid": "29599679",
        "doi": "10.5114/ada.2017.71421",
        "queue_source": "review-27500/REV27500-023",
        "queue_flag": "ci_excludes_null",
    }
    t3_5872241 = [
        ("ACT score", 0.47, 0.31, 0.63, 0.023),
        ("FEV1(%)", 0.52, 0.40, 0.72, 0.041),
        ("Bronchodilator response (%)", -0.56, -0.64, -0.25, 0.034),
        ("Total IgE [IU/ml]", -0.61, -0.74, -0.24, 0.006),
        ("PC20 [mg/ml]", 0.28, 0.12, 0.32, 0.07),
        ("Absolute Treg count [cells/uL]", 0.41, 0.23, 0.50, 0.14),
        ("IL-4 [pg/ml]", -0.10, -0.80, 0.46, 0.604),
    ]
    for label, b, lo, hi, p_rep in t3_5872241:
        mid = (lo + hi) / 2.0
        se_ci = (hi - lo) / (2.0 * Z95)
        p_ci = norm_p_2s(b / se_ci)
        excl = lo > 0.0 or hi < 0.0
        asym = abs(b - mid)
        if label == "Absolute Treg count [cells/uL]":
            disp = "confirmed_discrepancy"
            notes = (
                "Primary flagged cell (REV27500-023). 95% CI (0.23-0.50) strictly excludes 0 "
                "despite P=0.14; also asymmetric around beta (midpoint=0.365, diff=+0.045)."
            )
        elif label == "PC20 [mg/ml]":
            disp = "confirmed_discrepancy"
            notes = (
                "Second row where 95% CI (0.12-0.32) strictly excludes 0 despite P=0.07; "
                "also asymmetric around beta (midpoint=0.220, diff=+0.060)."
            )
        elif asym > 0.01:
            disp = "confirmed_discrepancy"
            notes = (
                f"CI excludes 0 consistent with P<0.05 (where applicable), but CI is asymmetric around beta "
                f"(diff={b - mid:+.3f}) and implied Wald P={p_ci:.3g} differs sharply from reported P={p_rep}."
            )
        else:
            disp = "inconsistent_se_p"
            notes = f"CI is symmetric around beta (0.000), but implied Wald P={p_ci:.3g} is much smaller than reported P={p_rep}."
        add_row(out, TABLE_CHECK_FIELDS, {
            **meta4,
            "table_id": "Table 3",
            "row_label": label,
            "metric": "95% CI symmetry, null exclusion vs P-value",
            "reported_values": f"beta={b:.2f} ({lo:.2f} to {hi:.2f}); P={p_rep}",
            "recomputed_values": f"mid={mid:.3f}; excl_0={excl}; SE_from_CI={se_ci:.3f}; P_wald={p_ci:.3g}",
            "check_class": "regression_ci_p",
            "delta_or_summary": f"beta-mid={b - mid:+.3f}; excl_0={excl}; P={p_rep}",
            "disposition": disp,
            "notes": notes,
        })

    t2_5872241 = [
        ("ACT score", 0.498, "<0.001"),
        ("Daily dietary vitamin D", 0.134, "0.043"),
        ("VDBP", 0.377, "0.043"),
        ("Absolute eosinophil count", 0.009, "0.923"),
        ("Total IgE", -0.532, "0.041"),
        ("Absolute Treg count", 0.403, "0.034"),
        ("IL-2", -0.226, "0.072"),
        ("IL-4", -0.293, "0.001"),
        ("IL-10", -0.099, "0.283"),
        ("IL-12", 0.151, "0.099"),
        ("IL-13", 0.128, "0.164"),
        ("TGF-beta", -0.170, "0.064"),
        ("IFN-gamma", -0.195, "0.064"),
        ("FEV1%", 0.483, "0.031"),
        ("Bronchodilator response (%)", -0.468, "0.038"),
        ("PC20", 0.346, "0.453"),
    ]
    for label, r, p_rep_s in t2_5872241:
        p120 = pearson_p_2s(r, 120)
        p30 = pearson_p_2s(r, 30)
        if p_rep_s == "<0.001":
            disp = "consistent_n120"
            delta = f"p120={p120:.3g} (<0.001)"
            notes = "Matches pooled n=120 (<0.001); note repeated measures (30 subjects x 4 seasons)."
        else:
            p_rep = float(p_rep_s)
            n_imp, _ = implied_n_for_r_p(r, p_rep)
            if abs(p120 - p_rep) <= 0.005:
                disp = "consistent_n120"
                notes = f"Matches naive Pearson t-test at n=120 (df=118; implied n={n_imp})."
            else:
                disp = "confirmed_discrepancy"
                extra = ""
                if label == "Daily dietary vitamin D":
                    extra = " More significant than naive n=120 allows (0.043 vs 0.145); duplicates VDBP P=0.043."
                elif label == "IFN-gamma":
                    extra = " Duplicates TGF-beta P=0.064 directly above."
                elif label == "PC20":
                    extra = " r=0.346 yields p=0.00011 at n=120 and p=0.061 at n=30 vs printed 0.453."
                notes = f"Inconsistent with naive Pearson t-test at n=120 (p={p120:.4g}) and implied n={n_imp}.{extra}"
            delta = f"p120-rep={p120 - p_rep:+.4g}; implied_n={n_imp}"
        add_row(out, TABLE_CHECK_FIELDS, {
            **meta4,
            "table_id": "Table 2",
            "row_label": label,
            "metric": "Pearson r to two-sided p (n=120 vs n=30)",
            "reported_values": f"r={r:+.3f}; P={p_rep_s}",
            "recomputed_values": f"p(n=120)={p120:.4g}; p(n=30)={p30:.4g}",
            "check_class": "additional_table_check",
            "delta_or_summary": delta,
            "disposition": disp,
            "notes": notes,
        })

    # 5. PMC5541452.1 (PMID:28698345, review-30000, ci_includes_null)
    meta5 = {
        "pmcid": "PMC5541452.1",
        "pmid": "28698345",
        "doi": "10.1136/bmjopen-2017-016409",
        "queue_source": "review-30000/REV30000-043",
        "queue_flag": "ci_includes_null",
    }
    t3_5541452 = [
        ("Age", -0.52, -0.65, -0.40, "<0.0001", False),
        ("Female (vs Male)", -1.40, -1.88, 0.91, "<0.0001", True),
        ("Urban (vs Rural)", -0.85, -1.55, 0.14, "0.0189", True),
        ("BMI", -0.10, -0.17, 0.03, "0.0034", True),
        ("Active smoking", 0.47, -0.42, 1.36, "0.3017", False),
        ("Passive smoking", -0.04, -0.62, 0.53, "0.8842", False),
        ("November-March", -3.38, -3.97, 2.79, "<0.0001", True),
    ]
    for label, b, lo, hi, p_rep_s, dropped_minus in t3_5541452:
        mid_rep = (lo + hi) / 2.0
        if dropped_minus:
            mid_fix = (lo - hi) / 2.0
            se_fix = (-hi - lo) / (2.0 * Z95)
            p_fix = norm_p_2s(b / se_fix)
            draft_note = "Archived peer-review draft_revisions.pdf (R0 and R1) retains the minus sign."
            tag = "Primary flagged cell (REV30000-043). " if label == "BMI" else ""
            add_row(out, TABLE_CHECK_FIELDS, {
                **meta5,
                "table_id": "Table 3",
                "row_label": label,
                "metric": "95% CI symmetry and upper-bound sign",
                "reported_values": f"coeff={b:.2f}; CI=({lo:.2f} to {hi:.2f}); p={p_rep_s}",
                "recomputed_values": f"mid_rep={mid_rep:.3f}; with_neg_upper: CI=({lo:.2f} to {-hi:.2f}), mid={mid_fix:.3f}, P_z={p_fix:.4g}",
                "check_class": "regression_ci_p",
                "delta_or_summary": f"coeff-mid_rep={b - mid_rep:+.3f}; coeff-mid_fix={b - mid_fix:+.3f}",
                "disposition": "confirmed_discrepancy_typesetting",
                "notes": f"{tag}Dropped minus sign on upper CI bound in published XML; {draft_note}",
            })
        else:
            se_c = (hi - lo) / (2.0 * Z95)
            p_c = norm_p_2s(b / se_c)
            add_row(out, TABLE_CHECK_FIELDS, {
                **meta5,
                "table_id": "Table 3",
                "row_label": label,
                "metric": "95% CI symmetry and p-value",
                "reported_values": f"coeff={b:.2f}; CI=({lo:.2f} to {hi:.2f}); p={p_rep_s}",
                "recomputed_values": f"mid={mid_rep:.3f}; SE_from_CI={se_c:.3f}; P_z={p_c:.4g}",
                "check_class": "regression_ci_p",
                "delta_or_summary": f"coeff-mid={b - mid_rep:+.3f}",
                "disposition": "consistent_rounding",
                "notes": "Symmetric CI and p-value consistent with linear regression estimate.",
            })

    add_row(out, TABLE_CHECK_FIELDS, {
        **meta5,
        "table_id": "Table 1",
        "row_label": "Deficiency (<20 ng/mL): Sex",
        "metric": "weighted percent sum",
        "reported_values": "Male 914 (51.20%); Female 929 (37.45%)",
        "recomputed_values": f"sum={51.20+37.45:.2f}%; 100-51.20={100.0-51.20:.2f}%; unweighted_F={929/(914+929)*100:.2f}%",
        "check_class": "additional_table_check",
        "delta_or_summary": f"sum_minus_100={51.20+37.45-100.0:+.2f}%",
        "disposition": "confirmed_discrepancy_author_manuscript",
        "notes": "Already printed as 929 (37.45) in both R0 and R1 of draft_revisions.pdf; all other Table 1 columns sum to 100.00%.",
    })
    add_row(out, TABLE_CHECK_FIELDS, {
        **meta5,
        "table_id": "Table 2 vs Table 6",
        "row_label": "Atopic dermatitis Yes/No mean 25OHD",
        "metric": "cross-table label alignment and SE label",
        "reported_values": "T2: No=16.68±0.18, Yes=16.63±0.32; T6 unadj: Yes=16.68±0.18, No=16.63±0.32 (footnote says mean±SD)",
        "recomputed_values": f"SE_diff_approx={math.hypot(0.18,0.32):.2f} (T6 prints 0.34); SE ratio={0.32/0.18:.2f} vs sqrt(2247/268)={math.sqrt(2247/268):.2f}",
        "check_class": "additional_table_check",
        "delta_or_summary": "Yes/No rows inverted in T6; SE mislabeled as SD",
        "disposition": "confirmed_discrepancy_author_manuscript",
        "notes": "Labels already inverted (and mean±SD footnote already present) in R0 and R1 of draft_revisions.pdf.",
    })
    add_row(out, TABLE_CHECK_FIELDS, {
        **meta5,
        "table_id": "Table 2 vs Table 6",
        "row_label": "Asthma Yes/No mean 25OHD",
        "metric": "cross-table label alignment and weighted-mean check",
        "reported_values": "T2: No=16.70±0.18, Yes=16.22±0.62; T6 unadj: Yes=16.70±0.18, No=16.22±0.62; T6 adj: Yes=16.88±0.15, No=16.15±0.47",
        "recomputed_values": f"T2_wmean={0.9587*16.70+0.0413*16.22:.2f} vs total=16.68; swapped_wmean={0.0413*16.70+0.9587*16.22:.2f}; SE_ratio={0.62/0.18:.2f}",
        "check_class": "additional_table_check",
        "delta_or_summary": "Yes/No rows inverted in T6 (unadj and adj); SE mislabeled as SD",
        "disposition": "confirmed_discrepancy_author_manuscript",
        "notes": (
            "Total mean (16.68) and larger SE in the smaller asthma subgroup (n=103 vs 2412) confirm Table 2 orientation; "
            "inversion already present in R0 and R1 of draft_revisions.pdf. Table 5 ORs (>1 for deficiency) also point toward lower 25OHD in asthma."
        ),
    })

    for label, or_rep, lo_rep, hi_rep in [
        ("Age", 1.22, 1.13, 1.31),
        ("Female", 1.68, 1.28, 2.21),
        ("Urban", 1.32, 0.96, 1.81),
        ("BMI", 1.07, 1.03, 1.12),
        ("November-March", 4.49, 3.25, 6.22),
    ]:
        ln_or = math.log(or_rep)
        mid = (math.log(lo_rep) + math.log(hi_rep)) / 2.0
        add_row(out, TABLE_CHECK_FIELDS, {
            **meta5,
            "table_id": "Table 4",
            "row_label": label,
            "metric": "ln(OR) vs midpoint of ln(95% CI)",
            "reported_values": f"OR={or_rep:.2f} ({lo_rep:.2f} to {hi_rep:.2f})",
            "recomputed_values": f"ln(OR)={ln_or:.3f}; mid={mid:.3f}",
            "check_class": "additional_table_check",
            "delta_or_summary": f"diff={ln_or - mid:+.3f}",
            "disposition": "consistent_rounding",
            "notes": "Ordinal logistic ORs are internally consistent and align in direction with Table 3 negative linear betas.",
        })

    return out


def build_alt_explanations() -> list[dict[str, str]]:
    rows = [
        ("PMC1936296.1", "18360623", "Table 6 CONSTANT SE=0.03134", "Decimal-place typo in SE (0.3134 -> 0.03134)",
         "Compare coeff/SE and coeff/(10*SE) against printed z=-1.68 and P=0.093",
         "coeff/0.03134=-16.796 vs coeff/0.3134=-1.680; P(z=-1.68)=0.0930 matches printed 0.093",
         "yes", "None for CONSTANT; Table 2 value label 180 and Table 4 19.9% are separate single-value typos."),
        ("PMC1936296.1", "18360623", "Table 5/6 small z deviations", "Rounding of printed coeff and SE to 4 decimals",
         "Check max |coeff/SE - z| across remaining 9 rows",
         "Table 5 max dz=0.066 (EXPENSES); Table 6 max dz=0.139 (EXPENSES), consistent with 4-decimal rounding of small coefficients/SEs",
         "yes", "Original microdata/software output not archived."),
        ("PMC11140317.1", "38827874", "Table-II serious allergic reactions B=0.420 vs Exp(B)=0.657", "Dropped minus sign on B (-0.420 -> 0.420)",
         "Compare exp(-B) and exp(-B +/- 1.96*SE) against printed Exp(B) and 95% CI, plus Table-I direction",
         "exp(-0.420)=0.657 (0.193-2.237) matches printed 0.657 (0.193-2.235); Table-I shows 61.6% vs 72.0% willing among Yes",
         "yes", "Author logistic regression output not archived."),
        ("PMC11140317.1", "38827874", "Table-I Do doctors recommend chi2=130.747", "Digit transposition in printed chi2 (130.476 -> 130.747)",
         "Recompute Pearson chi2 from all 20 Table-I contingency subtables",
         "19/20 match within 0.001; only Doctor recommend differs (130.476 vs 130.747), P<0.0001 unchanged",
         "yes", "Original SPSS output not archived."),
        ("PMC11140317.1", "38827874", "Table-III CDE equals NDE in all 5 rows", "Log-linear/logistic mediation without exposure-mediator interaction",
         "Check CDE==NDE and NDE*NIE vs MTE across all 5 pathways",
         "NDE*NIE equals MTE within 0.14 across all 5 rows (rounding only)",
         "yes", "Stata paramed code and interaction-test output not archived."),
        ("PMC12606916.1", "41219993", "Table 6 Age OR=0.612 vs exp(0.383)=1.467", "Reciprocal OR or copy-paste typo",
         "Compare OR to exp(B), 1/exp(B), and geometric mean of printed 95% CI [0.320, 6.719]",
         "exp(0.383)=1.467; geom_CI=1.466; 1/exp(0.383)=0.682 (still != 0.612)",
         "no", "0.612 cannot be derived from B or CI bounds; source SPSS output needed."),
        ("PMC12606916.1", "41219993", "Tables 1/2/3/5/7/8 multiple discrepancies", "Manual transcription / copy-paste across tables",
         "Cross-check cell sums, denominators, duplicate mean-diff/CI strings, and prose vs tables",
         "Table 2 pastes p-values into 3 CI point estimates; Table 5 repeats 0.213 across 3 rows; Table 3 uses wrong denominator 164; Table 8 prints negative OR and p",
         "partial", "Extent of transcription vs software-export errors requires original dataset/SPSS output."),
        ("PMC5872241.1", "29599679", "Table 3 Absolute Treg & PC20 CIs exclude 0 despite P=0.14 and P=0.07", "Asymmetric bootstrap/profile CI or mismatched test p-value",
         "Compute CI midpoint, symmetry (beta-mid), and Wald P from CI width across all 7 Table 3 rows",
         "Methods describe standard SPSS 16.0 multivariate linear regression (no bootstrap); 6/7 CIs are asymmetric around beta (diff up to -0.120)",
         "no", "Cannot reconcile CI excluding 0 with P>0.05 without raw longitudinal data and model output."),
        ("PMC5872241.1", "29599679", "Table 2 r-to-P mismatches on 9/16 rows", "Repeated-measures clustering / mixed model adjustment",
         "Compare printed P to naive Pearson t-test P at n=120 and n=30; solve for implied n",
         "6/16 rows match naive n=120 within 0.001, while Daily dietary vitD (r=0.134, P=0.043 vs p120=0.1445) is MORE significant than n=120 allows; 2 rows repeat the preceding row's P",
         "no", "Clustering inflates P rather than shrinking it; Methods report pooled analysis only and raw data are unavailable."),
        ("PMC5541452.1", "28698345", "Table 3 dropped minus signs on 4 upper CI bounds", "Production/typesetting conversion replacing ', -' with ' to '",
         "Inspect archived peer-review PDFs (draft_revisions.pdf R0 and R1) for Table 3",
         "All 4 minus signs (-0.91, -0.14, -0.03, -2.79) are present in both R0 and R1 of draft_revisions.pdf",
         "yes", "Proves post-acceptance typesetting origin; published XML/PDF lacks correction."),
        ("PMC5541452.1", "28698345", "Table 1 Female Deficiency 37.45% and Table 6 Yes/No row swaps", "Author-manuscript error prior to acceptance",
         "Inspect draft_revisions.pdf R0 and R1 for Table 1 and Table 6; check weighted mean and SE ratios against Table 2",
         "37.45%, inverted AD/Asthma Yes/No labels (unadj and adj), and mean±SD footnote all already appear in R0 and R1",
         "no", "Not caused by typesetting; Table 2 orientation matches overall mean 16.68 and subgroup sample sizes (n=2412 vs 103)."),
    ]
    return [dict(zip(ALT_EXP_FIELDS, r)) for r in rows]


def build_notices() -> list[dict[str, str]]:
    rows = [
        ("PMC1936296.1", "18360623", "10.2147/tcrm.2007.3.1.157", "none", "0", "0", "http_429",
         "2", "6", "2", "2", "0", "0", "1", "no",
         "No erratum/retraction in PubMed or CrossRef. 1 citing SR (PMC8738458, PMID:34250574) references study qualitatively; no flagged value repeated."),
        ("PMC11140317.1", "38827874", "10.12669/pjms.40.5.8581", "none", "0", "0", "http_429",
         "2", "1", "2", "2", "0", "0", "0", "no",
         "No erratum/retraction in PubMed or CrossRef. Both citing PMC XMLs (PMC12954961, PMC11732536) contain no flagged values."),
        ("PMC12606916.1", "41219993", "10.1186/s13052-025-02142-0", "none", "0", "0", "http_429",
         "0", "2", "0", "0", "0", "0", "0", "no_citing_records",
         "No erratum/retraction in PubMed or CrossRef. PubMed elink returned 0 citing PMIDs (CrossRef reports 2 citations)."),
        ("PMC5872241.1", "29599679", "10.5114/ada.2017.71421", "none", "0", "0", "http_429",
         "14", "26", "13", "11", "2", "1", "4", "yes_table2_pvalues_in_sr",
         "4 citing SR/MAs inspected: PMC12947299 (2026) lists n=30, repeats discrepant Table 2 P-values (0.031, 0.038, 0.041, 0.034, 0.072, 0.064), and pools study into 4 meta-analyses (FEV1%, IgE, eosinophils, IL-10; forest plot weights are image-only). PMC10553772 (2023) repeats r=0.483, P=0.031 with n=30. PMC6781357 (2019) extracts r=0.483 and r=0.498 with n=30. PMC11423515 (2024) extracts directional arrows and rates RoB Low. 2 S3 XMLs returned HTTP 404 (PMC11288245, PMC7944353); 1 citing PMID has no PMCID (PMID:36809416)."),
        ("PMC5541452.1", "28698345", "10.1136/bmjopen-2017-016409", "none", "0", "0", "http_429",
         "14", "23", "14", "14", "0", "0", "0", "no",
         "No erratum/retraction in PubMed or CrossRef. All 14 citing PMC XMLs fetched; none repeat dropped-sign CI strings, 37.45%, or Table 6 means. Archived peer-review PDFs fetched from S3 (reviewer_comments.pdf 132391 B; draft_revisions.pdf 1032510 B)."),
    ]
    return [dict(zip(NOTICE_FIELDS, r)) for r in rows]


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Recompute direct-asthma-regression-4 audit CSVs.")
    parser.add_argument("--out", required=True, help="Output directory for the 3 generated CSV files.")
    args = parser.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    table_checks = build_table_checks()
    alt_exps = build_alt_explanations()
    notices = build_notices()

    write_csv(out_dir / "table_checks.csv", TABLE_CHECK_FIELDS, table_checks)
    write_csv(out_dir / "alternative_explanations.csv", ALT_EXP_FIELDS, alt_exps)
    write_csv(out_dir / "notices_and_citations.csv", NOTICE_FIELDS, notices)

    print(f"table_checks={len(table_checks)} alternative_explanations={len(alt_exps)} notices_and_citations={len(notices)}")


if __name__ == "__main__":
    main()
