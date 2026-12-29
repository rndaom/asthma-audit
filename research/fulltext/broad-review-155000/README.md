# Broad full-text review, records 155,001–160,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 139 flags from 59 articles, including 14 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV155000-001 through BREV155000-139.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 25 | 34 | 16 | 75 |
| Column or scale mismatch in screening | 0 | 9 | 6 | 0 | 15 |
| Plausible denominator or rounding explanation | 0 | 22 | 19 | 6 | 47 |
| Unresolved | 0 | 0 | 2 | 0 | 2 |
| Total | 0 | 56 | 61 | 22 | 139 |

Of the 59 articles, none is primarily a direct human asthma study, 24 concern respiratory or allergy topics, 23 mention asthma incidentally in the XML text and 12 are other broad matches with no asthma mention. Forty-five articles have at least one discrepancy among the selected entries. No flagged row concerns an asthma variable. These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- **Primary claims (3 flags):**
  - [PMC9203197, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9203197/) (BREV155000-062, 063, 064, `SBPSD`, `SDBG`, `AIP`): prints mutually inconsistent `B`, `SE`, `Wald`, `OR` and `P` across all three variables (`SBPSD`: `B = 2.01, SE = 0.46, Wald = 8.12, OR = 1.30, p = 0.012` vs `exp(B) = 7.46`, `(B/SE)^2 = 19.09`; `SDBG`: `B = 0.24, SE = 0.67, Wald = 2.31, OR = 1.06, p = 0.017*` vs `p = 0.1285` from printed `Wald` and `p = 0.7202` from `(B/SE)^2 = 0.13`; `AIP`: `B = 1.72, SE = 0.47, Wald = 5.72, OR = 3.21, p = 0.025*` vs `exp(B) = 5.58`, `(B/SE)^2 = 13.39`). All three are named in the abstract as independent risk factors for cerebral small vessel disease.
- **Secondary claims (5 flags):**
  - [PMC11265714, Table 3 row 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11265714/) (BREV155000-082, `MODS`): prints `OR = 2.70` outside `95% CI [4.11, 12.62]` (`GM = 7.20`), repeated verbatim in both the abstract Results and body Results.
  - [PMC6565532, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC6565532/) (BREV155000-106, 108, `Protein Intake`, and 107, 109, `Processing Speed`): prints `OR = 0.94` for both rows (`Protein Intake`: `Estimate = +0.034, exp(B) = 1.035, 95% CI 1.01–1.06`, repeated in the abstract Results with inverted direction; `Processing Speed`: `Estimate = −0.210, exp(B) = 0.811, 95% CI 0.75–0.87`, repeated verbatim in the abstract Results).

## Alternative explanations, notices and versions

- **Column and scale mismatches (15 flags):**
  - [PMC5614689, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC5614689/) (4 flags, `052–055`): `AC` column is defined in the footnote as accuracy (`2 × SD` in CT units), not Pearson `r`.
  - [PMC8928710, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8928710/) (4 flags, `127–130`): summary statistics for variable `p` (price, yuan/dose) parsed as P values.
  - [PMC10958309, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10958309/) (3 flags, `131–133`): `Sex` formatted as female/male counts with percentage female (`13/17 [43%]`, `6/9 [40%]`, `7/8 [47%]`).
  - [PMC9247909, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9247909/) (2 flags, `002–003`): crossed `C19P-S` and `MCQ-30` `t`/`p` columns; true same-outcome pairs agree (`df = 512`).
  - [PMC10169312](https://pmc.ncbi.nlm.nih.gov/articles/PMC10169312/) (2 flags): standardized `β` extracted instead of unstandardized `B`, which sits at the CI midpoint.
- **Unresolved (2 flags):** [PMC8657378, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8657378/) (`116–117`, `Sleep Duration`): prints `β = 0.08*` outside `95% CI 0.01–0.06` in both unadjusted and Adjusted 1 columns; an unlabeled standardized `β` paired with an unstandardized CI cannot be ruled out without source output.
- **Denominator, weighting, coding and rounding explanations (47 flags):**
  - **One-sided TOST equivalence tests (8 flags):** [PMC11573337, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11573337/) (`044–051`, `df = 108`); all 8 printed P values match exact one-sided `t(108)` tail probabilities under `Equivalence testing`.
  - **Weighted percentages vs unweighted counts (7 flags):** [PMC9981874, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9981874/) (`005–011`); Methods state explicitly that unweighted counts and weighted COVID-NET percentages are reported.
  - **JMP effects coding with reversed 2-unit contrast (5 flags):** [PMC11632260, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11632260/) (`092–096`); all five consecutive categorical rows admit rounding witnesses satisfying `B`, `SE`, `Wald`, `P`, `OR` and `CI` under `exp(−2B)` and `exp(−2B ± 2 × 1.96 × SE)`, distinguishing them from `LVEF` and `BMI` (`090–091`), which fail both Wald and `OR`.
  - **Possible reporting floor at `0.001` (2 flags):** [PMC10170845, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10170845/) (`112–113`); `0.001` is the minimum printed P value across all five tables (`0` occurrences of `<0.001`), though software output is unavailable to confirm.
  - **Two-step `ROUND_HALF_UP` and truncation (25 flags):** [PMC11602853](https://pmc.ncbi.nlm.nih.gov/articles/PMC11602853/) (8), [PMC10244071](https://pmc.ncbi.nlm.nih.gov/articles/PMC10244071/) (4), [PMC9521913](https://pmc.ncbi.nlm.nih.gov/articles/PMC9521913/) (3), [PMC9586439](https://pmc.ncbi.nlm.nih.gov/articles/PMC9586439/) (2), [PMC7477797](https://pmc.ncbi.nlm.nih.gov/articles/PMC7477797/) (2), [PMC8770428](https://pmc.ncbi.nlm.nih.gov/articles/PMC8770428/) (1), [PMC9015974](https://pmc.ncbi.nlm.nih.gov/articles/PMC9015974/) (1), [PMC10101317](https://pmc.ncbi.nlm.nih.gov/articles/PMC10101317/) (1), [PMC10218787](https://pmc.ncbi.nlm.nih.gov/articles/PMC10218787/) (1, 1-dp truncation of `0.3816` to `0.3`), [PMC6565532](https://pmc.ncbi.nlm.nih.gov/articles/PMC6565532/) (1, 2-dp truncation of `1.6570` to `1.65`) and [PMC9686046](https://pmc.ncbi.nlm.nih.gov/articles/PMC9686046/) (1, `2554/27614 = 9.2489% → 9.25% → 9.3%`).
- **Other notable discrepancies:**
  - [PMC10834200, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10834200/) (074–077) gives four intervals excluding 1 alongside p-values above 0.05. Widening each limit by 0.005 gives maximum log-Wald standard errors of 0.0681, 0.0646, 0.0743 and 0.0516. Even the full cohort of 1,687 implies a minimum of 0.09739 under ordinary independent, unweighted logistic regression with an intercept. For a binary indicator, subtracting ½ leaves squared values of ¼. Each logistic weight is at most ¼, so information after adjusting for the intercept is at most n/16. The analysis population is unclear (68 events, 63 cases included). The bound assumes a unit contrast and conventional inverse-information intervals.
  - [PMC9587698, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9587698/) (`097–099`, 3 flags): Methods specify independent-samples `t` tests on two groups of `n = 80` (`df = 158`); recomputed `t = 0.10348, 0.33332, 0.28516` vs printed `0.895, 1.336, 1.537`.
  - [PMC8415932, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8415932/) (`083–084`, 2 confirmed flags): an `OR` column-label mismatch is plausible (other rows show negative values and `1.192` has symmetric `95% CI 0.562–1.822`; illustrative `t(12)` for `1.192/0.289 = 4.1246` gives `p = 0.001409` and `95% CI 0.5623–1.8217`), though actual `df` and model specification are not established because Methods reports multiple logistic regression.
  - [PMC10169312](https://pmc.ncbi.nlm.nih.gov/articles/PMC10169312/) (2 confirmed flags: negative signs on upper CI bounds `−0.18 to –3.27`, `0.07 to –0.17`), [PMC8710159](https://pmc.ncbi.nlm.nih.gov/articles/PMC8710159/) (4 confirmed, `t` shifted down one row), [PMC9279220](https://pmc.ncbi.nlm.nih.gov/articles/PMC9279220/) (4 confirmed), [PMC9586439](https://pmc.ncbi.nlm.nih.gov/articles/PMC9586439/) (4 confirmed), [PMC10500321](https://pmc.ncbi.nlm.nih.gov/articles/PMC10500321/) (`065`, swapped `p`/`χ²` rows), [PMC8757936](https://pmc.ncbi.nlm.nih.gov/articles/PMC8757936/) (`014`, duplicated CI from row above), [PMC10519982](https://pmc.ncbi.nlm.nih.gov/articles/PMC10519982/) (`137`, Table 1 `59.6%` vs Results `59.5%`) and [PMC8042381](https://pmc.ncbi.nlm.nih.gov/articles/PMC8042381/) (`139`, `118/230 [63.44]` where `118/186 = 63.44%`).
- **Comments (1 article via PubMed; no retractions, expressions of concern or errata):**
  - [PMC10958309](https://pmc.ncbi.nlm.nih.gov/articles/PMC10958309/) (PMID 38129116, *Thorax*): linked `CommentIn` DOI `10.1136/thorax-2023-221218` (no PMID in PubMed XML).
- **Second versions (1 article in [versions.csv](../../discovery/pmc/versions.csv)):** [PMC9686046](https://pmc.ncbi.nlm.nih.gov/articles/PMC9686046/) is table-identical between versions 1 and 2; `2554/27614 (9.3%)` persists unchanged.

## Verification

Checked 29 December 2026 Eastern time against export `4ae7129af85e5148393510a0a0fe2db4ce708a36`. All 59 archived version 1 XML digests match the inventory. PubMed returned records for all 59 articles. Europe PMC was unavailable and Crossref was not queried during this run because of an active rate-limit window; additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 155000 160000 broad-review-155000
```
