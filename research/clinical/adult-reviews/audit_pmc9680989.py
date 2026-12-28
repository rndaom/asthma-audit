#!/usr/bin/env python3
"""Reproducible audit and recalculation of PMC9680989 (doi:10.2147/JAA.S378062,
J Asthma Allergy 2022): Tezepelumab for patients with severe uncontrolled asthma.

Audits:
1. Fig 3 (Change in FEV1 [L]): repeated-measures quadruple counting of NAVIGATOR
   (Menzies-Gow 2021, ref 23) and PATHWAY subgroup (Corren 2021b, ref 13) across
   Weeks 4, 12, 24, and 52 in the same fixed-effects overall diamond.
2. Fig 4 (Exacerbation rate ratio): septuple counting of PATHWAY (NCT02054130)
   via 4 rows of Corren 2021a (ref 15: 210mg, 280mg, 70mg, overall), 2 rows of
   Corren 2021b post-hoc perennial allergy (ref 13: 210mg, overall), and 1 row of
   Emson 2021 post-hoc nasal polyposis (ref 17), alongside 1 row of CASCADE
   (Diver 2021, ref 16) = 94.95% of total weight from a single trial!
"""
import csv
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import meta_calc as mc


def rr_to_ln_var(est, lo, hi):
    ln_est = math.log(est)
    se = (math.log(hi) - math.log(lo)) / (2.0 * 1.959963984540054)
    return ln_est, se ** 2


def md_to_var(lo, hi):
    se = (hi - lo) / (2.0 * 1.959963984540054)
    return se ** 2


# Exact digit-for-digit values read from PMC9680989 Fig 3 (JAA-15-1665-g0003.jpg)
# (week, label, est, lo, hi, trial_id, printed_weight_pct)
FIG3_FEV1 = [
    ("W4",  "Corren 2021(b) (ref 13)",  0.20,  0.09, 0.32, "PATHWAY_NCT02054130",    4.26),
    ("W4",  "Menzies-Gow 2021 (ref 23)",0.10,  0.05, 0.15, "NAVIGATOR_NCT03347279", 26.39),
    ("W12", "Corren 2021(b) (ref 13)",  0.14, -0.48, 0.75, "PATHWAY_NCT02054130",    0.15),
    ("W12", "Menzies-Gow 2021 (ref 23)",0.13,  0.08, 0.18, "NAVIGATOR_NCT03347279", 22.90),
    ("W24", "Corren 2021(b) (ref 13)",  0.16, -0.03, 0.35, "PATHWAY_NCT02054130",    1.56),
    ("W24", "Menzies-Gow 2021 (ref 23)",0.19,  0.14, 0.24, "NAVIGATOR_NCT03347279", 22.90),
    ("W52", "Corren 2021(b) (ref 13)",  0.15, -0.40, 0.70, "PATHWAY_NCT02054130",    0.19),
    ("W52", "Menzies-Gow 2021 (ref 23)",0.14,  0.08, 0.20, "NAVIGATOR_NCT03347279", 18.21),
    ("W52", "NCT03406079 (labeled 18)", 0.25,  0.12, 0.38, "SOURCE_NCT03406079",     3.44),
]

# Exact digit-for-digit values read from PMC9680989 Fig 4 (JAA-15-1665-g0004.jpg)
# (group, label, est, lo, hi, trial_id, printed_weight_pct)
FIG4_EXAC = [
    ("210mg",   "Corren 2021(a) (ref 15)", 0.49, 0.31, 0.78, "PATHWAY_NCT02054130", 10.50),
    ("210mg",   "Corren 2021(b) (ref 13)", 0.56, 0.34, 0.94, "PATHWAY_NCT02054130",  8.76),
    ("210mg",   "Emson 2021 (ref 17)",     0.50, 0.31, 0.80, "PATHWAY_NCT02054130", 10.45),
    ("210mg",   "Diver 2021 (ref 16)",     0.78, 0.40, 1.52, "CASCADE_NCT03688074",  5.05),
    ("280mg",   "Corren 2021(a) (ref 15)", 0.59, 0.38, 0.90, "PATHWAY_NCT02054130", 12.14),
    ("70mg",    "Corren 2021(a) (ref 15)", 0.70, 0.47, 1.04, "PATHWAY_NCT02054130", 14.05),
    ("overall", "Corren 2021(a) (ref 15)", 0.58, 0.42, 0.81, "PATHWAY_NCT02054130", 21.98),
    ("overall", "Corren 2021(b) (ref 13)", 0.66, 0.46, 0.95, "PATHWAY_NCT02054130", 17.06),
]

rows_out = []

print("=== PMC9680989 (J Asthma Allergy 2022) DOUBLE/REPEATED-COUNTING AUDIT ===")
nav_wt = sum(r[6] for r in FIG3_FEV1 if r[5] == "NAVIGATOR_NCT03347279")
path_exac_wt = sum(r[6] for r in FIG4_EXAC if r[5] == "PATHWAY_NCT02054130")
print(f"Fig 3 printed weight from NAVIGATOR repeated 4x: {nav_wt:.2f}%")
print(f"Fig 4 printed weight from PATHWAY repeated 7x  : {path_exac_wt:.2f}% (CASCADE = {100-path_exac_wt:.2f}%)")

print("\n[Fig 3: Change in FEV1 (L)] Printed FE-IV = 0.15 [0.12, 0.17], I2=26.74%")
for lbl, subset in [
    ("As printed (k=9 rows; 3 trials repeated across W4/12/24/52)", FIG3_FEV1),
    ("Unique trials at W52 only (k=3: PATHWAY, NAVIGATOR, SOURCE)", [r for r in FIG3_FEV1 if r[0] == "W52"]),
    ("Unique trials at W24 (PATHWAY/NAVIGATOR) + W52 (SOURCE) (k=3)", [r for r in FIG3_FEV1 if (r[0] == "W24") or (r[5] == "SOURCE_NCT03406079")]),
]:
    yi = [r[2] for r in subset]
    vi = [md_to_var(r[3], r[4]) for r in subset]
    for m in ("FE", "REML"):
        res = mc.pool_iv(yi, vi, m)
        print(f"  {lbl[:58]:58s} | {m:4s} | {res['est']:.3f} [{res['ci_lo']:.3f}, {res['ci_hi']:.3f}] | z={res['stat']:.2f} | I2={res['i2']:.1f}%")
        rows_out.append({
            "review_id": "PMC9680989", "doi": "10.2147/JAA.S378062",
            "outcome": "Fig 3: Change in FEV1 (L)", "scenario": lbl,
            "metric": "MD (L)", "k": res["k"], "model": m,
            "reported_est": "0.15", "reported_ci_lo": "0.12", "reported_ci_hi": "0.17",
            "recalc_est": f"{res['est']:.3f}", "recalc_ci_lo": f"{res['ci_lo']:.3f}", "recalc_ci_hi": f"{res['ci_hi']:.3f}",
            "i2_pct": f"{res['i2']:.1f}", "tau2": f"{res['tau2']:.5f}", "p_value": f"{res['p']:.4g}",
        })

print("\n[Fig 4: Exacerbation rate ratio] Printed FE-IV = 0.60 [0.51, 0.70], I2=0.00%")
for lbl, subset in [
    ("As printed (k=8 rows; PATHWAY repeated 7x + CASCADE)", FIG4_EXAC),
    ("Deduplicated: 1 PATHWAY overall (ref 15) + CASCADE (k=2)", [FIG4_EXAC[6], FIG4_EXAC[3]]),
    ("Deduplicated: 1 PATHWAY 210mg (ref 15) + CASCADE (k=2)", [FIG4_EXAC[0], FIG4_EXAC[3]]),
]:
    yi, vi = zip(*[rr_to_ln_var(r[2], r[3], r[4]) for r in subset])
    for m in ("FE", "REML"):
        res = mc.exp_res(mc.pool_iv(list(yi), list(vi), m))
        print(f"  {lbl[:58]:58s} | {m:4s} | {res['est']:.3f} [{res['ci_lo']:.3f}, {res['ci_hi']:.3f}] | z={res['stat']:.2f} | I2={res['i2']:.1f}%")
        rows_out.append({
            "review_id": "PMC9680989", "doi": "10.2147/JAA.S378062",
            "outcome": "Fig 4: Exacerbation rate ratio", "scenario": lbl,
            "metric": "Rate Ratio", "k": res["k"], "model": m,
            "reported_est": "0.60", "reported_ci_lo": "0.51", "reported_ci_hi": "0.70",
            "recalc_est": f"{res['est']:.3f}", "recalc_ci_lo": f"{res['ci_lo']:.3f}", "recalc_ci_hi": f"{res['ci_hi']:.3f}",
            "i2_pct": f"{res['i2']:.1f}", "tau2": f"{res['tau2']:.5f}", "p_value": f"{res['p']:.4g}",
        })

out_path = HERE / "recalc_pmc9680989.csv"
with open(out_path, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
    w.writeheader()
    w.writerows(rows_out)
print(f"\nWrote {out_path.name} ({len(rows_out)} rows)")
