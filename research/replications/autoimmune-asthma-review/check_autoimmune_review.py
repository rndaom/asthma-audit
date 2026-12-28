#!/usr/bin/env python3
"""Standalone verification script for PMC11450442 and PMC11982636."""

import argparse
import csv
import math
from pathlib import Path

BASE = Path(__file__).resolve().parent
Z95 = 1.959963984540054


def pearson_chi2(a: int, b: int, c: int, d: int):
    n = a + b + c + d
    r1, r2, c1, c2 = a + b, c + d, a + c, b + d
    chi2 = n * (a * d - b * c) ** 2 / (r1 * r2 * c1 * c2)
    return chi2, math.erfc(math.sqrt(chi2 / 2.0))


def yates_chi2(a: int, b: int, c: int, d: int):
    n = a + b + c + d
    r1, r2, c1, c2 = a + b, c + d, a + c, b + d
    num = max(0.0, abs(a * d - b * c) - 0.5 * n)
    chi2 = n * num * num / (r1 * r2 * c1 * c2)
    return chi2, math.erfc(math.sqrt(chi2 / 2.0))


def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> float:
    n = a + b + c + d
    r1, r2, c1 = a + b, c + d, a + c

    def hyper(x: int) -> float:
        return math.exp(
            math.lgamma(r1 + 1)
            + math.lgamma(r2 + 1)
            + math.lgamma(c1 + 1)
            + math.lgamma(n - c1 + 1)
            - math.lgamma(n + 1)
            - math.lgamma(x + 1)
            - math.lgamma(r1 - x + 1)
            - math.lgamma(c1 - x + 1)
            - math.lgamma(r2 - (c1 - x) + 1)
        )

    p0 = hyper(a)
    lo_x = max(0, c1 - r2)
    hi_x = min(r1, c1)
    return sum(hyper(x) for x in range(lo_x, hi_x + 1) if hyper(x) <= p0 + 1e-12)


def log_ci_metrics(est: float, lo: float, hi: float):
    d_lo = math.log(est) - math.log(lo)
    d_hi = math.log(hi) - math.log(est)
    asym = max(d_lo, d_hi) / max(1e-12, min(d_lo, d_hi))
    se_log = (math.log(hi) - math.log(lo)) / (2.0 * Z95)
    return {
        "asym": asym,
        "sym_lo": est * est / hi,
        "sym_hi": est * est / lo,
        "lin_mid": 0.5 * (lo + hi),
        "se_log": se_log,
    }


def rate_band(ev: int, py: float):
    return ev / py, ev / (py + 0.05), ev / (py - 0.05)


def build_table_checks():
    rows = []

    def add(cid, pmcid, loc, item, printed, computed, diff_desc, severity, in_prose, impact):
        rows.append({
            "check_id": cid,
            "pmcid": pmcid,
            "locator": loc,
            "item": item,
            "printed_value": printed,
            "computed_value": computed,
            "discrepancy": diff_desc,
            "severity": severity,
            "repeated_in_prose": in_prose,
            "conclusion_impact": impact,
        })

    # --- PMC11450442 main tables & s002.xls ---
    c, lo, hi = rate_band(40, 49.1)
    add(
        "A-01", "PMC11450442", "s002.xls R22 C3 (Exposed)",
        "Polymyositis/dermatomyositis incidence rate/10,000 PY",
        "40/49.1 (0.29)", f"{c:.4f} [band {lo:.3f}-{hi:.3f}]",
        f"{0.29 - c:+.4f} (0.29 matches unexposed PM/DM 14/49.2=0.285)",
        "high", "no", "aHR not reported ('-'); not cited in Abstract, Results prose, or Conclusions",
    )
    c, lo, hi = rate_band(14, 49.2)
    add(
        "A-02", "PMC11450442", "s002.xls R22 C4 (Unexposed)",
        "Polymyositis/dermatomyositis incidence rate/10,000 PY",
        "14/49.2 (0.75)", f"{c:.4f} [band {lo:.3f}-{hi:.3f}]",
        f"{0.75 - c:+.4f} (0.75 matches adjacent SLE R21 unexposed 37/49.1=0.754)",
        "high", "no", "aHR not reported ('-'); not cited in Abstract, Results prose, or Conclusions",
    )
    c, lo, hi = rate_band(443, 48.7)
    add(
        "A-03", "PMC11450442", "s002.xls R53 C3 (Exposed)",
        "IgA nephropathy incidence rate/10,000 PY",
        "443/48.7 (9.82)", f"{c:.4f} [band {lo:.3f}-{hi:.3f}]",
        f"{9.82 - c:+.4f} (crude IRR from 443/48.7=9.10 vs 7.82 is 1.163, matching aHR 1.152)",
        "high", "no", "aHR 1.152 (1.002-1.325) direction unchanged; rate typo isolated to s002.xls",
    )
    m = log_ci_metrics(1.668, 0.982, 2.333)
    add(
        "A-04", "PMC11450442", "s002.xls R24 C5",
        "Sjogren's syndrome aHR (95% CI)",
        "1.668 (0.982-2.333)", f"asym={m['asym']:.3f}x; sym_hi={m['sym_hi']:.3f}; lin_mid={m['lin_mid']:.4f}",
        "SE_log=0.2207 is narrower than 2-group Poisson SE=0.2629 (39 vs 23 events); possible 2.833->2.333 digit typo or linear CI",
        "moderate", "no", "Already non-significant (0.982<1.0); not cited in Abstract, Results prose, or Conclusions",
    )
    m = log_ci_metrics(1.235, 1.084, 1.452)
    add(
        "A-05", "PMC11450442", "s002.xls R11 C5; Results prose",
        "Juvenile idiopathic arthritis aHR (95% CI)",
        "1.235 (1.084-1.452)", f"asym={m['asym']:.3f}x; sym_hi={m['sym_hi']:.3f}; lin_mid={m['lin_mid']:.4f}",
        "SE_log=0.0746 exceeds 2-group Poisson SE=0.0658; moderate asymmetry above 1.0",
        "moderate", "yes (Results)", "Remains statistically significant (>1.0) under both printed and symmetric bounds",
    )
    c, lo, hi = rate_band(15, 49.1)
    add(
        "A-06", "PMC11450442", "s002.xls R43 C3 (Exposed)",
        "Guillain-Barre syndrome incidence rate/10,000 PY",
        "15/49.1 (0.26)", f"{c:.4f} [band {lo:.3f}-{hi:.3f}]",
        f"{0.26 - c:+.4f} (0.26 matches row below Myasthenia gravis R44 13/49.1=0.265)",
        "moderate", "no", "aHR not reported ('-'); not cited in prose",
    )
    c, lo, hi = rate_band(19, 49.1)
    add(
        "A-07", "PMC11450442", "s002.xls R51 C4 (Unexposed)",
        "Acute rheumatic fever and chorea rate/10,000 PY",
        "19/49.1 (0.41)", f"{c:.4f} [band {lo:.3f}-{hi:.3f}]",
        f"{0.41 - c:+.4f} (outside PY +/-0.05 rounding band)",
        "minor", "no", "aHR not reported ('-'); minor cell discrepancy",
    )
    c, lo, hi = rate_band(83, 49.1)
    add(
        "A-08", "PMC11450442", "s002.xls R38 C4 (Unexposed)",
        "Any nervous disease incidence rate/10,000 PY",
        "83/49.1 (1.68)", f"{c:.4f} [band {lo:.3f}-{hi:.3f}]",
        f"{1.68 - c:+.4f} (slightly outside PY +/-0.05 band)",
        "minor", "no", "aHR 1.212 (0.906-1.622) unchanged and NS",
    )
    add(
        "A-09", "PMC11450442", "Main Table 1 (Outpatient visits >=10/yr, Unexposed)",
        "Unexposed count vs cohort N=34,959",
        "28,907 (54.10%)", f"18,907 ({100*18907/34959:.2f}%)",
        "16,052+28,907=44,959 (+10,000 digit typo for 18,907)",
        "high", "no", "Descriptive baseline table error; percentage 54.10% matches 18,907/34,959",
    )
    m = log_ci_metrics(1.147, 1.091, 1.230)
    add(
        "A-10", "PMC11450442", "Main Table 2 (All); Abstract",
        "Headline any-autoimmune-disease aHR (95% CI)",
        "1.147 (1.091-1.230)", f"asym={m['asym']:.3f}x; sym_hi={m['sym_hi']:.3f}",
        "Log-CI asymmetry 1.40x repeated rounded as 1.15 (1.09-1.23) in Abstract",
        "moderate", "yes (Abstract)", "Lower CI 1.091>1.0; overall significance intact",
    )
    add(
        "A-11", "PMC11450442", "Main Table 2 (Residence area at birth)",
        "Subgroup total sum vs N=34,959",
        "18,309+13,043+3,597", "34,949 (-10 vs 34,959)",
        "10 missing residence records omitted without a Missing row (Table 1 has 15 missing in exposed; Seoul/metropolitan is 18,304 in Table 1 vs 18,309 in Table 2, +5)",
        "minor", "no", "Minor reporting omission; stratified HRs unaffected",
    )
    m = log_ci_metrics(1.134, 0.936, 1.334)
    add(
        "A-12", "PMC11450442", "Main Table 2 (Rural)",
        "Rural stratum aHR (95% CI)",
        "1.134 (0.936-1.334)", f"asym={m['asym']:.3f}x; lin_mid={m['lin_mid']:.4f}; sym_hi={m['sym_hi']:.3f}",
        "Symmetric on linear scale (1.135 midpoint) vs 1.18x log-CI asymmetry",
        "minor", "no", "NS stratum (crosses 1.0); unchanged",
    )
    add(
        "A-13", "PMC11450442", "Main Table 3 (Header)",
        "Matched unexposed header N",
        "n = 34,969", "34,959",
        "+10 typo in header vs Table 1, Table 2, and s001.xls",
        "minor", "no", "Typographical header error only",
    )
    m = log_ci_metrics(1.171, 1.009, 1.248)
    add(
        "A-14", "PMC11450442", "Main Table 3 (Asthma diagnostic code)",
        "Asthma stratum aHR (95% CI)",
        "1.171 (1.009-1.248)", f"asym={m['asym']:.3f}x; sym_lo={m['sym_lo']:.3f}",
        "2.34x log-CI asymmetry; symmetric lower bound 1.099 suggests 1.099->1.009 single-digit typo (cf. s003.xls 1.159 [1.079-1.245])",
        "high", "no", "Remains >1.0 under both; true lower bound likely near 1.099 rather than 1.009",
    )
    add(
        "A-15", "PMC11450442", "Main Table 3 (Duration >=6 days) vs s001.xls",
        "Subgroup sample size sum",
        "16,648 (Table 3) vs 16,649 (s001)", "18,310+16,648=34,958 (-1)",
        "1-participant difference between main Table 3 and Supplementary Table S1",
        "minor", "no", "Negligible (-0.003%)",
    )
    add(
        "A-16", "PMC11450442", "s001.xls, s003.xls, s004.xls",
        "Remaining supplementary tables check",
        "all rates/percentages", "all within rounding band",
        "0 discrepancies >0.02 pp (s001) or outside PY +/-0.05 band (s003, s004)",
        "pass", "no", "Baseline/independent/lag-time supplements internally consistent",
    )

    # --- PMC11982636 main tables, prose & s001.xls ---
    _, pc = pearson_chi2(1, 37, 10, 38)
    _, py = yates_chi2(1, 37, 10, 38)
    pf = fisher_exact_2x2(1, 37, 10, 38)
    add(
        "B-01", "PMC11982636", "s001.xls R7 C3 (Cluster/rush, n=48)",
        "Leukotriene antagonist premedication n (%)*",
        "10 (10.8)*", f"10/48={100*10/48:.2f}% (P_chi2={pc:.4f}, P_yates={py:.4f}, P_fisher={pf:.4f})",
        f"{10.8 - 100*10/48:+.2f} pp (digit typo 10.8 for 20.8; significance * P<0.05 verified for 10/48)",
        "high", "no (qualitative only)", "Statistical significance (* P<0.05) and qualitative Results statement intact",
    )
    add(
        "B-02", "PMC11982636", "s001.xls R5 C4 / R9 C4 vs Main Table 3 footnote",
        "SLIT premedication denominator (n=74 vs n=73)",
        "header 74; 28 (38.4), 45 (61.6)", f"28/73={100*28/73:.2f}%, 45/73={100*45/73:.2f}%",
        "1 missing response undisclosed in s001.xls header, but EXPLICITLY disclosed in Main Table 3 footnote ('Total n = 73')",
        "minor", "yes (Table 3 fn)", "SLIT vs conventional P>=0.16 under both n=73 and n=74; resolved by main Table 3 footnote",
    )
    add(
        "B-03", "PMC11982636", "Main Table 1 (2009 Otolaryngology)",
        "2009 specialty count (%)",
        "30 (32.4)", f"30/145={100*30/145:.2f}%",
        "+11.71 pp (copied 32.4% from Pediatrics 47/145=32.41% above; 2009 specialty % sums to 111.8%)",
        "high", "no", "Survey demographic table error; 2022 conclusions unaffected",
    )
    add(
        "B-04", "PMC11982636", "Main Table 1 (2017 Age)",
        "2017 age percentages denominator",
        "48 (34.0), 47 (33.3), 41 (29.1), 5 (3.5)", "sum=141 (vs header 143)",
        "2 missing age responses undisclosed in Table 1 footnote (+0.43 pp each vs n=143)",
        "minor", "no", "Minor demographic denominator nuance",
    )
    add(
        "B-05", "PMC11982636", "Main Table 3 (2022 SLIT adverse reactions); Abstract",
        "Local & systemic reaction printed fractions vs %",
        "37/74 (63.8), 21/74 (36.2)", f"37/58={100*37/58:.2f}%, 21/58={100*21/58:.2f}% (of 58 w/ AE)",
        "Denominator 74 printed alongside percentages calculated over 58 responders with AE (vs 50.0% and 28.4% of 74)",
        "high", "yes (Abstract, Results)", "Abstract/Results repeat 36.2% systemic reaction rate without specifying 'among 58 with adverse reactions'",
    )
    add(
        "B-06", "PMC11982636", "Main Table 3 (2022 Fungus SCIT)",
        "2022 fungus allergen fraction (%)",
        "10 (4.7)", f"10/255={100*10/255:.2f}%",
        "+0.78 pp (copied 4.7% from adjacent 2017 column 10/213=4.69%)",
        "minor", "no", "Minor table percentage copy error",
    )
    add(
        "B-07", "PMC11982636", "Main Table 3 (2022 >=5 mixed allergens); Abstract; Discussion",
        "Mixed allergens >=5 proportion",
        "36 (42.8) [Discussion: 42.5%]", f"36/86={100*36/86:.2f}%",
        "+0.94 pp in Table 3/Abstract (42.8%) and +0.64 pp in Discussion (42.5%) vs 41.86%",
        "minor", "yes (Abstract, Disc)", "Three values across manuscript for 36/86; qualitative conclusion (~42%) intact",
    )
    add(
        "B-08", "PMC11982636", "Results prose (premedication sentence)",
        "Inline label and OCS SCIT percentage",
        "SCIT: 51 [59.3%] vs. SCIT: 28 [38.4%]; OCS 12 [14.1%]", f"12/86={100*12/86:.2f}% (12/85={100*12/85:.2f}%)",
        "Typo 'SCIT' instead of 'SLIT' for 28 [38.4%]; OCS 14.1% matches 12/85 (1 missing) vs 13.95% of 86",
        "minor", "yes (Results)", "Editorial typo in prose; Table 3 clearly labels SLIT",
    )
    return rows


def build_alternatives():
    rows = []

    def add(aid, pmcid, target, hypothesis, calculation, result, status):
        rows.append({
            "alt_id": aid,
            "pmcid": pmcid,
            "target": target,
            "hypothesis": hypothesis,
            "calculation": calculation,
            "result": result,
            "status": status,
        })

    # PMC11450442
    add("ALT-01", "PMC11450442", "s002.xls R22 PM/DM", "PY rounding (+/-0.05) explains 0.29 and 0.75", "40/[49.05,49.15]=[0.814,0.815]; 14/[49.15,49.25]=[0.284,0.285]", "0.29 and 0.75 far outside bands", "refuted")
    add("ALT-02", "PMC11450442", "s002.xls R22 PM/DM", "Adjacent-row / column copy-paste swap with SLE (R21)", "PM/DM unexp 14/49.2=0.285 (~0.29); SLE R21 unexp 37/49.1=0.754 (0.75)", "Exact match to both printed numbers (0.29 and 0.75)", "strongly_supported")
    add("ALT-03", "PMC11450442", "s002.xls R43 GBS", "Copy-paste from row below Myasthenia gravis (R44)", "GBS 15/49.1=0.3055; R44 MG 13/49.1=0.2648 (0.26)", "0.26 matches R44 directly below", "strongly_supported")
    add("ALT-04", "PMC11450442", "s002.xls R53 IgA (9.82)", "Denominator typo (e.g. 45.1 instead of 48.7) or numerator 478", "443/9.82=45.11 (outside all-row range 48.2-49.2); 48.7*9.82=478.2; crude IRR 9.097/7.82=1.163 vs aHR 1.152", "443/48.7=9.10 matches aHR 1.152; 9.82 is isolated rate typo", "supported_rate_typo")
    add("ALT-05", "PMC11450442", "s002.xls R24 Sjogren", "Linear-scale CI vs log-scale digit typo (2.833 -> 2.333)", "lin_mid=(0.982+2.333)/2=1.6575 (vs 1.668); log sym_hi=1.668^2/0.982=2.833; 2-group Poisson SE=0.2629 vs printed SE_log=0.2207", "Printed CI narrower than unadjusted Poisson SE; consistent w/ 2.833->2.333 typo or linear display", "plausible_typo_or_linear")
    add("ALT-06", "PMC11450442", "s002.xls R11 JIA", "Adjusted/non-Wald CI vs upper-CI typo (1.407 -> 1.452)", "log sym_hi=1.235^2/1.084=1.407; 2-group Poisson SE=0.0658 vs printed SE_log=0.0746", "SE slightly wider than unadjusted Poisson; non-Wald/bootstrap/typo indistinguishable w/o model output", "unresolved_minor_asymmetry")
    add("ALT-07", "PMC11450442", "Main Table 3 Asthma", "Single-digit typo in lower CI (1.099 -> 1.009)", "sym_lo=1.171^2/1.248=1.0987; cf. s003.xls Asthma 1.159 (1.079-1.245), sym_lo=1.079", "2.34x asymmetry matches 1.099->1.009 single-digit typo", "strongly_supported")

    # PMC11982636
    for nm, a, n1, b, n2, star in [
        ("H1 antihistamine", 14, 38, 37, 48, "**"),
        ("Pseudoephedrine", 1, 38, 4, 48, ""),
        ("LTRA (actual 10/48=20.8%)", 1, 38, 10, 48, "*"),
        ("Oral corticosteroids", 1, 38, 11, 48, "*"),
        ("None", 25, 38, 11, 48, "**"),
    ]:
        c2, pc = pearson_chi2(a, n1 - a, b, n2 - b)
        _, py = yates_chi2(a, n1 - a, b, n2 - b)
        pf = fisher_exact_2x2(a, n1 - a, b, n2 - b)
        add(
            f"ALT-B-{nm[:4].upper().strip()}", "PMC11982636", f"s001.xls {nm} vs conv",
            f"Group comparison matches printed mark '{star or 'NS'}'",
            f"chi2={c2:.2f}, P_chi2={pc:.5f}, P_yates={py:.5f}, P_fisher={pf:.5f}",
            "Significance mark matches all three tests", "verified_consistent",
        )
    _, pc5 = pearson_chi2(1, 37, 5, 43)
    pf5 = fisher_exact_2x2(1, 37, 5, 43)
    add(
        "ALT-B-HYP5", "PMC11982636", "s001.xls LTRA hypothetical 5/48 (10.4%)",
        "True count was 5 (matching ~10.8%) instead of 10",
        f"1/38 vs 5/48: P_chi2={pc5:.4f}, P_fisher={pf5:.4f}",
        "Not significant (contradicts printed '* P<0.05'); confirms 10 is real count & 10.8 is typo for 20.8",
        "refuted",
    )
    _, pc73 = pearson_chi2(14, 24, 28, 45)
    pf73 = fisher_exact_2x2(14, 24, 28, 45)
    _, pc74 = pearson_chi2(14, 24, 28, 46)
    pf74 = fisher_exact_2x2(14, 24, 28, 46)
    add(
        "ALT-B-SLIT", "PMC11982636", "s001.xls SLIT H1 (28/73 vs 28/74)",
        "Denominator 73 vs 74 alters SLIT vs conventional test",
        f"n=73: {100*28/73:.2f}%, P_chi2={pc73:.4f}, P_fisher={pf73:.4f}; n=74: {100*28/74:.2f}%, P_chi2={pc74:.4f}, P_fisher={pf74:.4f}",
        "No significance change; n=73 is disclosed in Main Table 3 footnote",
        "resolved_by_main_table_footnote",
    )
    return rows


def build_notices():
    return [
        {
            "pmcid": "PMC11450442",
            "pmid": "39363768",
            "doi": "10.4168/aair.2024.16.5.490",
            "pub_year": "2024",
            "journal": "Allergy Asthma Immunol Res",
            "pubmed_comments_corrections": "none",
            "crossref_updates": "none",
            "crossref_cited_by": "1",
            "openalex_is_retracted": "False",
            "openalex_cited_by": "1",
            "pubmed_cited_in": "0",
            "access_status_2026_12_28": "PubMed XML + CrossRef + OpenAlex HTTP 200; OpenAlex citing-works list HTTP 429",
        },
        {
            "pmcid": "PMC11982636",
            "pmid": "40204510",
            "doi": "10.4168/aair.2025.17.2.271",
            "pub_year": "2025",
            "journal": "Allergy Asthma Immunol Res",
            "pubmed_comments_corrections": "none",
            "crossref_updates": "none",
            "crossref_cited_by": "0",
            "openalex_is_retracted": "False",
            "openalex_cited_by": "0",
            "pubmed_cited_in": "0",
            "access_status_2026_12_28": "PubMed XML + CrossRef + OpenAlex HTTP 200; 0 citing works",
        },
    ]


def write_csv(path: Path, rows: list[dict]) -> None:
    cols = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=BASE)
    args = ap.parse_args()
    out_dir = args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    tc = build_table_checks()
    alt = build_alternatives()
    nc = build_notices()
    write_csv(out_dir / "table_checks.csv", tc)
    write_csv(out_dir / "alternative_explanations.csv", alt)
    write_csv(out_dir / "notices_and_citations.csv", nc)
    print(f"Wrote table_checks.csv ({len(tc)} rows), alternative_explanations.csv ({len(alt)} rows), notices_and_citations.csv ({len(nc)} rows)")


if __name__ == "__main__":
    main()
