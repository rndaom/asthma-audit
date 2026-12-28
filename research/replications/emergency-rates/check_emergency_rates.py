#!/usr/bin/env python3
"""Standalone verification script for PMC8914610 s003.xls rows 21 & 24 vs Tables 4-5.

Runs cleanly with Python 3 stdlib and zero scratch/ dependency (reproducing
s003_audit.csv and hypotheses_audit.csv byte-identically). When run inside the
repository with cached s003.xls and scratch/PMC8914610.1.xml present, also
cross-verifies the embedded literal inputs against those files read-only.
"""

from __future__ import annotations

import argparse
import csv
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] if len(HERE.parents) >= 3 else None
S003_PATH = (
    REPO / "research" / "supplements" / "batch6000" / "scratch" / "files"
    / "398_PMC8914610_aair-14-220-s003.xls"
    if REPO is not None else None
)
STATIC_CELLS_DIR = (REPO / "research" / "supplements" / "content") if REPO is not None else None
XML_PATH = HERE / "scratch" / "PMC8914610.1.xml"

# Verified literal counts and person-years from s003.xls R02:R03 and main Table 4
STRATA_META = {
    ("inh", "tot"): {"n": 9983, "py": 4104.82},
    ("inh", "ge3"): {"n": 1198, "py": 748.35},
    ("inh", "lt3"): {"n": 8785, "py": 3356.47},
    ("orl", "tot"): {"n": 27885, "py": 14491.75},
    ("orl", "ge3"): {"n": 3386, "py": 2158.41},
    ("orl", "lt3"): {"n": 24499, "py": 12333.34},
}

# Verified Table 4 asthma exacerbation raw Poisson rates (per 1,000 PY)
TABLE4_RATES = [
    ("tot", "orl", 27885, 14491.75, 545, 37.61),
    ("tot", "inh", 9983, 4104.82, 78, 19.00),
    ("ge3", "orl", 3386, 2158.41, 362, 167.72),
    ("ge3", "inh", 1198, 748.35, 52, 69.49),
    ("lt3", "orl", 24499, 12333.34, 183, 14.84),
    ("lt3", "inh", 8785, 3356.47, 26, 7.75),
]

# Verified s003.xls rate rows (R07, R10, R13, R18, R21, R24) paired with
# Had >= 1 event counts (R06, R09, R12, R17, R20, R23) and Table 5 unadjusted IRRs.
RATE_ROWS = [
    # (row, count_row, outcome, stratum, inh_ge1, inh_m, inh_se, orl_ge1, orl_m, orl_se, t5_irr, t5_lo, t5_hi, t5_p, t5_ps_note)
    ("R07", "R06", "All-cause outpatient visits", "tot", 9963, 19.97, 0.16, 27821, 32.50, 0.14, 0.61, 0.60, 0.63, "< 0.0001", "0.75 (0.74-0.76)"),
    ("R07", "R06", "All-cause outpatient visits", "ge3", 1195, 23.05, 0.45, 3376, 32.60, 0.37, 0.71, 0.68, 0.74, "< 0.0001", "0.86 (0.83-0.90)"),
    ("R07", "R06", "All-cause outpatient visits", "lt3", 8768, 19.52, 0.16, 24445, 32.47, 0.16, 0.60, 0.59, 0.61, "< 0.0001", "0.73 (0.72-0.74)"),
    ("R10", "R09", "All-cause ER visits", "tot", 600, 0.20, 0.02, 2498, 0.24, 0.01, 0.83, 0.67, 1.03, "0.0862", "0.89 (0.72-1.11)"),
    ("R10", "R09", "All-cause ER visits", "ge3", 163, 0.36, 0.06, 538, 0.39, 0.02, 0.92, 0.64, 1.32, "0.6543", "0.98 (0.68-1.43)"),
    ("R10", "R09", "All-cause ER visits", "lt3", 437, 0.17, 0.02, 1960, 0.22, 0.01, 0.78, 0.59, 1.03, "0.0754", "0.87 (0.68-1.13)"),
    ("R13", "R12", "All-cause hospitalizations", "tot", 1052, 0.43, 0.03, 4960, 0.62, 0.01, 0.70, 0.61, 0.80, "< 0.0001", "0.80 (0.69-0.91)"),
    ("R13", "R12", "All-cause hospitalizations", "ge3", 254, 0.75, 0.09, 1090, 1.02, 0.04, 0.73, 0.58, 0.94, "0.0128", "0.90 (0.71-1.15)"),
    ("R13", "R12", "All-cause hospitalizations", "lt3", 798, 0.39, 0.03, 3870, 0.55, 0.01, 0.70, 0.59, 0.82, "< 0.0001", "0.78 (0.66-0.93)"),
    ("R18", "R17", "Asthma-related outpatient visits", "tot", 9350, 4.77, 0.06, 21216, 7.74, 0.05, 0.62, 0.60, 0.63, "< 0.0001", "0.64 (0.62-0.66)"),
    ("R18", "R17", "Asthma-related outpatient visits", "ge3", 1181, 7.20, 0.14, 3295, 10.60, 0.12, 0.68, 0.65, 0.71, "< 0.0001", "0.69 (0.66-0.72)"),
    ("R18", "R17", "Asthma-related outpatient visits", "lt3", 8169, 4.37, 0.06, 17921, 7.27, 0.05, 0.60, 0.58, 0.62, "< 0.0001", "0.64 (0.62-0.65)"),
    ("R21", "R20", "Asthma-related ER visits", "tot", 133, 0.04, 0.00, 302, 0.06, 0.02, 0.62, 0.31, 1.23, "0.1698", "0.56 (0.29-1.09)"),
    ("R21", "R20", "Asthma-related ER visits", "ge3", 59, 0.11, 0.02, 174, 0.12, 0.04, 0.89, 0.40, 1.96, "0.7756", "0.80 (0.44-1.45)"),
    ("R21", "R20", "Asthma-related ER visits", "lt3", 74, 0.09, 0.27, 128, 0.22, 0.50, 0.44, 0.07, 2.60, "0.3658", "Not estimable"),
    ("R24", "R23", "Asthma-related hospitalizations", "tot", 223, 0.06, 0.00, 1036, 0.21, 0.05, 0.29, 0.18, 0.46, "< 0.0001", "0.29 (0.17-0.50)"),
    ("R24", "R23", "Asthma-related hospitalizations", "ge3", 112, 0.19, 0.02, 563, 0.47, 0.10, 0.39, 0.24, 0.64, "0.0002", "0.46 (0.28-0.74)"),
    ("R24", "R23", "Asthma-related hospitalizations", "lt3", 111, 0.03, 0.00, 473, 0.31, 0.16, 0.11, 0.04, 0.30, "< 0.0001", "0.11 (0.04-0.31)"),
]

DURATION_ROWS = [
    ("R14", "All-cause hospitalization days", "inh", 1052, 11.73, 254, 13.57, 798, 11.03),
    ("R14", "All-cause hospitalization days", "orl", 4960, 15.12, 1090, 17.15, 3870, 14.49),
    ("R25", "Asthma-related hospitalization days", "inh", 223, 9.01, 112, 10.18, 111, 7.70),
    ("R25", "Asthma-related hospitalization days", "orl", 1036, 12.82, 563, 14.12, 473, 10.90),
]

S003_FIELDS = [
    "row",
    "outcome",
    "stratum",
    "inh_n",
    "inh_py",
    "inh_ge1",
    "inh_mean",
    "inh_se",
    "inh_min_rate_ge1_py",
    "inh_ratio_to_min_rate",
    "inh_se_over_mean",
    "inh_poisson_se",
    "orl_n",
    "orl_py",
    "orl_ge1",
    "orl_mean",
    "orl_se",
    "orl_min_rate_ge1_py",
    "orl_ratio_to_min_rate",
    "orl_se_over_mean",
    "orl_poisson_se",
    "s003_ratio_inh_orl",
    "s003_ratio_round_lo",
    "s003_ratio_round_hi",
    "table5_unadj_irr",
    "table5_ci_lo",
    "table5_ci_hi",
    "table5_p",
    "ratio_band_overlaps_t5",
    "delta_se_log_ratio",
    "delta_se_band_lo",
    "delta_se_band_hi",
    "t5_log_ci_se",
    "t5_se_in_delta_band",
    "table5_ps_adj_irr",
]

HYP_FIELDS = [
    "hypothesis_id",
    "hypothesis",
    "test_metric",
    "observed_evidence",
    "verdict",
    "limits_and_caveats",
]


def verify_cached_inputs() -> str:
    if not (S003_PATH and S003_PATH.exists() and STATIC_CELLS_DIR and STATIC_CELLS_DIR.exists()):
        return "embedded_only (cached s003.xls not found)"
    sys.path.insert(0, str(STATIC_CELLS_DIR))
    import static_cells  # type: ignore

    cells = static_cells.legacy(S003_PATH.read_bytes())[1]
    for r_str, cr_str, _, st, i_ge1, im, ise, o_ge1, om, ose, *_ in RATE_ROWS:
        r = int(r_str[1:])
        cr = int(cr_str[1:])
        c_inh, c_orl = {"tot": (4, 5), "ge3": (6, 7), "lt3": (8, 9)}[st]
        got_im, got_ise = [float(x) for x in str(cells[(r, c_inh)]).split("±")]
        got_om, got_ose = [float(x) for x in str(cells[(r, c_orl)]).split("±")]
        assert abs(got_im - im) < 1e-9 and abs(got_ise - ise) < 1e-9
        assert abs(got_om - om) < 1e-9 and abs(got_ose - ose) < 1e-9
        got_ige1 = int(re.match(r"^([\d,]+)", str(cells[(cr, c_inh)])).group(1).replace(",", ""))
        got_oge1 = int(re.match(r"^([\d,]+)", str(cells[(cr, c_orl)])).group(1).replace(",", ""))
        assert got_ige1 == i_ge1 and got_oge1 == o_ge1

    if XML_PATH.exists():
        root = ET.parse(XML_PATH).getroot()
        flat = " ".join("".join(root.itertext()).split())
        assert "zero-inflated negative binomial" in flat.lower()
        assert "Not estimable" in flat
        return "cross_verified_against_s003_and_xml"
    return "cross_verified_against_s003_only"


def build_s003_rows() -> list[dict]:
    out = []
    for row, _, outcome, st, i_ge1, im, ise, o_ge1, om, ose, t5_irr, t5_lo, t5_hi, t5_p, t5_ps in RATE_ROWS:
        i_meta = STRATA_META[("inh", st)]
        o_meta = STRATA_META[("orl", st)]
        i_min = i_ge1 / i_meta["py"]
        o_min = o_ge1 / o_meta["py"]
        i_pse = math.sqrt(i_ge1) / i_meta["py"]
        o_pse = math.sqrt(o_ge1) / o_meta["py"]
        ratio = im / om
        r_lo = (im - 0.005) / (om + 0.005)
        r_hi = (im + 0.005) / (om - 0.005)
        overlap = (r_lo - 0.005) <= t5_irr <= (r_hi + 0.005)
        d_se = math.sqrt((ise / im) ** 2 + (ose / om) ** 2)
        se_band_lo = math.sqrt(
            (max(0.0, ise - 0.005) / (im + 0.005)) ** 2
            + (max(0.0, ose - 0.005) / (om + 0.005)) ** 2
        )
        se_band_hi = math.sqrt(
            ((ise + 0.005) / (im - 0.005)) ** 2 + ((ose + 0.005) / (om - 0.005)) ** 2
        )
        t5_se = math.log(t5_hi / t5_lo) / (2.0 * 1.959963984540054)
        se_in = se_band_lo <= t5_se <= se_band_hi
        out.append(
            {
                "row": row,
                "outcome": outcome,
                "stratum": st,
                "inh_n": i_meta["n"],
                "inh_py": f"{i_meta['py']:.2f}",
                "inh_ge1": i_ge1,
                "inh_mean": f"{im:.2f}",
                "inh_se": f"{ise:.2f}",
                "inh_min_rate_ge1_py": f"{i_min:.4f}",
                "inh_ratio_to_min_rate": f"{im / i_min:.2f}",
                "inh_se_over_mean": f"{ise / im:.3f}",
                "inh_poisson_se": f"{i_pse:.4f}",
                "orl_n": o_meta["n"],
                "orl_py": f"{o_meta['py']:.2f}",
                "orl_ge1": o_ge1,
                "orl_mean": f"{om:.2f}",
                "orl_se": f"{ose:.2f}",
                "orl_min_rate_ge1_py": f"{o_min:.4f}",
                "orl_ratio_to_min_rate": f"{om / o_min:.2f}",
                "orl_se_over_mean": f"{ose / om:.3f}",
                "orl_poisson_se": f"{o_pse:.4f}",
                "s003_ratio_inh_orl": f"{ratio:.4f}",
                "s003_ratio_round_lo": f"{r_lo:.4f}",
                "s003_ratio_round_hi": f"{r_hi:.4f}",
                "table5_unadj_irr": f"{t5_irr:.2f}",
                "table5_ci_lo": f"{t5_lo:.2f}",
                "table5_ci_hi": f"{t5_hi:.2f}",
                "table5_p": t5_p,
                "ratio_band_overlaps_t5": "YES" if overlap else "NO",
                "delta_se_log_ratio": f"{d_se:.4f}",
                "delta_se_band_lo": f"{se_band_lo:.4f}",
                "delta_se_band_hi": f"{se_band_hi:.4f}",
                "t5_log_ci_se": f"{t5_se:.4f}",
                "t5_se_in_delta_band": "YES" if se_in else "NO",
                "table5_ps_adj_irr": t5_ps,
            }
        )
    return out


def build_hypothesis_rows() -> list[dict]:
    by_key = {(r[0], r[3]): r for r in RATE_ROWS}

    def pooled(row: str, arm: str) -> tuple[float, float, float, float]:
        tot = by_key[(row, "tot")]
        ge3 = by_key[(row, "ge3")]
        lt3 = by_key[(row, "lt3")]
        if arm == "inh":
            tm, hm, lm, hs, ls, te, he, le = tot[5], ge3[5], lt3[5], ge3[6], lt3[6], tot[4], ge3[4], lt3[4]
        else:
            tm, hm, lm, hs, ls, te, he, le = tot[8], ge3[8], lt3[8], ge3[9], lt3[9], tot[7], ge3[7], lt3[7]
        mt = STRATA_META[(arm, "tot")]
        mh = STRATA_META[(arm, "ge3")]
        ml = STRATA_META[(arm, "lt3")]
        w_n = (mh["n"] * hm + ml["n"] * lm) / mt["n"]
        w_py = (mh["py"] * hm + ml["py"] * lm) / mt["py"]
        w_ev = (he * hm + le * lm) / te
        se_pred_n = math.sqrt((mh["n"] / mt["n"]) ** 2 * hs ** 2 + (ml["n"] / mt["n"]) ** 2 * ls ** 2)
        return w_n - tm, w_py - tm, w_ev - tm, se_pred_n

    d21i_n, d21i_py, d21i_ev, se21i = pooled("R21", "inh")
    d21o_n, d21o_py, d21o_ev, se21o = pooled("R21", "orl")
    d24i_n, d24i_py, d24i_ev, se24i = pooled("R24", "inh")
    d24o_n, d24o_py, d24o_ev, se24o = pooled("R24", "orl")

    # Implied lt3 ratio if raw means pooled by PY
    def imp_lt3_py(row: str, arm: str) -> float:
        tot = by_key[(row, "tot")]
        ge3 = by_key[(row, "ge3")]
        tm, hm = (tot[5], ge3[5]) if arm == "inh" else (tot[8], ge3[8])
        mt = STRATA_META[(arm, "tot")]
        mh = STRATA_META[(arm, "ge3")]
        ml = STRATA_META[(arm, "lt3")]
        return (mt["py"] * tm - mh["py"] * hm) / ml["py"]

    r21_imp_py = imp_lt3_py("R21", "inh") / imp_lt3_py("R21", "orl")
    r24_imp_py = imp_lt3_py("R24", "inh") / imp_lt3_py("R24", "orl")

    t4_max_err = max(abs(ev / py * 1000.0 - rep) for _, _, _, py, ev, rep in TABLE4_RATES)

    # Implied log-scale correlation rho in R21 lt3 to reconcile SE=3.7637 with Table 5 SE=0.9222
    cv_i = 0.27 / 0.09
    cv_o = 0.50 / 0.22
    se_t5_21lt3 = math.log(2.60 / 0.07) / (2.0 * 1.959963984540054)
    rho_implied = (cv_i ** 2 + cv_o ** 2 - se_t5_21lt3 ** 2) / (2.0 * cv_i * cv_o)

    dur_diffs = [
        abs((he * hm + le * lm) / te - tm)
        for _, _, _, te, tm, he, hm, le, lm in DURATION_ROWS
    ]

    return [
        {
            "hypothesis_id": "H1",
            "hypothesis": "Excluded non-user stratum or subset with >=1 event",
            "test_metric": "Exact partition of n, Sum PY (Table 4), and Had>=1 counts (s003 R06/R09/R12/R17/R20/R23); rate >= 1 check",
            "observed_evidence": (
                "n sums exact: 1,198+8,785=9,983; 3,386+24,499=27,885; 4,584+33,284=37,868. "
                "PY sums exact: 748.35+3,356.47=4,104.82; 2,158.41+12,333.34=14,491.75. "
                "All 6 Had>=1 rows sum exactly (e.g., R20: 59+74=133, 174+128=302; R23: 112+111=223, 563+473=1,036). "
                "Printed R21/R24 rates (0.03-0.47) are far below 1.0."
            ),
            "verdict": "refuted",
            "limits_and_caveats": "Cannot rule out an unannounced internal SAS filter applied only to R21/R24 rate calculations without seeing code.",
        },
        {
            "hypothesis_id": "H2",
            "hypothesis": "Variable denominator weighting (patient n, person-years, or Had>=1 event count)",
            "test_metric": "Weighted mean minus printed Total for R21 and R24; implied lt3 ratio vs Table 5 unadjusted IRR",
            "observed_evidence": (
                f"R21 inh diffs (n/PY/ev): {d21i_n:+.3f}/{d21i_py:+.3f}/{d21i_ev:+.3f}; "
                f"R21 orl diffs: {d21o_n:+.3f}/{d21o_py:+.3f}/{d21o_ev:+.3f}; "
                f"R24 inh diffs: {d24i_n:+.3f}/{d24i_py:+.3f}/{d24i_ev:+.3f}; "
                f"R24 orl diffs: {d24o_n:+.3f}/{d24o_py:+.3f}/{d24o_ev:+.3f}. "
                f"Table 4 raw rates match ev/PY*1000 within {t4_max_err:.4f} (6/6 within rounding). "
                f"Implied PY-reconciled lt3 ratios: R21={r21_imp_py:.3f} (vs T5 0.44), R24={r24_imp_py:.3f} (vs T5 0.11)."
            ),
            "verdict": "refuted_as_sole_explanation",
            "limits_and_caveats": "Weighting by n or PY closely reconciles R07/R10/R13/R18 and R24 inh (PY diff -0.001), and event-count weighting reconciles R14/R25 duration within " + f"{max(dur_diffs):.2f} days, but fails R21 inh/orl and R24 orl.",
        },
        {
            "hypothesis_id": "H3",
            "hypothesis": "Stratum-specific unadjusted NB/ZINB model-predicted rates (not raw sample means)",
            "test_metric": "Methods text + s003 ratio vs Table 5 unadjusted IRR rounding band (18/18) + delta-SE vs Table 5 CI SE + SE pooling inequality",
            "observed_evidence": (
                "Methods explicitly specify NB models and ZINB models for ED visits and hospitalizations. "
                "18/18 s003 inh/orl ratios overlap Table 5 unadjusted IRRs within rounding (incl. R21 lt3: 0.409 [0.378-0.442] vs 0.44; R24 lt3: 0.097 [0.079-0.115] vs 0.11). "
                "5/6 R21/R24 delta-method log-ratio SE bands contain Table 5 log-CI SE (e.g., R24 lt3: 0.5140 in [0.4921, 0.5768]). "
                f"Largest SE departure is R21 lt3 (delta SE 3.7637 vs T5 {se_t5_21lt3:.4f}; implied shared-parameter corr rho={rho_implied:.3f}), the separate Table 5 PS-adjusted estimate is 'Not estimable'. "
                f"Pooled SE lower bounds contradict printed Total SEs: R21 inh {se21i:.3f} vs 0.00; R21 orl {se21o:.3f} vs 0.02; R24 orl {se24o:.3f} vs 0.05 (whereas R24 inh {se24i:.4f} vs 0.00)."
            ),
            "verdict": "consistent_with_model_estimation",
            "limits_and_caveats": "Without SAS code or patient-level data, cannot confirm whether printed means are count-submodel exp(Xb) vs marginal (1-pi0)*exp(Xb) predictions, nor inspect ZINB convergence diagnostics; title/labels omit model-output disclosure.",
        },
        {
            "hypothesis_id": "H4",
            "hypothesis": "Individual-level count/PY skew from very short follow-up durations",
            "test_metric": "Printed mean / min_rate (n_ge1/PY) and pooled SE(Total) lower bound",
            "observed_evidence": (
                "R21 lt3 printed means exceed n_ge1/Sum_PY by 4.08x (inh) and 21.20x (orl), and R24 lt3 orl by 8.08x, "
                "with SEs 104x-556x larger than Poisson SEs. However, if these were raw individual count/PY averages, "
                f"SE(Total) would remain >= {se21i:.3f} (R21 inh), >= {se21o:.3f} (R21 orl), and >= {se24o:.3f} (R24 orl), "
                "contradicting printed Total SEs of 0.00, 0.02, and 0.05."
            ),
            "verdict": "insufficient_alone",
            "limits_and_caveats": "Short follow-up offsets could amplify instability within a stratum-specific ZINB model, but raw individual-rate averaging cannot satisfy the observed Total SE bounds.",
        },
        {
            "hypothesis_id": "H5",
            "hypothesis": "Rounding or SE-vs-SD label confusion",
            "test_metric": "2-decimal rounding envelope (+/-0.005) and implied SD = SE*sqrt(n)",
            "observed_evidence": (
                "Participant-weighted differences are +0.052 (R21 inh), +0.148 (R21 orl), and +0.119 (R24 orl), 10x-30x wider than 0.005 rounding. "
                "If SE were actually SD, R07 inh SD=0.16 on mean 19.97 would be implausibly small, and Table 5 log-CI SEs would not match delta-method SE(log(m1/m2)) at ratio ~1.00 across 17/18 cells."
            ),
            "verdict": "insufficient_as_sole_explanation",
            "limits_and_caveats": "Rounding to 0.00 does occur on very small SEs (R21 inh tot, R24 inh tot & lt3; <=0.005).",
        },
        {
            "hypothesis_id": "H6",
            "hypothesis": "Unlabeled presentation / residual ZINB instability / potential export error",
            "test_metric": "Table title/footnote wording; R21 lt3 extreme SE/mean (300%, 227%) and delta-SE gap; published notices",
            "observed_evidence": (
                "s003.xls title says 'Descriptive statistics of HRU...' and rows say 'mean +/- SE' with no footnote disclosing NB/ZINB model estimation, "
                "no note on R21 lt3 instability (0.09 +/- 0.27, 0.22 +/- 0.50), and no disclosure linking to Table 5 'Not estimable'. "
                "Published notice check (2026-12-28): PubMed PMID 35255539 has 0 CommentsCorrections; CrossRef 10.4168/aair.2022.14.2.220 has update-to/updated-by=None; OpenAlex W4214837398 has is_retracted=False."
            ),
            "verdict": "remaining_presentation_and_estimation_limit",
            "limits_and_caveats": "An unannounced data-export or coding bug affecting R21/R24 lt3 cannot be ruled out entirely without raw patient-level data or SAS logs; no inference of intent is made.",
        },
    ]


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE, help="Directory for CSV outputs.")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    status = verify_cached_inputs()
    s003_rows = build_s003_rows()
    hyp_rows = build_hypothesis_rows()

    write_csv(args.out / "s003_audit.csv", S003_FIELDS, s003_rows)
    write_csv(args.out / "hypotheses_audit.csv", HYP_FIELDS, hyp_rows)

    overlaps = sum(1 for r in s003_rows if r["ratio_band_overlaps_t5"] == "YES")
    se_matches = sum(1 for r in s003_rows if r["t5_se_in_delta_band"] == "YES")
    print(f"Input check: {status}")
    print(f"Wrote {len(s003_rows)} rows to {args.out / 's003_audit.csv'} (T5 ratio overlap: {overlaps}/{len(s003_rows)}, SE band match: {se_matches}/{len(s003_rows)})")
    print(f"Wrote {len(hyp_rows)} rows to {args.out / 'hypotheses_audit.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
