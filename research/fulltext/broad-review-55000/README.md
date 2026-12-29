# Broad Full-Text Numerical Audit Review (Rows `55001..60000`: `64` Articles, `220` Items)

Check date: `2026-12-28`
Input: 1-based data rows `55001..60000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **64** unique flagged documents and **220** exact candidates (**192** `flags` + **28** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**220** rows, `BREV55000-001`..`BREV55000-220`, exact **25** columns matching `review-2500`–`broad-review-50000`; `64/64` S3 OA `.1` XMLs `sha256_verified = true`; exact `220/220` closure; zero patient-identifying data).

## 1. Verdict Summary (`220` Items across `64` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **159** | `103` `adjacent_respiratory_or_allergy`, `30` `non_asthma_broad`, `26` `incidental_mention` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **33** | `18` `adjacent_respiratory_or_allergy`, `11` `non_asthma_broad`, `4` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **28** | `18` `adjacent_respiratory_or_allergy`, `10` `incidental_mention` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **220** | Exact `220 / 220` closure (`192` `flags` + `28` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `220 / 220` exact closure):**
- `tier1_title_abstract_keyword_table`: **`55`** (`25.0%`)
- `tier2_body_high_signal`: **`79`** (`35.9%`)
- `tier3_incidental_or_reference_only`: **`86`** (`39.1%`)

**Cumulative `broad` context (`1..60,000`):** Across all `60,000` screened broad records (`626` flagged articles, `2,427` items; `T1 = 1,043`, `T2 = 712`, `T3 = 672`; `discrepancy = 1,298`, `explanation = 370`, `parser = 752`, `unresolved = 7`; `485` articles with confirmed discrepancies), **`3 / 626` (`0.48%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`64 / 64` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`PMC10967314.1` mentions equine asthma in passing regarding alfalfa forage and remains `incidental_mention`), `31` `adjacent_respiratory_or_allergy`, `20` `non_asthma_broad`, `13` `incidental_mention`. **52 / 64** documents carry at least one `confirmed_numerical_or_table_error` (`27` `adjacent_respiratory_or_allergy`, `16` `non_asthma_broad`, `9` `incidental_mention`).
- `affects_conclusion`: **`yes = 1`** (`BREV55000-019`, `PMC13433181.1`, upgraded during verification), `no = 191`, plus `28` qualified `no_*` labels (`no_descriptive_table_1_only = 12`, `no_erratum_or_minor_mismatch = 9`, `no_minor_table_rounding = 2`, `no_ci_upper_typo = 2`, `no_dropped_minus_sign_b = 1`, `no_dropped_decimal_ci = 1`, `no_se_decimal_shift = 1`).
- **PMC version inventory & notices (`64 / 64`):** All **64 / 64** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **2 / 64** carry published errata in PubMed (`PMC11631434.1`: `ErratumIn PMID:40889267`; `PMC12323303.1`: `ErratumIn PMID:41379779`, `doi:10.1128/spectrum.03919-25`, Crossref `2025-12-11`).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations report factual numerical conflicts without attributing intent and remain conditional where raw data or software output are absent:

- **`PMC13433181.1`** (`9` confirmed, **`yes = 1`**, `non_asthma_broad`, *Frontiers in Cardiovascular Medicine* 2026): Table 4 (`Multivariate analysis`) `Coronary stenosis` prints `B = 0.816` (missing minus sign vs `OR = 0.442`), `SE = 0.643`, `Wald = 1.613`, `P = 0.024`, `95% CI = 0.125–1.558`. Both `Wald = 1.613` and `(0.816/0.643)^2 = 1.611` yield **`p = 0.204`** (`>0.05`) and the CI crosses `1.0`, yet `Conclusions` explicitly cites coronary artery stenosis as an independent risk factor for MACE (`BREV55000-019` upgraded `no` → `yes`). Other Table 3–4 errors include `Smoking SE = 0336` (`P = 0.005` vs `Wald p = 0.015`), `MAS OR = 15.235` vs `exp(2.775) = 16.039` and `5.569` vs `6.417`, `PB OR = 9.967` vs `exp(2.994) = 19.965`, and `CACS` Wald `p` mismatches.
- **`PMC11869749.1`** (`29 / 29` confirmed, `adjacent_respiratory_or_allergy`, *BMC Sports Sci Med Rehabil* 2025): Systemic sign-inversion and dash-fusion error across Tables 2–3 `Mean Difference (95% CI)` cells (`19` match `(-lo+hi)/2`, `7` match `(-lo-hi)/2`, `1` reversed `17.19 [19.60–14.78]`, `1` offset `1.80 [-3.93–0.22]`), plus `BREV55000-204` (`QF R`: `13.70 [-7.34–0.25]`) duplicating the adjacent control-group CI verbatim.
- **`PMC10926337.1`** (`18 / 18` confirmed, `adjacent_respiratory_or_allergy`, *Indian Journal of Anaesthesia* 2024): Systemic sign-flipped `95% CI` relative to `Mean difference` across Tables 2–3 (`14` rows, e.g., `1h HR: -10.8 [3.8, 17.8]`, `24h PF: -54.4 [2.4, 106.5]`), plus `4` mismatched/reversed CIs (`-10.6 [.8, 6.7]`, `-0.4 [-1.4, -2.1]`, `0.4 [4.6, 6.6]`, `-30.7 [-21.2, 82.6]`).
- **`PMC10299627.1`** (`10` confirmed, `adjacent_respiratory_or_allergy`, *Journal of Clinical Medicine* 2023): Table 1 `n/N` vs `%` mismatches including numerators copied directly as percentages (`66/70 [66%]` vs `94.3%`; `61/90 [61%]` vs `67.8%`).
- **`PMC11631434.1`** (`9` confirmed, **`ErratumIn PMID:40889267`**, `incidental_mention`, *European Journal of Public Health* 2024): Table 2 and Table 3 are duplicated verbatim in the XML (`16` identical rows), with slight `exp(Est)`/`Est/SE` divergence across all `9` flagged rows.
- **`PMC12517234.1`** (`8` confirmed, `adjacent_respiratory_or_allergy`): All `8` Table 1 cytology percentages fall `0.026..0.464 pp` below exact `n/N` (e.g., `41/62 [65.85%]` vs `66.13%`, `50/69 [72.00%]` vs `72.46%`).
- **`PMC10637481.1`** (`7` confirmed `t_pairs`, `incidental_mention`, *Medicine* 2023) and **`PMC12993302.1`** (`7` confirmed `t_pairs`, `adjacent_respiratory_or_allergy`, *BMJ Open Respiratory Research* 2026): In `PMC10637481.1`, all `7` baseline `t`/`p` pairs disagree (e.g., `t = 0.001, p = .622` vs `0.999`). In `PMC12993302.1`, while unflagged `*`/`†`/`‡` pairwise contrast rows match `chi2(1)` / `F(1, df)`, all `7` flagged rows disagree with both `t` and `chi2(1)` (e.g., `0.191 vs p = 0.352`, `0.216 vs p = 0.113`).
- **`PMC11974629.1`** (`4` confirmed, `adjacent_respiratory_or_allergy`): `15/82 (12.3% vs 18.3%)`, `52/82 (65.0% vs 63.4%)`, `0/82 (7.3%)` copying `Asthma 6/82 (7.3%)`, and `Asthma 2/40 (10.00% vs 5.00%)`.
- **Additional standout confirmed findings:** `PMC11688030.1` (`3`: Table 3 univariate efficacy `P = .033/.038/.031` vs `B/SE p = 0.090/0.104/0.230`; `OR = 1.272` below CI low `1.274`), `PMC11426081.1` (`3` `t_pairs`: `t = 1.93, P = 0.04 vs 0.054`; `t = 0.15, P = 0.04 vs 0.881`), `PMC11050246.1` (`3`: CI vs `p` contradictions including `0.9981 [0.9969–0.9994], p = 0.1382` and `1.0030 [0.9987–1.0074], p = 0.0012`), `PMC13283063.1` (`3` `t_pairs`), `PMC13588889.1` (`2` `t_pairs`), `PMC11903986.1` (`2`: `1.073 [1.034–1.061]`; `aOR = 0755`), `PMC13318602.1` (`2`), `PMC10621933.1` (`2`), `PMC11395368.1` (`2`), `PMC11311903.1` (`2`), `PMC10758306.1` (`2`), `PMC12323303.1` (`ErratumIn PMID:41379779`: `LDH OR = 1.01` vs `exp(0.02) = 1.020`), `PMC13406601.1` (`SE = 1.755` 10× shift), `PMC13365476.1` (`AOR = 10.4 [0.42–2.54]`), `PMC12831458.1` (`P = 1.383`), and `PMC11812576.1` (reciprocal `OR = 2.17` vs `exp(-0.781) = 0.458`).
- **Parser false positives (`28`):** `PMC12610859.1` (`12`: `survivors/deceased [mortality %]` matches `b/[a+b]`), `PMC11953353.1` (`7`: standardized `beta` vs unstandardized `B` CI), `PMC12650495.1` (`3`: allele splits), `PMC10967314.1` (`3`: row `"P"` is serum phosphorus), `PMC11529657.1` (`2`: yes/no splits), and `PMC13380558.1` (`1`).
- **Benign (`33`):** `PMC9986756.1` (`9`: `est/se` rounding), `PMC11767602.1` (`6`: 2-dp ceiling rounding), `PMC11220266.1` (`3`), `PMC10092286.1` (`3`), `PMC11967499.1` (`3`), `PMC11012912.1` (`2`), `PMC12619325.1` (`2`), and `5` single-item cases.
