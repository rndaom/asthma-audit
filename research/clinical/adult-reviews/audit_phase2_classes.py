#!/usr/bin/env python3
"""Self-contained Phase 2 audit and recalculation across all 11 adult/mixed-age
clinical asthma therapeutic classes (pure Python 3 stdlib, zero external/scratch deps).

Replicates and recalculates:
- Biologics: PMC3609729 (mepolizumab), PMC4314644 (omalizumab), plus imports outputs from
  audit_pmc6544936.py (dupilumab) and audit_pmc9680989.py (tezepelumab)
- LAMA add-on: PMC6831397 (tiotropium)
- ICS-formoterol/SMART/MART: PMC5718039 (mild/intermittent ICS/FABA)
- Macrolides: PMC6756741 (azithromycin)
- Bronchial thermoplasty: PMC13701635 (sham vs non-sham benchmark)
- Allergen immunotherapy: PMC11541770 (300 IR 5-grass SLIT)
- LTRA/montelukast: PMC10543051 (adult CVA)
- Magnesium sulfate: PMC10420062 (acute severe asthma adults)
- FeNO-guided therapy: PMC4771622 (adult FeNO-guided management)
- Breathing exercises / pulmonary rehab: PMC7847170 (exercise-based PR)
- Non-VitD supplements / diet: PMC11575415 (probiotics ACT)

Outputs (all repo-relative in script directory):
- screened_reviews.csv
- trial_extraction_audit.csv
- recalculated_effects.csv
"""
import csv
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import meta_calc as mc


def ci_to_var_ratio(lo, hi):
    se = (math.log(hi) - math.log(lo)) / (2.0 * 1.959963984540054)
    return se ** 2


def ci_to_var_diff(lo, hi):
    se = (hi - lo) / (2.0 * 1.959963984540054)
    return se ** 2


recalc_rows = []


def add_row(review_id, doi, cls, outcome, scenario, metric, k, model, rep_e, rep_lo, rep_hi, res, exp_scale=False, note=""):
    est = math.exp(res["est"]) if exp_scale else res["est"]
    lo = math.exp(res["ci_lo"]) if exp_scale else res["ci_lo"]
    hi = math.exp(res["ci_hi"]) if exp_scale else res["ci_hi"]
    recalc_rows.append({
        "review_id": review_id,
        "doi": doi,
        "therapeutic_class": cls,
        "outcome": outcome,
        "scenario": scenario,
        "metric": metric,
        "k": res["k"],
        "model": model,
        "reported_est": str(rep_e),
        "reported_ci_lo": str(rep_lo),
        "reported_ci_hi": str(rep_hi),
        "recalc_est": f"{est:.4f}",
        "recalc_ci_lo": f"{lo:.4f}",
        "recalc_ci_hi": f"{hi:.4f}",
        "i2_pct": f"{res.get('i2', 0.0):.1f}",
        "tau2": f"{res.get('tau2', 0.0):.5f}",
        "p_value": f"{res['p']:.4g}",
        "notes": note,
    })


# 1. PMC6831397 — LAMA add-on (Tiotropium, Medicine 2019, doi:10.1097/MD.0000000000016637)
# Digit-for-digit transcription from medi-98-e16637-g003/g005/g006.jpg (Stata random-effects SMD)
LAMA_MPEF = [
    ("Fardon 2007",      1.07,  0.48,  1.67, "ok_small"),
    ("Peters 2010",      4.78,  4.40,  5.17, "SE_as_SD_suspect"),
    ("Bateman 2011",     4.30,  3.86,  4.75, "SE_as_SD_suspect"),
    ("Timmer a 2015",    3.67,  3.20,  4.14, "SE_as_SD+shared_plc"),
    ("Timmer b 2015",    3.50,  3.04,  3.96, "SE_as_SD+shared_plc"),
    ("Paggiaro a 2015",  6.54,  5.98,  7.10, "SE_as_SD+shared_plc"),
    ("Paggiaro b 2015",  6.72,  6.14,  7.29, "SE_as_SD+shared_plc"),
    ("Kerstjens a 2015",-0.15, -0.27, -0.03, "sign_discrepancy_vs_MezzoTinA"),
    ("Kerstjens b 2015", 0.19,  0.07,  0.31, "true_SD_scale"),
    ("Hamelmann 2017a",  3.55,  3.16,  3.94, "SE_as_SD+adolescent"),
    ("Hamelmann 2017b",  2.12,  1.82,  2.43, "SE_as_SD+adolescent"),
]
LAMA_PFEV = [
    ("Kerstipens 2011", -1.41, -1.71, -1.10, "sign_flip_vs_primary_+139_170mL"),
    ("Timmer a 2015",    2.91,  2.50,  3.32, "SE_as_SD+shared_plc"),
    ("Timmer b 2015",    2.93,  2.52,  3.35, "SE_as_SD+shared_plc"),
    ("Paggiaro a 2015",  4.92,  4.48,  5.37, "SE_as_SD_vs_+128mL"),
    ("Paggiaro b 2015",  6.12,  5.58,  6.65, "SE_as_SD_vs_+159mL"),
    ("Kerstjens a 2015",-0.56, -0.69, -0.44, "sign_flip_vs_primary_+185_223mL"),
    ("Kerstjens b 2015", 1.38,  1.25,  1.52, "elevated_SMD"),
    ("Szefler a 2016",   5.45,  4.93,  5.98, "SE_as_SD+pediatric"),
    ("Szefler b 2016",   1.40,  1.13,  1.67, "pediatric"),
    ("Hamelmann a 2016", 2.99,  2.64,  3.34, "SE_as_SD+adolescent"),
    ("Hamelmann b 2016", 3.36,  2.99,  3.74, "SE_as_SD+adolescent"),
]
LAMA_TFEV = [
    ("Kerstipens 2011", -1.17, -1.47, -0.88, "sign_flip_vs_primary_+86_113mL"),
    ("Timmer a 2015",    0.48,  0.19,  0.77, "normal_scale"),
    ("Timmer b 2015",    0.00, -0.29,  0.29, "normal_scale"),
    ("Paggiaro a 2015",  4.60,  4.18,  5.03, "SE_as_SD"),
    ("Paggiaro b 2015",  4.23,  3.83,  4.63, "SE_as_SD"),
    ("Kerstjens a 2015", 1.52,  1.39,  1.66, "elevated_SMD"),
    ("Kerstjens b 2015", 3.14,  2.96,  3.32, "SE_as_SD"),
    ("Hamelmann a 2016", 2.08,  1.79,  2.38, "SE_as_SD+adolescent"),
    ("Hamelmann b 2016", 2.25,  1.94,  2.56, "SE_as_SD+adolescent"),
]

for outcome, data, rep_e, rep_lo, rep_hi in [
    ("Fig 2: Morning PEF", LAMA_MPEF, "3.29", "2.03", "4.55"),
    ("Fig 4: Peak FEV1",   LAMA_PFEV, "2.67", "1.47", "3.88"),
    ("Fig 5: Trough FEV1", LAMA_TFEV, "1.90", "0.87", "2.92"),
]:
    yi = [r[1] for r in data]
    vi = [ci_to_var_diff(r[2], r[3]) for r in data]
    for m in ("DL", "REML"):
        res = mc.pool_iv(yi, vi, m)
        add_row("PMC6831397", "10.1097/MD.0000000000016637", "LAMA_add-on", outcome,
                "As printed (mixed SE/SD, sign flips, multi-arm duplicates)", "SMD", len(data), m,
                rep_e, rep_lo, rep_hi, res,
                note="Kerstjens 2011 JACI primary +139/+170mL peak & +86/+113mL trough; Kerstjens 2015 +185/+223mL; Paggiaro 2016 +128/+159mL.")
    # Sensitivity excluding sign-flipped and |SMD|>2.0 rows
    clean_sub = [r for r in data if r[1] > 0 and r[1] < 2.0]
    if clean_sub:
        yi_c = [r[1] for r in clean_sub]
        vi_c = [ci_to_var_diff(r[2], r[3]) for r in clean_sub]
        res_c = mc.pool_iv(yi_c, vi_c, "REML")
        add_row("PMC6831397", "10.1097/MD.0000000000016637", "LAMA_add-on", outcome,
                f"Sensitivity: positive rows with SMD<2.0 only (k={len(clean_sub)})", "SMD", len(clean_sub), "REML",
                rep_e, rep_lo, rep_hi, res_c,
                note="Demonstrates severe distortion from SE-as-SD rows and negative sign-flipped rows.")


# 2. PMC5718039 — ICS-formoterol/SMART/MART (Respir Res 2017, doi:10.1186/s12931-017-0687-6)
SMART_MODSEV_FABA = [(0.35, 0.01, 8.32), (0.23, 0.10, 0.55), (0.93, 0.36, 2.39), (0.72, 0.53, 1.10)]
SMART_MODSEV_ICS  = [(0.58, 0.21, 1.57), (3.67, 1.05, 12.78), (1.27, 0.78, 2.07), (1.46, 1.05, 2.03)]
# Table 3 adult-only vs all
yi, vi = zip(*[(math.log(e), ci_to_var_ratio(lo, hi)) for e, lo, hi in SMART_MODSEV_FABA])
for m_smart in ("FE", "DL"):
    add_row("PMC5718039", "10.1186/s12931-017-0687-6", "ICS-formoterol_SMART_MART",
            "Fig 2a: Mod-sev exac (ICS/FABA vs FABA)", f"As printed (k=4, incl. pediatric Martinez & preschool Papi 2009, {m_smart})", "RR", 4, m_smart,
            "0.56", "0.40", "0.78", mc.pool_iv(list(yi), list(vi), m_smart), exp_scale=True,
            note="Printed 0.56 [0.40, 0.78] is fixed-effect; under DL random-effects (I2=54.9%), 95% CI [0.28, 1.06] crosses 1.0. Adult-only Table 3: 6/167 vs 26/165, RR 0.24 [0.10, 0.54].")
yi_a, vi_a = mc.binary_rr_inputs([(6, 167, 26, 165)])
add_row("PMC5718039", "10.1186/s12931-017-0687-6", "ICS-formoterol_SMART_MART",
        "Fig 2a: Mod-sev exac (ICS/FABA vs FABA)", "Adult-only Table 3 (Haahtela 2006 + Papi 2007 pooled counts)", "RR", 2, "FE-IV",
        "0.24", "0.10", "0.54", mc.pool_iv(yi_a, vi_a, "FE"), exp_scale=True,
        note="Table 5 also prints FEV1% SMD 0.415 [-0.102, 0.933] with P=0.001 (CI crosses zero; likely Q-test p-value).")
yi2, vi2 = zip(*[(math.log(e), ci_to_var_ratio(lo, hi)) for e, lo, hi in SMART_MODSEV_ICS])
for m_smart in ("FE", "DL"):
    add_row("PMC5718039", "10.1186/s12931-017-0687-6", "ICS-formoterol_SMART_MART",
            "Fig 2b: Mod-sev exac (ICS/FABA vs ICS)", f"As printed (k=4, Fitzpatrick 2016 age 3.3y = 59% wt, {m_smart})", "RR", 4, m_smart,
            "1.39", "1.08", "1.79", mc.pool_iv(list(yi2), list(vi2), m_smart), exp_scale=True,
            note="Printed 1.39 [1.08, 1.79] is fixed-effect; under DL random-effects (I2=44.7%), 95% CI [0.88, 2.05] crosses 1.0. Pre-SYGMA/Novel START review.")


# 3. PMC6756741 — Macrolides / Azithromycin (Medicine 2019, doi:10.1097/MD.0000000000017190)
AZITH_FEV1_ALL = [
    (0.87, 0.12, 20,  0.84, 0.08, 20),   # He 2009 (L)
    (-0.02, 0.47, 39, -0.08, 0.23, 38),  # Cameron 2013 (L)
    (-0.02, 10.06, 55, -0.90, 11.76, 54),# Brusselle 2013 (% pred mixed into L!)
    (0.41, 0.30, 29,  0.26, 0.26, 29),   # Wang 2014 (L)
    (0.41, 0.50, 40,  0.13, 0.48, 40),   # Han 2015 (L)
]
yi, vi = mc.md_inputs(AZITH_FEV1_ALL)
add_row("PMC6756741", "10.1097/MD.0000000000017190", "Macrolides",
        "Fig 4: FEV1 (L)", "As printed (k=5, incl. Brusselle 2013 in % pred)", "MD (L)", 5, "FE",
        "0.06", "0.01", "0.12", mc.pool_iv(yi, vi, "FE"),
        note="Brusselle 2013 SD 10.06/11.76 is % pred, giving 0.0% weight; He 2009 (n=20/20) carries 70.1% weight.")
yi_n, vi_n = mc.md_inputs([r for i, r in enumerate(AZITH_FEV1_ALL) if i != 2])
add_row("PMC6756741", "10.1097/MD.0000000000017190", "Macrolides",
        "Fig 4: FEV1 (L)", "Excl. unit-mismatched Brusselle 2013 (k=4, REML)", "MD (L)", 4, "REML",
        "0.06", "0.01", "0.12", mc.pool_iv(yi_n, vi_n, "REML"),
        note="Under REML, 95% CI widens to [0.004, 0.198] L when small He 2009 no longer dominates 70.1%.")
yi_ex, vi_ex = mc.md_inputs([(0.75, 0.87, 55, 0.81, 0.90, 54), (1.07, 1.63, 213, 1.86, 2.35, 207)])
add_row("PMC6756741", "10.1097/MD.0000000000017190", "Macrolides",
        "Fig 3: Asthma exacerbations", "As printed (k=2: Brusselle 2013 + Gibson 2017)", "MD (events)", 2, "DL",
        "-0.42", "-1.13", "0.30", mc.pool_iv(yi_ex, vi_ex, "DL"),
        note="Exact replication; skewed count means pooled with raw MD (Gibson 2017 mean 1.07, SD 1.63).")


# 4. PMC13701635 — Bronchial thermoplasty (Adv Respir Med 2026, doi:10.3390/arm94050077) — clean benchmark
BT_AQLQ_NONSHAM = [(1.30, 1.00, 49, 0.60, 1.10, 46), (0.79, 1.48, 18, -0.01, 1.21, 20), (1.19, 0.92, 13, 0.24, 0.78, 10), (1.53, 0.79, 15, 0.42, 0.82, 17)]
BT_AQLQ_SHAM = [(1.35, 1.10, 190, 1.16, 1.23, 98)]
yi_ns, vi_ns = mc.md_inputs(BT_AQLQ_NONSHAM)
yi_s, vi_s = mc.md_inputs(BT_AQLQ_SHAM)
add_row("PMC13701635", "10.3390/arm94050077", "Bronchial_thermoplasty",
        "Fig 2A: AQLQ (non-sham RCTs)", "As printed (k=4, open-label)", "MD", 4, "DL",
        "0.86", "0.57", "1.15", mc.pool_iv(yi_ns, vi_ns, "DL"),
        note="Exact replication; properly stratified from sham-controlled Castro 2010.")
add_row("PMC13701635", "10.3390/arm94050077", "Bronchial_thermoplasty",
        "Fig 2A: AQLQ (sham-controlled AIR2)", "As printed (k=1, Castro 2010)", "MD", 1, "FE",
        "0.19", "-0.10", "0.48", mc.pool_iv(yi_s, vi_s, "FE"),
        note="Consistent; sham control attenuates effect vs open-label trials.")
BT_HOSP_TX = [(16, 190, 2, 98), (4, 55, 2, 54), (4, 15, 0, 17)]
yi_h, vi_h = mc.binary_rr_inputs(BT_HOSP_TX)
add_row("PMC13701635", "10.3390/arm94050077", "Bronchial_thermoplasty",
        "Fig 4A: Treatment-period hospitalization", "As printed (k=3 RCTs)", "RR", 3, "DL",
        "3.50", "1.26", "9.68", mc.pool_iv(yi_h, vi_h, "DL"), exp_scale=True,
        note="Consistent; 0.5 cc matches RevMan for Pavord 2007 (4/15 vs 0/17).")


# 5. PMC11541770 — Allergen immunotherapy (WAO J 2024, doi:10.1016/j.waojou.2024.100985)
AIT_SS = [
    (3.58, 2.98, 136, 4.93, 3.23, 148),  # Didier 2007 (field)
    (3.25, 2.86, 131, 4.51, 2.93, 135),  # Wahn 2009 (field)
    (4.85, 1.97, 45,  6.87, 3.11, 44),   # Horak 2009 (chamber!)
    (3.73, 3.16, 208, 4.65, 3.82, 228),  # Cox 2012 (field)
    (3.84, 3.42, 188, 4.31, 3.44, 205),  # Didier 2015 (field)
]
yi_ait, vi_ait = mc.smd_hedges_inputs(AIT_SS)
add_row("PMC11541770", "10.1016/j.waojou.2024.100985", "Allergen_immunotherapy",
        "Fig 2A: Symptom score (SMD)", "As printed (k=5, incl. chamber Horak 2009)", "SMD (Hedges g)", 5, "DL",
        "-0.36", "-0.52", "-0.19", mc.pool_iv(yi_ait, vi_ait, "DL"),
        note="Exact replication; 2026 letter (doi:10.1016/j.waojou.2026.101347) critiques pooling chamber Horak 2009 with field trials.")
yi_ait_f, vi_ait_f = mc.smd_hedges_inputs([r for i, r in enumerate(AIT_SS) if i != 2])
add_row("PMC11541770", "10.1016/j.waojou.2024.100985", "Allergen_immunotherapy",
        "Fig 2A: Symptom score (SMD)", "Field trials only (excl. chamber Horak 2009, k=4)", "SMD (Hedges g)", 4, "DL",
        "-0.30", "NA", "NA", mc.pool_iv(yi_ait_f, vi_ait_f, "DL"),
        note="Sensitivity confirms chamber study inflates magnitude slightly and raises I2 from 41.9% to 58.7%.")
AIT_MD = [AIT_SS[0], AIT_SS[2], AIT_SS[1], AIT_SS[3]]
yi_am, vi_am = mc.md_inputs(AIT_MD)
add_row("PMC11541770", "10.1016/j.waojou.2024.100985", "Allergen_immunotherapy",
        "Fig 2B: Symptom score (MD)", "As printed (k=4, incl. Horak 2009)", "MD", 4, "DL",
        "-1.26", "-1.64", "-0.89", mc.pool_iv(yi_am, vi_am, "DL"))
yi_amf, vi_amf = mc.md_inputs([AIT_SS[0], AIT_SS[1], AIT_SS[3]])
add_row("PMC11541770", "10.1016/j.waojou.2024.100985", "Allergen_immunotherapy",
        "Fig 2B: Symptom score (MD)", "Field trials only (excl. Horak 2009, k=3)", "MD", 3, "DL",
        "-1.16", "NA", "NA", mc.pool_iv(yi_amf, vi_amf, "DL"),
        note="Matches authors' 2026 response PMC13045575 reporting MD shift -1.26 -> -1.16.")


# 6. PMC10543051 — LTRA/montelukast (Clin Respir J 2023, doi:10.1111/crj.13629, adult CVA)
LTRA_FEV1 = [
    (2.65, 0.60, 34, 2.15, 0.55, 34),  # Gao 2022
    (1.37, 0.04, 52, 1.19, 0.06, 52),  # Guo 2019 — outlier SMD=3.50!
    (3.22, 0.49, 49, 2.81, 0.51, 48),  # Liu 2014
    (2.40, 0.30, 48, 2.20, 0.40, 48),  # Wang 2016
    (2.90, 0.50, 36, 2.30, 0.50, 39),  # Ye 2018
    (2.62, 0.61, 53, 2.19, 0.58, 53),  # Ye 2019
    (2.55, 0.56, 30, 2.22, 0.58, 30),  # Zhou 2021
]
yi_l, vi_l = mc.smd_hedges_inputs(LTRA_FEV1)
add_row("PMC10543051", "10.1111/crj.13629", "LTRA_montelukast",
        "Fig 3D: FEV1 (SMD)", "As printed (k=7, incl. outlier Guo 2019 SD=0.04/0.06)", "SMD (Hedges g)", 7, "DL",
        "1.15", "0.53", "1.77", mc.pool_iv(yi_l, vi_l, "DL"),
        note="Guo 2019 (SMD=3.50, mean 1.37 +/- 0.04) is an order of magnitude smaller SD than all 6 other trials (0.30-0.61); likely SE-as-SD.")
yi_lo, vi_lo = mc.smd_hedges_inputs([r for i, r in enumerate(LTRA_FEV1) if i != 1])
add_row("PMC10543051", "10.1111/crj.13629", "LTRA_montelukast",
        "Fig 3D: FEV1 (SMD)", "Leave-one-out: excl. outlier Guo 2019 (k=6)", "SMD (Hedges g)", 6, "DL",
        "1.15", "0.53", "1.77", mc.pool_iv(yi_lo, vi_lo, "DL"),
        note="Removing Guo 2019 collapses I2 from 92.1% to 0.0% and lowers SMD from 1.15 to 0.77 [0.59, 0.95].")
add_row("PMC10543051", "10.1111/crj.13629", "LTRA_montelukast",
        "Fig 3D: FEV1 (SMD)", "Leave-one-out: excl. outlier Guo 2019 (k=6, REML)", "SMD (Hedges g)", 6, "REML",
        "1.15", "0.53", "1.77", mc.pool_iv(yi_lo, vi_lo, "REML"))


# 7. PMC10420062 — Magnesium sulfate (Front Allergy 2023, doi:10.3389/falgy.2023.1211949) — clean benchmark
MG_PEF = [
    (211.0, 104.0, 18, 252.0, 108.0, 24),   # Porter 2001
    (272.0, 144.0, 122, 236.0, 123.0, 126), # Silverman 2002
    (288.0, 111.0, 394, 279.0, 106.0, 358), # Goodacre 2014 (3Mg)
    (263.0, 122.0, 58, 278.0, 104.0, 62),   # Green 1992
]
yi_m, vi_m = mc.md_inputs(MG_PEF)
add_row("PMC10420062", "10.3389/falgy.2023.1211949", "Magnesium_sulfate",
        "Fig 2: PEF (L/min)", "As printed (k=4, FE)", "MD (L/min)", 4, "FE",
        "8.62", "-4.40", "21.64", mc.pool_iv(yi_m, vi_m, "FE"),
        note="Clean exact replication benchmark.")
add_row("PMC10420062", "10.3389/falgy.2023.1211949", "Magnesium_sulfate",
        "Fig 2: PEF (L/min)", "As printed (k=4, DL)", "MD (L/min)", 4, "DL",
        "5.49", "-18.67", "29.65", mc.pool_iv(yi_m, vi_m, "DL"),
        note="Clean exact replication benchmark; matches printed tau2=296.83 and I2=51%.")


# 8. PMC4771622 — FeNO-guided management in adults (ERJ 2016, doi:10.1183/13993003.01882-2015)
FENO_EXAC = [
    (-0.09097178, 0.45116134), # Calhoun
    (-0.41726314, 0.04767710), # Honkoop
    (-0.24116206, 0.09178990), # Shaw
    ( 0.25762178, 0.22857143), # Syk
]
add_row("PMC4771622", "10.1183/13993003.01882-2015", "FeNO_guided",
        "Fig 1a: Exacerbations (all)", "As printed (k=4, DL)", "Rate Ratio", 4, "DL",
        "0.80", "0.63", "1.02", mc.pool_iv([x[0] for x in FENO_EXAC], [x[1]**2 for x in FENO_EXAC], "DL"),
        exp_scale=True, note="Clean exact replication benchmark.")
FENO_ICS = [
    (1.617, 1.000, 115, 1.610, 1.000, 114),        # Calhoun (SD=1.000 placeholder?)
    (557.0, 835.7726, 58, 895.0, 836.7725, 60),    # Shaw
    (370.0, 360.3138, 48, 641.0, 356.0468, 48),    # Smith
    (586.0, 4234.6301, 87, 540.0, 2799.6682, 78),  # Syk (SD = 7.2x mean!)
]
yi_f, vi_f = mc.smd_hedges_inputs(FENO_ICS)
add_row("PMC4771622", "10.1183/13993003.01882-2015", "FeNO_guided",
        "Fig 1d: Final ICS dose (SMD)", "As printed (k=4, incl. Calhoun SD=1.0 & Syk SD=4234.6)", "SMD (Hedges g)", 4, "DL",
        "-0.24", "-0.56", "0.07", mc.pool_iv(yi_f, vi_f, "DL"),
        note="Calhoun SD=1.000 and Syk SD=4234.6/2799.7 (~7.2x mean 586) inflate variance and pull SMD toward zero.")
yi_fs, vi_fs = mc.smd_hedges_inputs([FENO_ICS[1], FENO_ICS[2]])
add_row("PMC4771622", "10.1183/13993003.01882-2015", "FeNO_guided",
        "Fig 1d: Final ICS dose (SMD)", "Sensitivity: Shaw + Smith only (k=2)", "SMD (Hedges g)", 2, "DL",
        "-0.24", "-0.56", "0.07", mc.pool_iv(yi_fs, vi_fs, "DL"),
        note="Excluding Syk & Calhoun yields larger negative SMD favoring FeNO-guided ICS reduction.")


# 9. PMC7847170 — Exercise-based pulmonary rehab (Respir Res 2021, doi:10.1186/s12931-021-01627-w)
REHAB_AQLQ = [
    (0.4, 1.5, 12, 0.1, 1.5, 13),  # Coelho 2018
    (0.7, 2.4, 22, 0.3, 1.1, 21),  # Franca-Pinto 2015
    (0.4, 6.4, 38, 0.1, 1.6, 30),  # Refaat 2015 — SD=6.4 exceeds 1-7 change-score bound 6.0!
    (1.0, 0.8, 29, 0.6, 0.9, 33),  # Toennesen 2018
]
yi_r, vi_r = mc.md_inputs(REHAB_AQLQ)
add_row("PMC7847170", "10.1186/s12931-021-01627-w", "Breathing_exercises_rehab",
        "Fig 2: AQLQ overall QOL (MD)", "As printed (k=4, incl. Refaat 2015 SD=6.4)", "MD", 4, "FE",
        "0.39", "0.02", "0.76", mc.pool_iv(yi_r, vi_r, "FE"),
        note="Refaat 2015 SD=6.4 exceeds mathematical max for change score on 1-7 AQLQ scale (6.0), also Activity SD=3.5 / Env SD=4.9.")
yi_ro, vi_ro = mc.md_inputs([r for i, r in enumerate(REHAB_AQLQ) if i != 2])
add_row("PMC7847170", "10.1186/s12931-021-01627-w", "Breathing_exercises_rehab",
        "Fig 2: AQLQ overall QOL (MD)", "Leave-one-out: excl. Refaat 2015 (k=3)", "MD", 3, "FE",
        "0.39", "0.02", "0.76", mc.pool_iv(yi_ro, vi_ro, "FE"),
        note="Minimal impact on pooled MD (3.0% weight) because huge SD down-weights Refaat 2015.")


# 10. PMC11575415 — Probiotics (Allergy Asthma Clin Immunol 2024, doi:10.1186/s13223-024-00922-7)
PROB_ACT = [
    (19.50, 0.60, 4,  17.00, 1.70, 4),   # Li 2022 (n=4 vs 4! 48.4% FE weight!)
    (23.13, 1.86, 29, 20.81, 4.09, 26),  # Liu 2021 (n=29 vs 26, 51.6% FE weight)
]
yi_p, vi_p = mc.md_inputs(PROB_ACT)
add_row("PMC11575415", "10.1186/s13223-024-00922-7", "Non_VitD_supplements_diet",
        "Fig 2: ACT score (MD)", "As printed (k=2, FE normal z)", "MD", 2, "FE",
        "2.41", "1.18", "3.64", mc.pool_iv(yi_p, vi_p, "FE"),
        note="Tiny pilot Li 2022 (n=4 vs 4, SD=0.6) carries 48.4% FE weight — nearly equal to Liu 2021 (n=29 vs 26).")
add_row("PMC11575415", "10.1186/s13223-024-00922-7", "Non_VitD_supplements_diet",
        "Fig 2: ACT score (MD)", "Sensitivity: Liu 2021 alone (excl. n=4 pilot Li 2022)", "MD", 1, "FE",
        "2.41", "1.18", "3.64", mc.pool_iv([yi_p[1]], [vi_p[1]], "FE"),
        note="Liu 2021 alone remains positive (MD 2.32 [0.61, 4.03]) with wider CI.")


# 11. PMC4314644 — Omalizumab long-term (Sci Rep 2015, doi:10.1038/srep08191) — benchmark
OMA_EXAC = [
    (61, 254, 93, 229),  # Buhl 2002
    (63, 208, 108, 211), # Busse 2011
    (78, 245, 92, 215),  # Lanier 2003
    (17, 421, 19, 207),  # Lanier 2009 (pediatric)
    (45, 115, 32, 49),   # Niven 2008
]
yi_o, vi_o = mc.binary_rr_inputs(OMA_EXAC)
add_row("PMC4314644", "10.1038/srep08191", "Biologics",
        "Fig 2: Exacerbations", "As printed (k=5, DL)", "RR", 5, "DL",
        "0.63", "0.55", "0.71", mc.pool_iv(yi_o, vi_o, "DL"), exp_scale=True,
        note="Clean exact replication; Corrigendum PMID 26272505 checked.")
yi_oa, vi_oa = mc.binary_rr_inputs([r for i, r in enumerate(OMA_EXAC) if i != 3])
add_row("PMC4314644", "10.1038/srep08191", "Biologics",
        "Fig 2: Exacerbations", "Adult/adolescent only (excl. pediatric Lanier 2009, k=4)", "RR", 4, "DL",
        "0.63", "0.55", "0.71", mc.pool_iv(yi_oa, vi_oa, "DL"), exp_scale=True)


# 12. PMC3609729 — Mepolizumab (PLoS ONE 2013, doi:10.1371/journal.pone.0059872) — benchmark
MEPO_EXAC = [
    (11, 116, 20, 126),  # Flood-Page 2007
    (20, 29,  27, 32),   # Haldar 2009
    (0,  9,   2,  11),   # Nair 2009
    (60, 156, 124, 155), # Pavord 2012 (DREAM)
]
yi_me, vi_me = mc.binary_or_inputs(MEPO_EXAC)
add_row("PMC3609729", "10.1371/journal.pone.0059872", "Biologics",
        "Fig 8: Exacerbations", "As printed (k=4, DL)", "OR", 4, "DL",
        "0.30", "0.13", "0.67", mc.pool_iv(yi_me, vi_me, "DL"), exp_scale=True,
        note="Clean exact replication; note Fig 4 FEV1 has swapped Favours axis labels.")
MEPO_FEV = [
    (0.05, 0.45, 11, -0.05, 0.41, 13),
    (0.14, 0.68, 112, 0.13, 0.62, 119),
    (0.10, 0.95, 9,  0.10, 0.90, 10),
    (0.115, 0.462, 156, 0.06, 0.473, 155),
]
yi_mf, vi_mf = mc.md_inputs(MEPO_FEV)
add_row("PMC3609729", "10.1371/journal.pone.0059872", "Biologics",
        "Fig 4: FEV1 (L)", "As printed (k=4, DL)", "MD (L)", 4, "DL",
        "0.05", "-0.04", "0.13", mc.pool_iv(yi_mf, vi_mf, "DL"),
        note="Exact replication; x-axis labels swapped (Favours mepolizumab on left <0 for positive FEV1).")


# Append Phase 1 (PMC11999425), PMC6544936, and PMC9680989 rows into unified recalculated_effects.csv
for fname, cls_name in [
    ("phase1_recalc_pmc11999425.csv", "Flagged_trial_downstream"),
    ("recalc_pmc6544936.csv", "Biologics"),
    ("recalc_pmc9680989.csv", "Biologics"),
]:
    fpath = HERE / fname
    if fpath.exists():
        with open(fpath, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                recalc_rows.append({
                    "review_id": r.get("review_id", ""),
                    "doi": r.get("doi", "10.1186/s12931-019-1065-3" if "6544936" in fname else ""),
                    "therapeutic_class": cls_name,
                    "outcome": r.get("outcome", ""),
                    "scenario": r.get("scenario", ""),
                    "metric": r.get("metric", ""),
                    "k": r.get("k", ""),
                    "model": r.get("model", ""),
                    "reported_est": r.get("reported_est", ""),
                    "reported_ci_lo": r.get("reported_ci_lo", ""),
                    "reported_ci_hi": r.get("reported_ci_hi", ""),
                    "recalc_est": r.get("recalc_est", ""),
                    "recalc_ci_lo": r.get("recalc_ci_lo", ""),
                    "recalc_ci_hi": r.get("recalc_ci_hi", ""),
                    "i2_pct": r.get("i2_pct", ""),
                    "tau2": r.get("tau2", ""),
                    "p_value": r.get("p_value", ""),
                    "notes": r.get("notes", ""),
                })

with open(HERE / "recalculated_effects.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(recalc_rows[0].keys()))
    w.writeheader()
    w.writerows(recalc_rows)


# Write unified trial_extraction_audit.csv
TRIAL_AUDIT = [
    ("PMC11999425", "Guven 2014", "PMID 25003729 / doi:10.12932/AP0360.32.2.2013", "Table 1 row [22]", "N=47, OSA 74.5%", "Retracted 2015 (PMID 26708400) for missing consent in 1 patient", "Included post-retraction; editors stated validity unaffected (ethics/retraction-status sensitivity)", "confirmed_ethics_sensitivity"),
    ("PMC11999425", "Dixit 2020", "doi:10.4103/jacp.jacp_8_19", "Table 1 row [29]", "N=53, OSA 84.21% (largest row in Table 1)", "Primary abstract: 84.21% uncontrolled, 35% partial, 7.14% well-controlled; unique N=53 partition 24/53=45.28%", "Subgroup rate extracted as overall prevalence (+38.93 pp); largest extraction in Table 1 (ahead of Guven 2014 at 74.5%)", "confirmed_extraction_discrepancy"),
    ("PMC11999425", "Tsou 2021", "PMC11999425 Ref [31]", "Table 1 row [31]", "N=564,467, age 6.89+/-0.02, 0.75%", "Pediatric admin cohort", "Mixed with adult PSG clinic studies (I2=99.92%)", "confirmed_population_mixing"),
    ("PMC6544936", "Castro 2018 g1 (QUEST)", "NCT02414854 / PMID 29782217", "Fig 3 FEV1", "SD=0.02 L (n=631/317)", "CT.gov NCT02414854 OM 1 W12 ITT SD: 0.45 L (200mg), 0.36 L (plc)", "SE entered as SD (18.0x-22.5x too small; SMD 6.99 vs ~0.31)", "confirmed_se_as_sd"),
    ("PMC6544936", "Castro 2018 g2 (QUEST)", "NCT02414854 / PMID 29782217", "Fig 3 FEV1", "SD=0.02 L (n=633/321)", "CT.gov NCT02414854 OM 1 W12 ITT SD: 0.43 L (300mg), 0.39 L (plc)", "SE entered as SD (19.5x-21.5x too small; SMD 6.49 vs ~0.31)", "confirmed_se_as_sd"),
    ("PMC6544936", "Castro 2018 g1/g2 (QUEST)", "NCT02414854 / PMID 29782217", "Fig 8 AQLQ", "SD=0.04/0.06", "CT.gov NCT02414854 SD=0.97-1.17", "SE entered as SD (~22x too small; SMD 6.08/5.45 vs ~0.22)", "confirmed_se_as_sd"),
    ("PMC6544936", "Castro/Wenzel (all 4 rows)", "NCT02414854 / NCT01854047 / NCT01312961", "Fig 4 ACQ-5", "Labels swapped across all 4 rows; SD=0.04-0.16", "CT.gov NCT02414854 ACQ-5 SD=0.85-1.14; n=52 is Wenzel 2013; n=537 is Wenzel 2016", "Complete 4-row label swap + SE entered as SD", "confirmed_label_swap_and_se_as_sd"),
    ("PMC6544936", "Wenzel 2013 & 2016", "PMID 23688323 / PMID 27130691", "Fig 5 FeNO", "Wenzel SD=11.2/10.8 and 10.25/5.39 vs Castro SD=47.8-62.1", "Possible mixing of SD and SE", "Wenzel SMD -5.75/-3.15 vs Castro -0.64/-0.45", "possible_mixed_sd_se"),
    ("PMC6544936", "Castro/Wenzel (all 4 rows)", "NCT02414854", "Figs 6 & 7 AM/PM symptom", "SD=0.03-0.10", "CT.gov NCT02414854 AM SD=0.43-0.84, PM SD=0.45-0.84", "SE entered as SD (~15x too small; SMD -5.09/-4.92)", "confirmed_se_as_sd"),
    ("PMC6544936", "Weinstein 2018 g1/g2", "doi:10.1016/j.jaci.2017.11.051", "Figs 3, 9, 10", "Included alongside Wenzel 2016", "Post-hoc PAR subgroup of NCT01854047 (Wenzel 2016)", "Duplicate cohort double-counted in 3 figures", "confirmed_duplicate_cohort"),
    ("PMC6544936", "Wenzel 2016 g1-g4", "NCT01854047 / PMID 27130691", "Fig 9 Exacerbations", "4 dose rows entered independently (29.6% wt); printed x=-0.52/-0.33/-0.18/-0.53", "CT.gov OM 5 ITT: log10(rate1/rate0)=-0.5230/-0.3347/-0.1754/-0.5295; shared plc n=158", "log10 entered as ln + quadruple-counted shared placebo + unreconciled SE + ARR labeled RR", "confirmed_log10_as_ln_and_shared_control"),
    ("PMC6544936", "Castro 2018 g1/g2 & Rabe 2018", "NCT02414854 OM 0 / NCT02528214 OM 7", "Fig 9 Exacerbations", "Printed x=-0.28/-0.27/-0.39 (exp->0.76/0.76/0.68); SE=0.08/0.08/0.14", "log10(RR)=-0.2811/-0.2674/-0.3911 vs ln(RR)=-0.6482/-0.6162/-0.9004; SE_l10=0.052/0.051/0.097 vs SE_ln=0.120/0.117/0.223", "log10(RR) entered in RevMan ln(RR) field (7/7 match within +/-0.005), attenuating true RRs 0.52/0.54/0.41 to 0.76/0.76/0.68; SE unreconciled", "confirmed_log10_as_ln"),
    ("PMC9680989", "Menzies-Gow 2021 (NAVIGATOR)", "NCT03347279 / PMID 33979488", "Fig 3 FEV1", "Entered at W4, W12, W24, W52 (90.40% wt)", "Repeated measures of same patients", "Quadruple-counted longitudinal timepoints in FE overall", "confirmed_repeated_measures_double_count"),
    ("PMC9680989", "Corren 2021a/b + Emson 2021", "NCT02054130 (PATHWAY)", "Fig 4 Exacerbations", "7 of 8 rows from PATHWAY (94.94% wt)", "Corren 2021b (PMID 34358701) & Emson 2021 are post-hoc PATHWAY analyses", "Single trial repeated 7 times (dose arms + overall + post-hoc)", "confirmed_duplicate_cohort"),
    ("PMC9680989", "NCT03406079 (SOURCE)", "PMC9680989 Fig 3", "Fig 3 FEV1", "Labeled '(18)'", "Reference 18 in XML is Page et al. 2021 PRISMA 2020", "Reference numbering mismatch", "confirmed_ref_mismatch"),
    ("PMC6831397", "Kerstipens 2011 [sic]", "doi:10.1016/j.jaci.2011.04.046", "Figs 4 & 5", "Peak SMD=-1.41 [-1.71,-1.10]; Trough SMD=-1.17 [-1.47,-0.88]", "Primary JACI 2011: peak +139/+170mL, trough +86/+113mL (p<0.0001)", "Opposite-sign extraction discrepancy (direction inverted)", "confirmed_sign_flip"),
    ("PMC6831397", "Kerstjens a 2015", "Lancet Respir Med 2015 (MezzoTinA)", "Figs 2 & 4", "mPEF SMD=-0.15; Peak FEV1 SMD=-0.56", "Primary MezzoTinA: peak FEV1 +185/+223mL vs placebo (p<0.0001)", "Opposite-sign extraction discrepancy", "confirmed_sign_flip"),
    ("PMC6831397", "Paggiaro a/b 2015 [2016]", "JACI Pract 2016;4:104-13", "Figs 2, 4, 5", "mPEF SMD=6.54/6.72; Peak=4.92/6.12; Trough=4.60/4.23", "Primary peak FEV1 +128/+159mL vs placebo", "SE-scale inflation (~15x) + multi-dose shared placebo", "confirmed_se_as_sd_suspect"),
    ("PMC6831397", "Peters/Bateman/Timmer/Szefler/Hamelmann", "PMC6831397 Refs 11,12,14,18-20", "Figs 2, 4, 5", "SMD +2.08 to +5.45; I2=99.3-99.6%", "Normal bronchodilator SMD ~0.2-0.5; includes pediatric/adolescent trials", "Suspected SE-as-SD + multi-arm duplicates + age mixing", "confirmed_extreme_smd_outlier"),
    ("PMC5718039", "Fitzpatrick 2016 / Papi 2009 / Martinez 2011", "PMC5718039 Table 2", "Figs 2-3, Table 5", "Mean ages 3.3y, 2.3y, 10.4y pooled with adults; Table 5 FEV1% P=0.001 with CI [-0.102, 0.933]", "Pre-SYGMA/Novel START; CI crosses zero", "Population mixing + Table 5 p-value/CI mismatch", "confirmed_reporting_discrepancy"),
    ("PMC6756741", "Brusselle 2013 (AZISAST)", "PMC6756741 Fig 4", "Fig 4 FEV1 (L)", "Mean -0.02+/-10.06 vs -0.90+/-11.76 (0.0% wt)", "Percent-predicted entered into Liter MD plot", "Unit mismatch (auto down-weighted to 0.0%)", "confirmed_unit_mismatch"),
    ("PMC10543051", "Guo 2019", "Acta Med Sin 2019;32:47-50 (Ref 22)", "Fig 3D FEV1", "1.37+/-0.04 vs 1.19+/-0.06 (SMD=3.50 [2.88,4.12])", "All 6 other RCTs have SD 0.30-0.61 (SMD 0.56-1.19)", "Extreme outlier SD driving I2=92% (primary Chinese PDF not accessed)", "confirmed_outlier_unverified_primary"),
    ("PMC7847170", "Refaat 2015", "doi:10.1016/j.ejcdt.2015.07.004", "Fig 2 AQLQ", "Overall SD=6.4; Activity SD=3.5; Env SD=4.9", "1-7 AQLQ change score cannot exceed SD=6.0", "Mathematically impossible SD on 1-7 scale (likely summed score or scaling error)", "confirmed_scale_bound_violation"),
    ("PMC11575415", "Li 2022", "PMC11575415 Ref 14", "Fig 2 ACT", "n=4 vs 4; 19.5+/-0.6 vs 17.0+/-1.7 (48.4% FE wt)", "Tiny pilot receives nearly equal weight to Liu 2021 (n=29/26)", "Small-sample fixed-effect precision distortion", "confirmed_precision_caveat"),
    ("PMC11541770", "Horak 2009 (VO56.07A)", "PMC11541770 Fig 2", "Fig 2A/B SS", "Chamber challenge pooled with 4 field RCTs", "Noted in 2026 letter doi:10.1016/j.waojou.2026.101347", "Heterogeneous exposure setting (sensitivity: MD -1.26 -> -1.16)", "confirmed_methodological_sensitivity"),
    ("PMC13701635", "Castro 2010 (AIR2) vs open-label", "PMC13701635 Fig 2", "Fig 2A/B", "Sham AQLQ 0.19 [-0.10,0.48] vs non-sham 0.86 [0.57,1.15]", "Properly stratified", "Verified consistent benchmark", "verified_consistent"),
    ("PMC10420062", "Porter/Silverman/Goodacre/Green", "PMC10420062 Fig 2", "Fig 2 PEF", "FE 8.62 [-4.40,21.64]; RE 5.49 [-18.67,29.65]", "Matches printed plot digits and tau2", "Verified consistent benchmark", "verified_consistent"),
    ("PMC4771622", "Syk 2014 & Calhoun 2012", "PMC4771622 Fig 1d", "Fig 1d ICS dose", "Syk SD=4234.6/2799.7 (mean 586); Calhoun SD=1.000", "Exacerbations Fig 1a verified consistent (RR 0.80 [0.63,1.02])", "Suspected SD derivation anomaly in secondary ICS-dose plot", "confirmed_secondary_sd_anomaly"),
    ("PMC4314644", "5 omalizumab RCTs", "PMC4314644 Fig 2", "Fig 2 Exac", "RR 0.63 [0.55,0.71], I2=0%", "Includes pediatric Lanier 2009 (17/421 vs 19/207)", "Verified arithmetic; adult-only RR unchanged", "verified_consistent"),
    ("PMC3609729", "4 mepolizumab RCTs", "PMC3609729 Figs 4 & 8", "Figs 4 & 8", "Exac OR 0.30 [0.13,0.67]; FEV1 MD 0.05 [-0.04,0.13]", "Exact arithmetic match; Fig 4 x-axis labels swapped", "Verified arithmetic + minor axis-label inversion", "confirmed_minor_axis_inversion"),
]

ta_fields = ["review_id", "trial_label", "primary_id", "locator", "review_extracted_values", "primary_or_bound_check", "discrepancy_summary", "disposition"]
with open(HERE / "trial_extraction_audit.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=ta_fields)
    w.writeheader()
    for row in TRIAL_AUDIT:
        w.writerow(dict(zip(ta_fields, row)))


# Build unified screened_reviews.csv reconciling ALL 123 PubMed PMC OA + 2 Phase 1 downstream SRs
DEEP_DISPOSITIONS = {
    "PMC6544936":  ("AUDITED_MAJOR_DISCREPANCY", "Fig 9 consistent with log10(RR) interpreted as ln(RR) (7/7 match +/-0.005; changes trial ratios 0.52/0.54/0.41/0.30 to 0.76/0.76/0.68/0.59) + SE unreconciled; SE/SD concerns in Figs 3-8 (CT.gov NCT02414854 OM 1 W12 ITT SD 0.36/0.45/0.39/0.43 L vs printed 0.02 L); 4-row label swap Fig 4; dup Weinstein 2018 (NCT01854047); 4x Wenzel 2016 placebo; axis inversions; Fig numbering mismatch"),
    "PMC9680989":  ("AUDITED_MAJOR_DISCREPANCY", "Repeated-measures quadruple count Fig 3 (NAVIGATOR 90.40% wt) + septuple count Fig 4 (PATHWAY 94.94% wt) + ref 18 mismatch"),
    "PMC6831397":  ("AUDITED_MAJOR_DISCREPANCY", "Opposite-sign flips (Kerstjens 2011 -1.41/-1.17; Kerstjens 2015 -0.56/-0.15) + SE-as-SD inflation (SMD up to 6.72, I2=99.6%) + age mixing"),
    "PMC5718039":  ("AUDITED_MODERATE_DISCREPANCY", "Pre-SYGMA/Novel START; mixes preschool/pediatric trials with adults; Table 5 FEV1% P=0.001 with CI [-0.102, 0.933]"),
    "PMC6756741":  ("AUDITED_MODERATE_DISCREPANCY", "Unit mismatch in Fig 4 FEV1 (L): Brusselle 2013 in % pred (0.0% wt); tiny He 2009 dominates 70.1% FE wt"),
    "PMC10543051": ("AUDITED_MODERATE_DISCREPANCY", "Outlier Guo 2019 (SMD=3.50, SD=0.04/0.06) drives I2=92.1% in Fig 3D; LOO drops SMD 1.15->0.77, I2->0.0%"),
    "PMC7847170":  ("AUDITED_MODERATE_DISCREPANCY", "Refaat 2015 Fig 2 AQLQ SD=6.4 exceeds 1-7 scale change-score bound 6.0 (3.0% wt; minimal pooled impact)"),
    "PMC11575415": ("AUDITED_MINOR_DISCREPANCY", "Tiny pilot Li 2022 (n=4/4) carries 48.4% FE weight in Fig 2 ACT"),
    "PMC11541770": ("AUDITED_METHODOLOGICAL_SENSITIVITY", "Pools chamber Horak 2009 with field RCTs (MD -1.26 vs -1.16 field-only; matches 2026 response PMC13045575)"),
    "PMC4771622":  ("AUDITED_MINOR_DISCREPANCY", "Fig 1a exacerbations verified consistent; Fig 1d ICS dose has Syk SD=4234.6 (7.2x mean) & Calhoun SD=1.000"),
    "PMC3609729":  ("AUDITED_MINOR_DISCREPANCY", "Figs 4 & 8 arithmetic verified exact; Fig 4 FEV1 x-axis Favours labels swapped"),
    "PMC4314644":  ("AUDITED_CONSISTENT", "Fig 2 arithmetic verified exact; adult-only sensitivity consistent; Corrigendum PMID 26272505 checked"),
    "PMC13701635": ("AUDITED_CONSISTENT", "Properly stratifies sham vs non-sham BT RCTs; exact arithmetic match"),
    "PMC10420062": ("AUDITED_CONSISTENT", "Fig 2 PEF exact match (FE 8.62 [-4.40, 21.64]; RE 5.49 [-18.67, 29.65])"),
    "PMC8223044":  ("EXCLUDED_PEDIATRIC_COVERED_SEPARATELY", "Ghaffari et al. (2021) pediatric serum/hair zinc & Biltagi 2009 — excluded from adult scope (covered in pediatric zinc audit)"),
    "PMC8710318":  ("EXCLUDED_PEDIATRIC_SCOPE", "Abstract confirms children and adolescents population"),
    "PMC12175077": ("EXCLUDED_PEDIATRIC_SCOPE", "Title confirms children and adolescents population"),
    "PMC12058802": ("EXCLUDED_PEDIATRIC_SCOPE", "Title confirms children population"),
    "PMC3549681":  ("EXCLUDED_PEDIATRIC_SCOPE", "Title confirms children population"),
    "PMC13045575": ("LINKED_COMMENT_RESPONSE", "2026 author reply to critique of PMC11541770 (verified alongside PMC11541770)"),
}

screened_rows = []
with open(HERE / "screened_pubmed_metadata.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        pmcid = r["pmcid"]
        if pmcid in DEEP_DISPOSITIONS:
            disp, note = DEEP_DISPOSITIONS[pmcid]
        elif r["scope_flag"] == "pediatric_only_excluded":
            disp, note = "EXCLUDED_PEDIATRIC_SCOPE", "Excluded during title/scope screen"
        elif r["scope_flag"] == "protocol_excluded":
            disp, note = "EXCLUDED_PROTOCOL", "Protocol without pooled results"
        elif r["epmc_xml_status"].startswith("http_") or r["epmc_xml_status"].startswith("err_"):
            disp, note = "ACCESS_LIMITED_EPMC_XML", f"Europe PMC fullTextXML returned {r['epmc_xml_status']}"
        elif r["epmc_xml_status"] in ("downloaded_epmc", "cached", "copied_phase1"):
            disp, note = "SCANNED_XML_NO_AUTO_FLAGS", f"Full-text XML scanned (T={r['n_tables']}, F={r['n_figs']}, R={r['n_refs']}); 0 retraction-index matches, max|SMD|={r['max_abs_smd']}, maxI2={r['max_i2']}"
        else:
            disp, note = "SCREENED_METADATA_ONLY", r["epmc_xml_status"]
        screened_rows.append({
            "source_stream": "PubMed_PMC_OA_11_classes",
            "pmid": r["pmid"], "pmcid": pmcid, "doi": r["doi"],
            "year": r["year"], "primary_class": r["primary_class"],
            "journal": r["journal"], "title": r["title"],
            "access_status": r["epmc_xml_status"],
            "retracted_ref_matches": r["retracted_refs_count"],
            "disposition": disp, "notes": note, "query_date": r["query_date"],
        })

# Add the 2 Phase 1 downstream SRs not in the 123 PubMed class hits
screened_rows.append({
    "source_stream": "Phase1_flagged_trial_citation",
    "pmid": "40228283", "pmcid": "PMC11999425", "doi": "10.1097/MD.0000000000041918",
    "year": "2025", "primary_class": "Flagged_trial_downstream",
    "journal": "Medicine", "title": "Association of obstructive sleep apnea risk with allergic asthma: A systematic review and meta-analysis",
    "access_status": "downloaded_epmc", "retracted_ref_matches": "1",
    "disposition": "AUDITED_MAJOR_DISCREPANCY",
    "notes": "Pools retracted Guven 2014 (ethics/missing consent, editors stated validity unaffected); Dixit 2020 subgroup 84.21% vs 24/53=45.28%; pediatric Tsou 2021 mixing; asymmetric OR CIs",
    "query_date": "2026-12-28",
})
screened_rows.append({
    "source_stream": "Phase1_flagged_trial_citation",
    "pmid": "33918233", "pmcid": "PMC8066118", "doi": "10.3390/diagnostics11040644",
    "year": "2021", "primary_class": "Flagged_trial_downstream",
    "journal": "Diagnostics", "title": "A Systematic Review of Asthma Phenotypes Derived by Data-Driven Methods",
    "access_status": "downloaded_epmc", "retracted_ref_matches": "1",
    "disposition": "AUDITED_QUALITATIVE_RETRACTION_REF",
    "notes": "Qualitatively includes retracted Konno 2015 (PMID 26414124, retracted PMID 27925779) as Ref 44; no pooled estimate",
    "query_date": "2026-12-28",
})

with open(HERE / "screened_reviews.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(screened_rows[0].keys()))
    w.writeheader()
    w.writerows(screened_rows)

from collections import Counter
print("=== SUMMARY COUNTS ===")
print(f"screened_reviews.csv       : {len(screened_rows)} rows")
for k, v in sorted(Counter(r["disposition"] for r in screened_rows).items()):
    print(f"  {k:40s}: {v}")
print(f"trial_extraction_audit.csv : {len(TRIAL_AUDIT)} rows")
print(f"recalculated_effects.csv   : {len(recalc_rows)} rows")
