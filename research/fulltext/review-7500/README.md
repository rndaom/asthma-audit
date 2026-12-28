# Full-Text Numerical Audit Review (Rows `7501..10000`: `28` Articles, `90` Items)

Check date: `2026-12-28`
Input: 1-based data rows **`7501..10000`** of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **28** unique flagged documents containing **90** exact candidates (**85** `flags` + **5** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**90** rows, exact **25** columns matching `review-2500` and `review-5000`; `28/28` S3 OA XMLs **`sha256_verified = true`**; exact `90/90` closure; `0` scripts or raw XMLs outside local cache; `0` patient-identifying data).

---

## 1. Verdict Summary (`90` Items across `28` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **56** | `36` `direct_asthma`, `16` `adjacent_respiratory_or_allergy`, `4` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **15** | `11` `direct_asthma`, `4` `adjacent_respiratory_or_allergy` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **10** | `8` `direct_asthma`, `2` `adjacent_respiratory_or_allergy` |
| `indeterminate_requires_raw_data_or_source` | **9** | `9` `direct_asthma` |
| **Total** | **90** | Exact `90 / 90` closure (`85` `flags` + `5` `pairs`) |

**Document & present-version status (`28 / 28` articles):**
- Unique documents by relevance: `18` `direct_asthma`, `8` `adjacent_respiratory_or_allergy`, `2` `incidental_mention`; **22 / 28** documents have at least one `confirmed_numerical_or_table_error`.
- All **28 / 28** PMCIDs appear in committed [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and **0 / 28** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **0 / 28** articles carry PubMed `CommentsCorrectionsList` notices or Crossref `updated-by` records in this snapshot.
- **Cross-track overlap:** Only **`PMC11589639`** overlaps earlier audits ([`../../abstracts/crosswalk.csv`](../../abstracts/crosswalk.csv), [`../../abstracts/probabilities/README.md`](../../abstracts/probabilities/README.md), [`../../abstracts/probabilities/followup.csv`](../../abstracts/probabilities/followup.csv)).

---

## 2. Highlighted Verified Discrepancies (`56` Confirmed Items)

- **Impossible correlation values (`|r| > 1`):**
  - **`PMC11589639.1`** (`REV7500-48..53`, `direct_asthma`, Tables 1–3; overlaps `abstracts/probabilities/`): all 6 pairwise `r` values exceed `[-1, 1]` (`15.621`, `9.581`, `4.027`, `17.316`, `2.811`, `4.137`).
- **Mislabeled regression columns / mixed OR & log-odds scales:**
  - **`PMC12163962.1`** (`REV7500-19..23`, `direct_asthma`, Table 3): exponentiated `OR` values appear under `b` (`3.091`, `4.874`, `56.021`, `31.518`, `267.473`), and 3 `SE` cells print `log(OR)` (`1.584`, `4.026`, `3.451` vs CI-implied SEs `1.174`, `1.243`, `1.167`).
  - **`PMC11396512.1`** (`REV7500-54..55`, `direct_asthma`, Tables 4–5): exponentiated `OR` paired with log-odds `95% CI` (`1.169 [0.001; 0.311]`, `1901.34 [0.200; 14.901]`).
- **Estimate/CI/SE/p inconsistencies & negative p-values:**
  - **`PMC11353067.1`** (`REV7500-60..63`, `direct_asthma`): Hispanic mortality prints `p=0.001` despite `95% CI 0.25–1.17`; Table 4 charges place point estimates outside bounds (`Age 287.6 [8651.03–294.52]`, `Obesity 1327.82 [2076.69–1550.53]`, `Dyslipidemia 523.41 [1392.07–1768.45]`).
  - **`PMC11304893.1`** (`REV7500-64..67`, `direct_asthma`): Cox `SE` conflicts with `z`/`HR CI`/`p` on 3 rows; `REV7500-66..67` print `z=-2.140, p=.032` vs `b/SE=-1.693 (p=0.091)`.
  - **`PMC11252059.1`** (`REV7500-80..82`, `direct_asthma`): 3 impossible CIs (`(0.86, 0.098)`, `(0.92, 0.099)`, `(0.33, 0.074)` with upper < lower < OR).
  - **`PMC11243052.1`** (`REV7500-88..90`, `direct_asthma`): 3 negative values printed under `p =` (`-0.062`, `-0.199`, `-0.018`).
  - **`PMC11450276.1`** (`REV7500-35..36`, `adjacent_respiratory_or_allergy`): missing leading decimals in LCLs (`039`, `027`).
- **Denominator, swap, & percentage errors:**
  - **`PMC11331196.1`** (`REV7500-84..86`, `direct_asthma`): `1,608/1,228 (58.22%)` matches `1,608/2,762`; `248/509 (48.91%)` and `349/509 (68.84%)` match `N=507`.
  - **`PMC11503285.1`** (`REV7500-28..31`, `adjacent_respiratory_or_allergy`, Table 1): GOLD `%` errors (`9/23 [21.7%]`, `6/17 [11.7%]`, `14/23 [4.3%]`, `11/17 [11.7%]`).
  - **`PMC11761874.1`** (`REV7500-14..15`, `direct_asthma`, Table 1): swapped Total ethnicity `%` (`110/142 [23%]`, `32/142 [77%]`).

---

## 3. Parser False Positives (`15`), Benign (`10`), & Indeterminate (`9`) Highlights

- **Parser false positives (`15`):** `11` binary split cells (`a/b` read instead of `a/(a+b)%`) across `PMC11818261.1` (`2`), `PMC11669626.1` (`2`), `PMC11503285.1` (`3`), and `PMC11804310.1` (`4`); `3` Table 1 column-`n` mismatches in `PMC11348961.1` (`34/70`, `38/120`, `26/49`); `1` `chi2(1)=0.017` under a shared `t` header in `PMC11387398.1`.
- **Benign (`10`):** `PMC12703613.1` (`REV7500-01..02`, exact Student `t(df=17)` p-values `0.00841` and `0.00149` for 18 SNPs); `PMC11406832.1` (`3` rows printing `P=0.001` without `<`); `PMC11791365.1` (`1`) and `PMC11503285.1` (`2`) total-cohort denominators; `PMC11331196.1` (`2` rounding gaps `<= 0.05` pp).
- **Indeterminate (`9`):** All `9` are in `PMC11348961.1` (`REV7500-68..70`, `72..73`, `75..76`, `78..79`), where parser denominators were misread (`col n` = `121`, `113`, `70`, `60`, `120`, `49`), yet recomputed percentages still differ slightly from printed values without raw participant/missingness data.
