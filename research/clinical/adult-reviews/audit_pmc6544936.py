#!/usr/bin/env python3
"""Reproducible audit and recalculation of PMC6544936 (Xiong et al., Respir Res 2019,
doi:10.1186/s12931-019-1065-3, PMID 31151443): Dupilumab for uncontrolled asthma.

Audits:
1. Exact digit-for-digit replication of RevMan forest plots Figs 3-10.
2. SE-entered-as-SD correction (converting SE -> SD = SE * sqrt(n)) across Figs 3-8,
   plus direct substitution of verified ClinicalTrials.gov NCT02414854 OM 1
   Week 12 ITT pre-bronchodilator FEV1 SDs (0.36, 0.45, 0.39, 0.43 L vs printed 0.02 L).
3. Fig 9 (severe exacerbations) log10-entered-as-ln audit against primary registries:
   - QUEST (NCT02414854 OM 0 / PMID 29782217): 200mg RR 0.523 [0.413, 0.662], 300mg RR 0.54 [0.43, 0.68]
   - VENTURE (NCT02528214 OM 7 / PMID 29782224): 300mg 59% reduction [37%, 74%], rate ratio 0.649/1.597 = 0.406
   - Wenzel 2016 (NCT01854047 OM 5 / PMID 27130691): all 4 dose arms match log10(rate1/rate0) to +/-0.005
   Recomputes corrected natural-log (ln) pooled rate ratios (FE-IV, DL, REML, REML-HKSJ)
   after deduplicating Weinstein 2018 (post-hoc NCT01854047 subgroup) and shared Wenzel placebo.
4. Label-swap documentation in Fig 4 (ACQ-5).
"""
import csv
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import meta_calc as mc

# Exact digit-for-digit values transcribed from PMC6544936 forest plot JPEGs
FIG3_FEV1 = [
    ("Castro 2018 group 1",    0.32, 0.02, 631,  0.18, 0.02, 317, "SE_as_SD"),
    ("Castro 2018 group 2",    0.34, 0.02, 633,  0.21, 0.02, 321, "SE_as_SD"),
    ("Rabe 2018",              0.22, 0.05, 103,  0.01, 0.05, 107, "SE_as_SD"),
    ("Weinstein 2018 group 1", 0.28, 0.07, 86,   0.17, 0.05, 43,  "SE_as_SD+dup_NCT01854047"),
    ("Weinstein 2018 group 2", 0.24, 0.05, 139,  0.12, 0.04, 69,  "SE_as_SD+dup_NCT01854047"),
    ("Wenzel 2013",            0.05, 0.06, 52,  -0.22, 0.06, 52,  "SE_as_SD"),
    ("Wenzel 2016",            0.27, 0.04, 536,  0.13, 0.03, 125, "SE_as_SD_note_pooled_n"),
]

# Verified ClinicalTrials.gov NCT02414854 OM 1 (Week 12 ITT Pre-BD FEV1 absolute change, L)
# OG000 Placebo (200mg): 0.15 +/- 0.36; OG001 Dupilumab 200mg: 0.28 +/- 0.45
# OG002 Placebo (300mg): 0.18 +/- 0.39; OG003 Dupilumab 300mg: 0.31 +/- 0.43
QUEST_WK12_ITT_SD = {
    "Castro 2018 group 1": (0.28, 0.45, 631, 0.15, 0.36, 317),
    "Castro 2018 group 2": (0.31, 0.43, 633, 0.18, 0.39, 321),
}

# Fig 4 (ACQ-5): all 4 rows are label-swapped in the published figure
FIG4_ACQ5 = [
    ("Printed: Castro 2018 g1 [actually Wenzel 2013]", -1.00, 0.16, 52,  -0.27, 0.16, 52,  "SE_as_SD+label_swap"),
    ("Printed: Castro 2018 g2 [actually Wenzel 2016]", -1.40, 0.11, 537, -1.14, 0.08, 127, "SE_as_SD+label_swap"),
    ("Printed: Wenzel 2013 [actually Castro 2018 g1]", -1.54, 0.04, 631, -1.15, 0.06, 317, "SE_as_SD+label_swap"),
    ("Printed: Wenzel 2016 [actually Castro 2018 g2]", -1.52, 0.04, 633, -1.30, 0.06, 321, "SE_as_SD+label_swap"),
]

# Fig 5 (FeNO): mixed SD (Castro) and SE (Wenzel 2013/2016)
FIG5_FENO = [
    ("Castro 2018 group 1", -27.42, 47.77, 631,  5.35, 57.32, 317, "true_SD"),
    ("Castro 2018 group 2", -25.62, 57.81, 633,  1.34, 62.12, 321, "true_SD"),
    ("Wenzel 2013",         -28.70, 11.20, 52,  35.00, 10.80, 52,  "SE_as_SD_suspect"),
    ("Wenzel 2016",         -18.91, 10.25, 455, 10.91, 5.39,  120, "SE_as_SD_suspect"),
]

FIG6_AM = [
    ("Castro 2018 group 1", -0.53, 0.03, 631, -0.33, 0.04, 317, "SE_as_SD"),
    ("Castro 2018 group 2", -0.51, 0.03, 633, -0.36, 0.04, 321, "SE_as_SD"),
    ("Wenzel 2013",         -0.40, 0.10, 52,   0.30, 0.10, 52,  "SE_as_SD"),
    ("Wenzel 2016",         -0.45, 0.06, 574, -0.26, 0.05, 143, "SE_as_SD"),
]

FIG7_PM = [
    ("Castro 2018 group 1", -0.57, 0.03, 631, -0.39, 0.04, 317, "SE_as_SD"),
    ("Castro 2018 group 2", -0.57, 0.03, 633, -0.42, 0.04, 321, "SE_as_SD"),
    ("Wenzel 2013",         -0.60, 0.10, 52,   0.10, 0.10, 52,  "SE_as_SD"),
    ("Wenzel 2016",         -0.51, 0.06, 572, -0.31, 0.06, 143, "SE_as_SD"),
]

FIG8_AQLQ = [
    ("Castro 2018 group 1", 1.28, 0.04, 631, 0.99, 0.06, 317, "SE_as_SD"),
    ("Castro 2018 group 2", 1.29, 0.04, 633, 1.03, 0.06, 321, "SE_as_SD"),
    ("Wenzel 2016",         1.05, 0.13, 550, 0.85, 0.08, 133, "SE_as_SD"),
]

# Fig 9 (Severe exacerbations) as printed in RevMan
# (label, printed_x, printed_se, flag)
FIG9_EXAC_PRINTED = [
    ("Castro 2018 group 1",    -0.28, 0.08, "unique_QUEST_200mg"),
    ("Castro 2018 group 2",    -0.27, 0.08, "unique_QUEST_300mg"),
    ("Rabe 2018",              -0.39, 0.14, "unique_VENTURE"),
    ("Weinstein 2018 group 1", -0.70, 0.28, "dup_NCT01854047"),
    ("Weinstein 2018 group 2", -0.31, 0.25, "dup_NCT01854047"),
    ("Wenzel 2016 group 1",    -0.52, 0.18, "NCT01854047_shared_placebo"),
    ("Wenzel 2016 group 2",    -0.33, 0.15, "NCT01854047_shared_placebo"),
    ("Wenzel 2016 group 3",    -0.18, 0.13, "NCT01854047_shared_placebo"),
    ("Wenzel 2016 group 4",    -0.53, 0.18, "NCT01854047_shared_placebo"),
]

# Primary registry verification for Fig 9 log10 vs ln check:
# (label, printed_x, printed_se, rate_active, lo_a, hi_a, rate_plc, lo_p, hi_p, direct_rr, direct_lo, direct_hi)
FIG9_PRIMARY_REG = [
    ("Castro 2018 g1 (QUEST 200mg)", -0.28, 0.08, 0.456, 0.389, 0.534, 0.871, 0.724, 1.048, 0.523, 0.413, 0.662),
    ("Castro 2018 g2 (QUEST 300mg)", -0.27, 0.08, 0.524, 0.450, 0.611, 0.970, 0.810, 1.160, 0.540, 0.430, 0.680),
    ("Rabe 2018 (VENTURE 300mg)",    -0.39, 0.14, 0.649, 0.442, 0.955, 1.597, 1.248, 2.043, 0.410, 0.260, 0.630),
    ("Wenzel 2016 g1 (200mg q2w)",   -0.52, 0.18, 0.269, 0.157, 0.461, 0.897, 0.619, 1.300, None,  None,  None),
    ("Wenzel 2016 g2 (200mg q4w)",   -0.33, 0.15, 0.415, 0.260, 0.664, 0.897, 0.619, 1.300, None,  None,  None),
    ("Wenzel 2016 g3 (300mg q4w)",   -0.18, 0.13, 0.599, 0.369, 0.907, 0.897, 0.619, 1.300, None,  None,  None),
    ("Wenzel 2016 g4 (300mg q2w)",   -0.53, 0.18, 0.265, 0.157, 0.445, 0.897, 0.619, 1.300, None,  None,  None),
]

# Fig 10 (Any adverse events): (e1, n1, e2, n2)
FIG10_AE = [
    ("Castro 2018 group 1",    508, 631, 257, 313, "unique"),
    ("Castro 2018 group 2",    515, 632, 270, 321, "unique"),
    ("Rabe 2018",               64, 103,  69, 107, "unique"),
    ("Weinstein 2018 group 1",  71,  95,  42,  56, "dup_NCT01854047"),
    ("Weinstein 2018 group 2", 124, 157,  60,  84, "dup_NCT01854047"),
    ("Wenzel 2013",             40,  52,  42,  52, "unique"),
    ("Wenzel 2016",            483, 611, 118, 158, "unique"),
]


def convert_se_to_sd(rows, skip_true_sd=False):
    out = []
    for lbl, m1, s1, n1, m2, s2, n2, flag in rows:
        if skip_true_sd and flag == "true_SD":
            out.append((lbl, m1, s1, n1, m2, s2, n2, flag))
        else:
            out.append((lbl, m1, s1 * math.sqrt(n1), n1, m2, s2 * math.sqrt(n2), n2, flag + "_scaled_sqrt_n"))
    return out


def strip_dup(rows):
    return [r for r in rows if "dup_NCT01854047" not in r[7]]


def ln_rr_se_from_row(row):
    """Return (ln_rr, se_ln) from direct RR CI if available, else from individual arm rate CIs."""
    _, _, _, r1, l1, h1, r0, l0, h0, drr, dlo, dhi = row
    if drr is not None:
        return math.log(drr), (math.log(dhi) - math.log(dlo)) / (2.0 * 1.959963984540054)
    s1 = (math.log(h1) - math.log(l1)) / (2.0 * 1.959963984540054)
    s0 = (math.log(h0) - math.log(l0)) / (2.0 * 1.959963984540054)
    return math.log(r1 / r0), math.sqrt(s1 ** 2 + s0 ** 2)


recalc_rows = []
print("=== PMC6544936 (Xiong 2019, Respir Res) REPLICATION, SE->SD & FIG 9 log10->ln AUDIT ===")

cont_specs = [
    ("Fig 3: FEV1 (L)",          FIG3_FEV1, "SMD",  4.29,  2.78,  5.81, 99.0, False),
    ("Fig 4: ACQ-5",             FIG4_ACQ5, "SMD", -4.95, -7.30, -2.60, 100.0, False),
    ("Fig 5: FeNO (ppb)",        FIG5_FENO, "SMD", -2.40, -3.64, -1.17, 99.0, True),
    ("Fig 6: AM symptom score",  FIG6_AM,   "SMD", -5.09, -6.40, -3.77, 99.0, False),
    ("Fig 7: PM symptom score",  FIG7_PM,   "SMD", -4.92, -5.98, -3.86, 98.0, False),
    ("Fig 8: AQLQ",              FIG8_AQLQ, "SMD",  4.39,  1.44,  7.34, 100.0, False),
]

for outcome, raw_rows, metric, rep_e, rep_lo, rep_hi, rep_i2, mixed in cont_specs:
    print(f"\n[{outcome}] Printed DL SMD = {rep_e:.2f} [{rep_lo:.2f}, {rep_hi:.2f}], I2={rep_i2:.0f}%")
    raw_tup = [(m1, s1, n1, m2, s2, n2) for _, m1, s1, n1, m2, s2, n2, _ in raw_rows]
    yi, vi = mc.smd_hedges_inputs(raw_tup)
    for m in ("DL", "REML"):
        res = mc.pool_iv(yi, vi, m)
        if m == "DL":
            print(f"  As printed (DL)                : {res['est']:6.2f} [{res['ci_lo']:6.2f}, {res['ci_hi']:6.2f}] I2={res['i2']:.1f}% tau2={res['tau2']:.2f}")
        recalc_rows.append({
            "review_id": "PMC6544936", "outcome": outcome, "scenario": "As printed (SE entered as SD)",
            "metric": metric, "k": res["k"], "model": m,
            "reported_est": f"{rep_e:.2f}", "reported_ci_lo": f"{rep_lo:.2f}", "reported_ci_hi": f"{rep_hi:.2f}",
            "recalc_est": f"{res['est']:.3f}", "recalc_ci_lo": f"{res['ci_lo']:.3f}", "recalc_ci_hi": f"{res['ci_hi']:.3f}",
            "i2_pct": f"{res['i2']:.1f}", "tau2": f"{res['tau2']:.4f}", "p_value": f"{res['p']:.4g}",
        })
    corr_rows = strip_dup(convert_se_to_sd(raw_rows, skip_true_sd=mixed))
    corr_tup = [(m1, s1, n1, m2, s2, n2) for _, m1, s1, n1, m2, s2, n2, _ in corr_rows]
    yi_c, vi_c = mc.smd_hedges_inputs(corr_tup)
    yi_md, vi_md = mc.md_inputs(corr_tup)
    for m in ("FE", "DL", "REML"):
        res = mc.pool_iv(yi_c, vi_c, m)
        res_md = mc.pool_iv(yi_md, vi_md, m)
        if m == "REML":
            print(f"  Corrected SD=SE*sqrt(n) (REML) : SMD={res['est']:6.3f} [{res['ci_lo']:6.3f}, {res['ci_hi']:6.3f}] I2={res['i2']:.1f}% | MD={res_md['est']:.3f} [{res_md['ci_lo']:.3f}, {res_md['ci_hi']:.3f}] (k={res['k']})")
        recalc_rows.append({
            "review_id": "PMC6544936", "outcome": outcome, "scenario": "Corrected SD=SE*sqrt(n) + excl. dup Weinstein 2018",
            "metric": "SMD (Hedges g)", "k": res["k"], "model": m,
            "reported_est": f"{rep_e:.2f}", "reported_ci_lo": f"{rep_lo:.2f}", "reported_ci_hi": f"{rep_hi:.2f}",
            "recalc_est": f"{res['est']:.3f}", "recalc_ci_lo": f"{res['ci_lo']:.3f}", "recalc_ci_hi": f"{res['ci_hi']:.3f}",
            "i2_pct": f"{res['i2']:.1f}", "tau2": f"{res['tau2']:.4f}", "p_value": f"{res['p']:.4g}",
        })
        if m == "REML":
            recalc_rows.append({
                "review_id": "PMC6544936", "outcome": outcome, "scenario": "Corrected SD=SE*sqrt(n) + excl. dup Weinstein 2018 (raw MD)",
                "metric": "MD (native units)", "k": res_md["k"], "model": m,
                "reported_est": "NA", "reported_ci_lo": "NA", "reported_ci_hi": "NA",
                "recalc_est": f"{res_md['est']:.3f}", "recalc_ci_lo": f"{res_md['ci_lo']:.3f}", "recalc_ci_hi": f"{res_md['ci_hi']:.3f}",
                "i2_pct": f"{res_md['i2']:.1f}", "tau2": f"{res_md['tau2']:.4f}", "p_value": f"{res_md['p']:.4g}",
            })
    # Direct CT.gov NCT02414854 OM 1 Week 12 ITT FEV1 SD substitution for Castro 2018 arms
    if outcome == "Fig 3: FEV1 (L)":
        ct_tup = [
            QUEST_WK12_ITT_SD[lbl] if lbl in QUEST_WK12_ITT_SD else (m1, s1, n1, m2, s2, n2)
            for lbl, m1, s1, n1, m2, s2, n2, _ in corr_rows
        ]
        yi_ct, vi_ct = mc.smd_hedges_inputs(ct_tup)
        yi_ct_md, vi_ct_md = mc.md_inputs(ct_tup)
        res_ct = mc.pool_iv(yi_ct, vi_ct, "REML")
        res_ct_md = mc.pool_iv(yi_ct_md, vi_ct_md, "REML")
        print(f"  QUEST CT.gov OM1 W12 SD (REML) : SMD={res_ct['est']:6.3f} [{res_ct['ci_lo']:6.3f}, {res_ct['ci_hi']:6.3f}] I2={res_ct['i2']:.1f}% | MD={res_ct_md['est']:.3f} [{res_ct_md['ci_lo']:.3f}, {res_ct_md['ci_hi']:.3f}] (k={res_ct['k']})")
        recalc_rows.append({
            "review_id": "PMC6544936", "outcome": outcome,
            "scenario": "QUEST CT.gov NCT02414854 OM1 W12 ITT SD (0.36/0.45/0.39/0.43 L) + SE*sqrt(n) others",
            "metric": "SMD (Hedges g)", "k": res_ct["k"], "model": "REML",
            "reported_est": f"{rep_e:.2f}", "reported_ci_lo": f"{rep_lo:.2f}", "reported_ci_hi": f"{rep_hi:.2f}",
            "recalc_est": f"{res_ct['est']:.3f}", "recalc_ci_lo": f"{res_ct['ci_lo']:.3f}", "recalc_ci_hi": f"{res_ct['ci_hi']:.3f}",
            "i2_pct": f"{res_ct['i2']:.1f}", "tau2": f"{res_ct['tau2']:.4f}", "p_value": f"{res_ct['p']:.4g}",
        })
        recalc_rows.append({
            "review_id": "PMC6544936", "outcome": outcome,
            "scenario": "QUEST CT.gov NCT02414854 OM1 W12 ITT SD + SE*sqrt(n) others (raw MD)",
            "metric": "MD (L)", "k": res_ct_md["k"], "model": "REML",
            "reported_est": "NA", "reported_ci_lo": "NA", "reported_ci_hi": "NA",
            "recalc_est": f"{res_ct_md['est']:.3f}", "recalc_ci_lo": f"{res_ct_md['ci_lo']:.3f}", "recalc_ci_hi": f"{res_ct_md['ci_hi']:.3f}",
            "i2_pct": f"{res_ct_md['i2']:.1f}", "tau2": f"{res_ct_md['tau2']:.4f}", "p_value": f"{res_ct_md['p']:.4g}",
        })

# Fig 9: Exact log10 vs ln row check
print("\n[Fig 9: Severe exacerbations — log10 vs ln row verification (7/7 match log10 to +/-0.005)]")
for row in FIG9_PRIMARY_REG:
    lbl, px, pse, r1, l1, h1, r0, l0, h0, drr, dlo, dhi = row
    l10 = math.log10(drr if drr else r1 / r0)
    ln_v, se_ln = ln_rr_se_from_row(row)
    diff = abs(px - l10)
    assert diff < 0.005, f"log10 mismatch for {lbl}: {px} vs {l10}"
    se_l10 = (math.log10(dhi) - math.log10(dlo)) / 3.919928 if dlo else math.sqrt(((math.log10(h1)-math.log10(l1))/3.919928)**2 + ((math.log10(h0)-math.log10(l0))/3.919928)**2)
    print(f"  {lbl:29s} | printed=({px:5.2f}, SE={pse:.2f}) | log10(RR)={l10:7.4f} (|d|={diff:.4f}) | ln(RR)={ln_v:7.4f} | SE_l10={se_l10:.4f} vs SE_ln={se_ln:.4f}")

# Fig 9: As-printed vs corrected natural-log (ln) pooled rate ratios
print("\n[Fig 9: Severe exacerbations] Printed FE-IV = 0.73 [0.67, 0.79], I2=0%")
for label, rows in [
    ("As printed (k=9, log10 entered as ln + dup Weinstein + 4x Wenzel)", FIG9_EXAC_PRINTED),
    ("As printed excl. dup Weinstein (k=7, log10 still present)", [r for r in FIG9_EXAC_PRINTED if "dup_NCT01854047" not in r[3]]),
    ("As printed Phase 3 only (k=3, log10 still present)", [r for r in FIG9_EXAC_PRINTED if r[3].startswith("unique_")]),
]:
    yi = [r[1] for r in rows]
    vi = [r[2] ** 2 for r in rows]
    res = mc.exp_res(mc.pool_iv(yi, vi, "FE"))
    print(f"  {label[:64]:64s}: {res['est']:.3f} [{res['ci_lo']:.3f}, {res['ci_hi']:.3f}] I2={res['i2']:.1f}%")
    recalc_rows.append({
        "review_id": "PMC6544936", "outcome": "Fig 9: Severe exacerbations", "scenario": label,
        "metric": "Rate Ratio (printed as RR)", "k": res["k"], "model": "FE-IV",
        "reported_est": "0.73", "reported_ci_lo": "0.67", "reported_ci_hi": "0.79",
        "recalc_est": f"{res['est']:.3f}", "recalc_ci_lo": f"{res['ci_lo']:.3f}", "recalc_ci_hi": f"{res['ci_hi']:.3f}",
        "i2_pct": f"{res['i2']:.1f}", "tau2": f"{res['tau2']:.4f}", "p_value": f"{res['p']:.4g}",
    })

# Corrected natural-log (ln) rate ratios from primary CT.gov / NEJM / Lancet records
ln_phase3 = [ln_rr_se_from_row(r) for r in FIG9_PRIMARY_REG[:3]]
ln_dedup4 = [ln_rr_se_from_row(r) for r in (FIG9_PRIMARY_REG[:3] + [FIG9_PRIMARY_REG[6]])]  # QUEST 200/300 + VENTURE + Wenzel 300mg q2w
for label, pairs in [
    ("Corrected ln(RR): Phase 3 only — QUEST 200/300 + VENTURE (k=3)", ln_phase3),
    ("Corrected ln(RR): deduped — Phase 3 + Wenzel 300mg q2w (k=4)", ln_dedup4),
]:
    yi = [p[0] for p in pairs]
    vi = [p[1] ** 2 for p in pairs]
    for m, hksj in [("FE", False), ("DL", False), ("REML", False), ("REML", True)]:
        res = mc.exp_res(mc.pool_iv(yi, vi, m, hksj=hksj))
        m_lbl = f"{m}-HKSJ" if hksj else m
        if m_lbl in ("FE", "REML", "REML-HKSJ"):
            print(f"  {label[:56]:56s} {m_lbl:9s}: {res['est']:.3f} [{res['ci_lo']:.3f}, {res['ci_hi']:.3f}] I2={res['i2']:.1f}%")
        recalc_rows.append({
            "review_id": "PMC6544936", "outcome": "Fig 9: Severe exacerbations", "scenario": label,
            "metric": "Rate Ratio (natural log ln)", "k": res["k"], "model": m_lbl,
            "reported_est": "0.73", "reported_ci_lo": "0.67", "reported_ci_hi": "0.79",
            "recalc_est": f"{res['est']:.3f}", "recalc_ci_lo": f"{res['ci_lo']:.3f}", "recalc_ci_hi": f"{res['ci_hi']:.3f}",
            "i2_pct": f"{res['i2']:.1f}", "tau2": f"{res['tau2']:.4f}", "p_value": f"{res['p']:.4g}",
        })

# Fig 10: Adverse events
print("\n[Fig 10: Any adverse events] Printed FE-MH RR = 1.00 [0.96, 1.04], I2=0%")
for label, rows in [
    ("As printed (k=7, incl. dup Weinstein 2018)", FIG10_AE),
    ("Excl. dup Weinstein 2018 (k=5)", [r for r in FIG10_AE if r[5] == "unique"]),
]:
    tup = [(e1, n1, e2, n2) for _, e1, n1, e2, n2, _ in rows]
    res = mc.mh_rr(tup)
    print(f"  {label[:50]:50s}: MH-RR={res['est']:.3f} [{res['ci_lo']:.3f}, {res['ci_hi']:.3f}]")
    recalc_rows.append({
        "review_id": "PMC6544936", "outcome": "Fig 10: Adverse events", "scenario": label,
        "metric": "RR", "k": res["k"], "model": "FE-MH",
        "reported_est": "1.00", "reported_ci_lo": "0.96", "reported_ci_hi": "1.04",
        "recalc_est": f"{res['est']:.3f}", "recalc_ci_lo": f"{res['ci_lo']:.3f}", "recalc_ci_hi": f"{res['ci_hi']:.3f}",
        "i2_pct": "0.0", "tau2": "0.0000", "p_value": f"{res['p']:.4g}",
    })

with open(HERE / "recalc_pmc6544936.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(recalc_rows[0].keys()))
    w.writeheader()
    w.writerows(recalc_rows)
print(f"\nWrote recalc_pmc6544936.csv ({len(recalc_rows)} rows)")
