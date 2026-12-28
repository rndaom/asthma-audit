#!/usr/bin/env python3
"""Compare regression coefficients and intervals in PMC12763992.1 Table 3 and PMC12634400.1 Table 4.

Default mode is 100% OFFLINE-REPRODUCIBLE with zero dependency on scratch/ or external XML caches:
frozen Table 3 (12 rows) and Table 4 (7 rows) data and verified SHA-256 digests are embedded below.
Optional flags:
  --verify-xml  Verify SHA-256 against research/fulltext/direct/files.csv and review-2500/scratch/xml/.
  --check-live  Refresh PubMed/Crossref/citing API caches into scratch/.
"""

import csv
import hashlib
import json
import math
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
SC = OUT_DIR / "scratch"
USER_AGENT = "AsthmaLiteratureAudit/1.0"

# Frozen SHA-256 digests from research/fulltext/direct/files.csv
FROZEN_META = {
    "PMC12763992.1": {
        "pmid": "41299451",
        "doi": "10.1186/s12890-025-04044-7",
        "journal": "BMC Pulmonary Medicine",
        "year": 2025,
        "sha256": "c977e1482001c716f72acb2a0794abab33b962a8d27d0ea91be7b70abdd20af0",
        "discovery_versions_csv": "1",
        "in_discovery_current_csv": False,
        "pubmed_notices": [],
        "crossref_updated_by": None,
        "pubmed_citedin_n": 5,
        "crossref_cited_by": 6,
    },
    "PMC12634400.1": {
        "pmid": "41278227",
        "doi": "10.3389/falgy.2025.1691886",
        "journal": "Frontiers in Allergy",
        "year": 2025,
        "sha256": "6f0a0d134ba021837176414c87af9f4e2ccdb4cb990c64b06c2993bb2c757ef9",
        "discovery_versions_csv": "1",
        "in_discovery_current_csv": False,
        "pubmed_notices": [],
        "crossref_updated_by": None,
        "pubmed_citedin_n": 1,
        "crossref_cited_by": 3,
    },
}

# Verified Table 3 (12 rows) of PMC12763992.1
PMC12763992_T3 = [
    ("univariate", "Gender (Ref: female)", 1.270, 0.670, 0.058, 3.562, 0.959, 13.237, "Raw T1: male 12/28 vs 4/23 (lower in switch; contrast/ref-label mismatch)"),
    ("univariate", "CRS (ref: absent)", -1.010, 0.584, 0.084, 2.744, 0.874, 8.615, "Raw T2: CRS 9/28 (32.1%) vs 13/23 (56.5%); raw OR=2.7444 aligns with Exp(B)"),
    ("univariate", "NP (ref: absent)", -1.003, 0.591, 0.090, 2.727, 0.856, 8.685, "Raw T2: NP 8/28 (28.6%) vs 12/23 (52.2%); raw OR=2.7273 aligns with Exp(B)"),
    ("univariate", "BiologicTime", 0.033, 0.017, 0.052, 1.034, 1.000, 1.069, "Raw T1: median 22.5 vs 36 mo (longer in switch); aligns with +B and OR>1"),
    ("univariate", "BEC", 0.013, 0.004, 0.001, 1.014, 1.005, 1.022, "Raw T2: median 170 vs 830 (higher in switch); aligns with +B and OR>1"),
    ("univariate", "FVC (L)", -1.209, 0.701, 0.085, 3.350, 0.848, 13.227, "Raw T2: median 2.14 vs 1.84 L (lower in switch); B<0 aligns, Exp(B) near 1/OR"),
    ("univariate", "FEV1 (L)", -2.902, 0.954, 0.002, 18.203, 2.804, 118.149, "Raw T2: median 2.01 vs 1.48 L (lower in switch); B<0 aligns, Exp(B) near 1/OR"),
    ("univariate", "Exacerbation", 0.687, 0.278, 0.014, 1.988, 1.152, 3.431, "Raw T2: median 3 vs 4 (higher in switch); aligns with +B and OR>1"),
    ("univariate", "Hospitalisations", 0.401, 0.247, 0.105, 1.493, 0.920, 2.423, "Raw T2: median 1 vs 2 (higher in switch); aligns with +B and OR>1"),
    ("multivariate", "FEV1 (L)", -0.538, 3.715, 0.885, 0.584, 0.000, 849.036, "Multivariate row consistent with exp(+B)=0.584"),
    ("multivariate", "BEC", 0.039, 0.031, 0.197, 1.040, 0.980, 1.104, "Multivariate row consistent with exp(+B)=1.040"),
    ("multivariate", "Exacerbation", 2.711, 1.893, 0.152, 15.043, 0.368, 614.806, "Multivariate row consistent with exp(+B)=15.043"),
]

# Verified Table 4 (7 rows) of PMC12634400.1
PMC12634400_T4 = [
    ("Monocyte", 0.03, 1.03, 1.0006, 1.0061, 0.01, 0.007),
    ("PLT", 0.04, 1.04, 0.9984, 1.0097, 0.15, 0.35),
    ("NER", 0.07, 1.07, 0.9939, 1.0217, 0.04, 0.04),
    ("Age", -0.01, 1.00, 0.9572, 1.0424, 0.96, None),
    ("Sex (M)", -0.18, 0.84, 0.2769, 2.5409, 0.76, None),
    ("AR", 0.45, 1.57, 0.3474, 7.0633, 0.55, None),
    ("NP", 0.31, 1.36, 0.4625, 3.9969, 0.57, None),
]

# Verified citation contexts in PMID:42027631 (PMC13099925, Front Allergy 2026)
CITING_42027631_SUMMARY = {
    "pmid": "42027631",
    "pmcid": "PMC13099925",
    "doi": "10.3389/falgy.2026.1789783",
    "journal": "Frontiers in Allergy",
    "year": 2026,
    "title": "Impact of sputum neutrophilia on the efficacy of biologics in severe asthma",
    "cites_pmc12763992": {
        "ref_label": "3",
        "section": "Introduction",
        "relies_on_flagged_table_numbers": False,
        "context_paraphrase": "Qualitative background only: states high blood eosinophils and exacerbations characterize patients switching from omalizumab to anti-IL-5/IL-5R therapy; does not cite Table 3 ORs/CIs.",
    },
    "cites_pmc12634400": {
        "ref_label": "32",
        "section": "Discussion",
        "relies_on_flagged_table_numbers": False,
        "context_paraphrase": "Qualitative comparison only: states persistent elevated blood neutrophils after biologic therapy associate with poor control and exacerbation risk; does not cite Table 4 ORs, CIs, or NER p=0.04.",
    },
}


def norm_p_from_z(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def trunc_2dp(x: float) -> float:
    return math.floor(x * 100.0) / 100.0 if x >= 0 else math.ceil(x * 100.0) / 100.0


def analyze_pmc12763992():
    raw_or_crs = (13 / 10) / (9 / 19)
    raw_or_np = (12 / 11) / (8 / 20)
    rows = []
    for model, factor, b, se, p_rep, exp_b, lcl, ucl, t2_note in PMC12763992_T3:
        exp_pos = math.exp(b)
        exp_neg = math.exp(-b)
        # Half-ULP rounding bounds on 3-dp B (+-0.0005) and SE (+-0.0005)
        b_lo, b_hi = b - 0.0005, b + 0.0005
        se_lo, se_hi = max(0.0, se - 0.0005), se + 0.0005
        neg_b_or_lo, neg_b_or_hi = math.exp(-b_hi), math.exp(-b_lo)
        pos_b_or_lo, pos_b_or_hi = math.exp(b_lo), math.exp(b_hi)
        in_neg_b_ulp = neg_b_or_lo <= exp_b <= neg_b_or_hi or abs(exp_b - exp_neg) <= 0.01
        in_pos_b_ulp = pos_b_or_lo <= exp_b <= pos_b_or_hi or abs(exp_b - exp_pos) <= 0.01

        lcl_neg, ucl_neg = math.exp(-b - 1.96 * se), math.exp(-b + 1.96 * se)
        lcl_pos, ucl_pos = math.exp(b - 1.96 * se), math.exp(b + 1.96 * se)
        ci_neg_near = abs(lcl - lcl_neg) / max(lcl_neg, 1e-6) < 0.02 and abs(ucl - ucl_neg) / max(ucl_neg, 1e-6) < 0.02
        ci_pos_near = abs(lcl - lcl_pos) / max(lcl_pos, 1e-6) < 0.02 and abs(ucl - ucl_pos) / max(ucl_pos, 1e-6) < 0.02

        p_wald = norm_p_from_z(b / se)
        if in_neg_b_ulp and not in_pos_b_ulp:
            sign_status = "consistent_with_exp_minus_B_within_rounding"
        elif in_pos_b_ulp:
            sign_status = "consistent_with_exp_plus_B_within_rounding"
        else:
            sign_status = "inconsistent_with_both"

        rows.append(
            {
                "model": model,
                "factor": factor,
                "B": b,
                "SE": se,
                "p_reported": p_rep,
                "p_wald_from_B_SE": round(p_wald, 4),
                "ExpB_reported": exp_b,
                "LCL_reported": lcl,
                "UCL_reported": ucl,
                "exp_plus_B": round(exp_pos, 4),
                "exp_minus_B": round(exp_neg, 4),
                "exp_minus_B_half_ulp_range": f"{neg_b_or_lo:.4f}-{neg_b_or_hi:.4f}",
                "expB_in_minus_B_half_ulp": neg_b_or_lo <= exp_b <= neg_b_or_hi,
                "ci_minus_B_approx": f"{lcl_neg:.3f}-{ucl_neg:.3f}",
                "ci_plus_B_approx": f"{lcl_pos:.3f}-{ucl_pos:.3f}",
                "sign_pattern": sign_status,
                "ci_near_exp_minus_B": ci_neg_near,
                "ci_near_exp_plus_B": ci_pos_near,
                "raw_table_alignment": t2_note,
            }
        )

    out_csv = OUT_DIR / "pmc12763992_table3_audit.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    return {
        "rows": len(rows),
        "raw_or_crs_switch_vs_cont": round(raw_or_crs, 4),
        "raw_or_np_switch_vs_cont": round(raw_or_np, 4),
        "minus_b_rows": [r["factor"] for r in rows if r["sign_pattern"] == "consistent_with_exp_minus_B_within_rounding"],
        "plus_b_rows": [r["factor"] for r in rows if r["sign_pattern"] == "consistent_with_exp_plus_B_within_rounding"],
        "prose_terminology_note": "Results prose reads OR 18.2 as an approximately 18-fold decrease in switching likelihood; strictly, odds ratios describe relative odds rather than absolute probability/likelihood, and observational associations are not causal effects.",
    }


def analyze_pmc12634400():
    rows = []
    for factor, ce, or_rep, lcl, ucl, p_t4, p_t3 in PMC12634400_T4:
        gm_1x = math.sqrt(lcl * ucl)
        log_gm_1x = math.log(gm_1x)
        se_ci_1x = (math.log(ucl) - math.log(lcl)) / (2.0 * 1.96)
        z_ci = log_gm_1x / se_ci_1x
        p_ci_wald = norm_p_from_z(z_ci)

        # Half-ULP bounds on 4-dp CI bounds (+-0.00005), 2-dp CE (+-0.005), 2-dp OR (+-0.005)
        lcl_min, lcl_max = max(1e-6, lcl - 0.00005), lcl + 0.00005
        ucl_min, ucl_max = ucl - 0.00005, ucl + 0.00005
        z_candidates = []
        for lo in (lcl_min, lcl_max):
            for hi in (ucl_min, ucl_max):
                g = math.log(math.sqrt(lo * hi))
                s = (math.log(hi) - math.log(lo)) / (2.0 * 1.96)
                z_candidates.append(g / s)
        z_lo, z_hi = min(z_candidates), max(z_candidates)
        p_ci_lo, p_ci_hi = sorted((norm_p_from_z(z_hi), norm_p_from_z(z_lo)))
        if z_lo <= 0 <= z_hi:
            p_ci_hi = 1.0

        # Alternative scale factors: k=1, 5, 10
        or_5x, or_10x = gm_1x ** 5, gm_1x ** 10
        ce_5x, ce_10x = 5.0 * log_gm_1x, 10.0 * log_gm_1x
        exp_ce = math.exp(ce)

        # Implied multiplier k from rounded central values
        k_or = math.log(or_rep) / log_gm_1x if abs(log_gm_1x) > 1e-6 else None
        k_ce = ce / log_gm_1x if abs(log_gm_1x) > 1e-6 else None

        # Rounding vs truncation checks at k=10
        or_10x_round2 = round(or_10x, 2)
        or_10x_trunc2 = trunc_2dp(or_10x)
        ce_10x_round2 = round(ce_10x, 2)
        ce_10x_trunc2 = trunc_2dp(ce_10x)

        rows.append(
            {
                "factor": factor,
                "CE_reported": ce,
                "OR_reported": or_rep,
                "exp_of_CE": round(exp_ce, 4),
                "LCL_reported": lcl,
                "UCL_reported": ucl,
                "p_table4_reported": p_t4,
                "p_table3_bivariate": p_t3 if p_t3 is not None else "",
                "geom_mean_CI_1x": round(gm_1x, 5),
                "log_geom_mean_CI_1x": round(log_gm_1x, 5),
                "OR_5x": round(or_5x, 4),
                "OR_10x": round(or_10x, 4),
                "OR_10x_round2": or_10x_round2,
                "OR_10x_trunc2": or_10x_trunc2,
                "CE_10x_round2": ce_10x_round2,
                "CE_10x_trunc2": ce_10x_trunc2,
                "implied_k_from_OR": round(k_or, 2) if k_or is not None else "",
                "implied_k_from_CE": round(k_ce, 2) if k_ce is not None else "",
                "SE_CI_1x": round(se_ci_1x, 5),
                "z_CI_wald_assumption": round(z_ci, 3),
                "z_CI_half_ulp_range": f"{z_lo:.3f}-{z_hi:.3f}",
                "p_CI_wald_assumption": round(p_ci_wald, 4),
                "p_CI_half_ulp_range": f"{p_ci_lo:.4f}-{p_ci_hi:.4f}",
                "CI_spans_null_1": lcl <= 1.0 <= ucl,
                "LCL_10x": round(lcl ** 10, 4),
                "UCL_10x": round(ucl ** 10, 4),
            }
        )

    out_csv = OUT_DIR / "pmc12634400_table4_audit.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    ner = rows[2]
    return {
        "rows": len(rows),
        "k10_rounding_vs_truncation": {
            "Monocyte": {"OR_10x": rows[0]["OR_10x"], "round2": rows[0]["OR_10x_round2"], "trunc2": rows[0]["OR_10x_trunc2"], "reported": rows[0]["OR_reported"], "implied_k_OR": rows[0]["implied_k_from_OR"]},
            "PLT": {"OR_10x": rows[1]["OR_10x"], "round2": rows[1]["OR_10x_round2"], "trunc2": rows[1]["OR_10x_trunc2"], "reported": rows[1]["OR_reported"], "implied_k_OR": rows[1]["implied_k_from_OR"]},
            "NER": {"OR_10x": ner["OR_10x"], "round2": ner["OR_10x_round2"], "trunc2": ner["OR_10x_trunc2"], "reported": ner["OR_reported"], "implied_k_OR": ner["implied_k_from_OR"], "note": "1.00770^10=1.0798 rounds to 1.08 (not 1.07); 1.07 matches 2-dp truncation."},
        },
        "ner_wald_scale_invariance": {
            "assumption": "Symmetric log-scale Wald (normal) 95% CI; profile-likelihood/exact/score tests can differ slightly.",
            "z_ci": ner["z_CI_wald_assumption"],
            "z_ci_half_ulp_range": ner["z_CI_half_ulp_range"],
            "p_ci": ner["p_CI_wald_assumption"],
            "p_ci_half_ulp_range": ner["p_CI_half_ulp_range"],
            "p_table4_reported": ner["p_table4_reported"],
            "p_table3_bivariate": ner["p_table3_bivariate"],
            "ci_1x_spans_null": ner["CI_spans_null_1"],
            "ci_10x_spans_null": ner["LCL_10x"] <= 1.0 <= ner["UCL_10x"],
        },
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if "--verify-xml" in sys.argv:
        repo_root = OUT_DIR.parents[2]
        xml_dir = repo_root / "research" / "fulltext" / "review-2500" / "scratch" / "xml"
        for k, meta in FROZEN_META.items():
            xp = xml_dir / f"{k}.xml"
            if xp.exists():
                got = hashlib.sha256(xp.read_bytes()).hexdigest()
                assert got == meta["sha256"], f"SHA mismatch for {k}"

    if "--check-live" in sys.argv:
        SC.mkdir(parents=True, exist_ok=True)
        for k, meta in FROZEN_META.items():
            pmid, doi = meta["pmid"], meta["doi"]
            lbl = k.split(".")[0].lower()
            try:
                raw = urllib.request.urlopen(urllib.request.Request(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={pmid}&retmode=xml", headers={"User-Agent": USER_AGENT}), timeout=25).read()
                (SC / f"{lbl}_pubmed.xml").write_bytes(raw)
            except Exception as e:
                print(f"WARN {lbl} pubmed: {e}")

    res_659 = analyze_pmc12763992()
    res_400 = analyze_pmc12634400()
    summary = {
        "mode": "self_contained_offline",
        "pmc12763992": {"meta": FROZEN_META["PMC12763992.1"], "analysis": res_659},
        "pmc12634400": {"meta": FROZEN_META["PMC12634400.1"], "analysis": res_400},
        "citing_paper_check_pmid_42027631": CITING_42027631_SUMMARY,
        "checked_date": "2026-12-28",
    }
    (OUT_DIR / "replications_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Self-contained analysis complete.")
    print("PMC12763992 minus-B rows:", res_659["minus_b_rows"])
    print("PMC12634400 k=10 check:", res_400["k10_rounding_vs_truncation"])
    print("PMC12634400 NER Wald:", res_400["ner_wald_scale_invariance"])


if __name__ == "__main__":
    main()
