# Broad full-text review, records 150,001–155,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 281 flags from 82 articles, including 15 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV150000-001 through BREV150000-281.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 72 | 72 | 50 | 194 |
| Column or scale mismatch in screening | 0 | 24 | 26 | 0 | 50 |
| Plausible denominator or rounding explanation | 0 | 2 | 9 | 24 | 35 |
| Unresolved | 0 | 0 | 2 | 0 | 2 |
| Total | 0 | 98 | 109 | 74 | 281 |

Of the 82 articles, none is primarily a direct human asthma study, 23 concern respiratory or allergy topics, 45 mention asthma incidentally in the XML text and 14 are other broad matches with no asthma mention. Sixty-one articles have at least one discrepancy among the selected entries. One flagged row concerns an asthma variable ([PMC10035458](https://pmc.ncbi.nlm.nih.gov/articles/PMC10035458/) Table 1 row 15, summarized below). These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- **Primary claims (3 flags):**
  - [PMC10932005, Table 6 row 11](https://pmc.ncbi.nlm.nih.gov/articles/PMC10932005/) (BREV150000-076, 077, `Post-TAVI PVL >= moderate`): prints `B = 1.105, SE = 0.288, Wald = 11.677, Sig = 0.042, Exp(B) = 1.456 [1.106–1.792]` (`exp(1.105) = 3.019`, `GM = 1.408`, `(B/SE)^2 = 14.721 [p = 0.00012]`, `Wald = 11.677 [p = 0.00063]`). The abstract repeats `HR: 1.456, 95% C.I.: 1.106–1.792` verbatim.
  - [PMC9035511, Table 3 row 13](https://pmc.ncbi.nlm.nih.gov/articles/PMC9035511/) (BREV150000-156, `Loss of speech and movements`): prints `AOR = 0.134, 95% CI 0.270–0.660, p = 0.010` (`GM = 0.422`), repeated verbatim in both the abstract and Results body; the intended corrected value cannot be determined from the published record.
- **Secondary claims (3 flags):**
  - [PMC8190150, Table 3 row 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8190150/) (BREV150000-087, `Naming objects and fingers`): prints `β = −2.4` outside `95% CI (−1.0 to −0.09)` (`p = 0.01`); the abstract reports significantly better performance among non-pregnant women without quoting the numeric estimate.
  - [PMC10369003, Table 3 row 10](https://pmc.ncbi.nlm.nih.gov/articles/PMC10369003/) (BREV150000-152, 153, `30-day mortality`). Both reported percentages use the combined denominator of 3,769 after rounding. Within groups the risks are 149/2,642 (5.64%) and 25/1,127 (2.22%). Results repeat 3.95% and 0.66%. This affects the absolute risks. The crude odds ratio of 2.635 cannot validate the pooled estimate of 2.39.

## Asthma-variable flag in a non-asthma paper

- [PMC10035458, Table 1 row 15](https://pmc.ncbi.nlm.nih.gov/articles/PMC10035458/) (BREV150000-253, `Asthma`): prints `3 (7%)` vs `5 (12.8%)` (`n = 39` per group; `3/39 = 7.69%`) with impossible baseline `P = 1.021` (row 14 `COPD` also prints `1.011`, and unflagged row 4 `Race` prints `1.212`). Illustrative sensitivity: independent two-sided Fisher exact `p = 0.71147`; if 39 one-to-one matched pairs (pairing unknown), co-asthma overlap `j = 0..3` yields discordances `(3 − j, 5 − j)` and exact two-sided McNemar `p = 0.72656, 0.68750, 0.62500, 0.50000`. Exact underlying test cannot be recovered.

## Alternative explanations, notices and versions

- **Column and scale mismatches (50 flags)**
  - [PMC8379634](https://pmc.ncbi.nlm.nih.gov/articles/PMC8379634/) (12 flags): upper CI bound column.
  - [PMC11255387, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11255387/) (11 flags): `z-value` header displays Wald `χ² = (B/SE)²` (`11/11` match within rounding).
  - [PMC7038082](https://pmc.ncbi.nlm.nih.gov/articles/PMC7038082/) (6), [PMC10180668](https://pmc.ncbi.nlm.nih.gov/articles/PMC10180668/) (5) and [PMC9180090](https://pmc.ncbi.nlm.nih.gov/articles/PMC9180090/) (4): Phosphorus labeled `P`.
  - [PMC8871567, Tables 6–7](https://pmc.ncbi.nlm.nih.gov/articles/PMC8871567/) (3 flags, `278–280`): `95% CI` sits on the log-odds (`B`) scale rather than the `OR` scale (`B ± 1.96 × SD` aligns with printed CIs).
  - [PMC9657530](https://pmc.ncbi.nlm.nih.gov/articles/PMC9657530/) (2, peak ID `p`), [PMC8223653](https://pmc.ncbi.nlm.nih.gov/articles/PMC8223653/) (2, male/female split), [PMC9488767](https://pmc.ncbi.nlm.nih.gov/articles/PMC9488767/) (2, `P` = Probable Dengue `%`), [PMC6814049](https://pmc.ncbi.nlm.nih.gov/articles/PMC6814049/) (1, `086`, Female/Male `107/11 [90.7%]`), [PMC8755558](https://pmc.ncbi.nlm.nih.gov/articles/PMC8755558/) (1, arm pair) and [PMC8140321](https://pmc.ncbi.nlm.nih.gov/articles/PMC8140321/) (1, `Adeq Precision`).
- **Unresolved (2 flags)** in [PMC9045869, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9045869/) (223–224). Both XML versions give plain text `1.002`. Dropping the trailing 2 in four p-values gives results consistent with two-sided Fisher tests. The table mentions logistic regression and neither version identifies a superscript. A lost footnote marker remains a possibility.
- **Rounding, zero-padding and dual truncation (35 flags):**
  - Integer-rounded `.0%` zero-padding in [PMC8432016](https://pmc.ncbi.nlm.nih.gov/articles/PMC8432016/) (20 flags) and [PMC10862095](https://pmc.ncbi.nlm.nih.gov/articles/PMC10862095/) (4 flags).
  - Two-step `ROUND_HALF_UP` in [PMC10092352](https://pmc.ncbi.nlm.nih.gov/articles/PMC10092352/) (3), [PMC10250158](https://pmc.ncbi.nlm.nih.gov/articles/PMC10250158/) (1), [PMC9637014](https://pmc.ncbi.nlm.nih.gov/articles/PMC9637014/) (1), [PMC10233130](https://pmc.ncbi.nlm.nih.gov/articles/PMC10233130/) (1), [PMC8512535](https://pmc.ncbi.nlm.nih.gov/articles/PMC8512535/) (1), [PMC8786593](https://pmc.ncbi.nlm.nih.gov/articles/PMC8786593/) (1) and [PMC9520906](https://pmc.ncbi.nlm.nih.gov/articles/PMC9520906/) (1).
  - Conditional dual 2-decimal truncation in [PMC10025742, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10025742/) (`106`, `t = 0.793, df = 216 → p = 0.428648 → 0.42`; mixed rounding elsewhere in Table 3) and [PMC8845370, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8845370/) (`155`, `|t| = 0.449, df = 297 → p = 0.653759 → 0.65`, systematic across `r4, r5, r8, r9`).
- [PMC9306609, Table 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC9306609/) (033) gives `t = 0.70, p = 0.47`. Methods specify Welch for z-scores and refer to t tests for percent medians. The displayed summaries imply Welch `t = 0.7002, df = 38.17, p = 0.4880` or pooled `t = 0.7386, df = 82, p = 0.4623`. Neither conventional calculation explains the pair.
- **Other notable discrepancies:** [PMC8809128](https://pmc.ncbi.nlm.nih.gov/articles/PMC8809128/) (25 flags, negative printed P-values in Table 6 and unflagged negative OR lower CIs in Table 5), [PMC8432016](https://pmc.ncbi.nlm.nih.gov/articles/PMC8432016/) (21 confirmed, incl. 6 swapped Table 4/`T12` percentages between `IEHT` and `Standard Care`), [PMC9902348](https://pmc.ncbi.nlm.nih.gov/articles/PMC9902348/) (12), [PMC10461592](https://pmc.ncbi.nlm.nih.gov/articles/PMC10461592/) (11 intervals in upper-first order in Table 9, unlike Tables 5 and 7. All 11 still bracket the estimates), [PMC10898591](https://pmc.ncbi.nlm.nih.gov/articles/PMC10898591/) (9), [PMC8283459](https://pmc.ncbi.nlm.nih.gov/articles/PMC8283459/) (8 Kruskal-Wallis `H` in `P` column), [PMC8954767](https://pmc.ncbi.nlm.nih.gov/articles/PMC8954767/) (8), [PMC10885598](https://pmc.ncbi.nlm.nih.gov/articles/PMC10885598/) (6), [PMC8687082](https://pmc.ncbi.nlm.nih.gov/articles/PMC8687082/) (6), [PMC10902319](https://pmc.ncbi.nlm.nih.gov/articles/PMC10902319/) (`004`, `58/134` reproduces `43.28%` and `OR = 2.15`), [PMC7918251](https://pmc.ncbi.nlm.nih.gov/articles/PMC7918251/) (`271`, abstract `7.93%`, Table 2 `7.96%`, exact `30/378 = 7.9365%`) and [PMC9361267](https://pmc.ncbi.nlm.nih.gov/articles/PMC9361267/) (`137`, swapped `χ²` and `P`).
- **Erratum and comments (6 articles via PubMed; no retractions or expressions of concern):**
  - **Erratum (1 article):** [PMC6814049](https://pmc.ncbi.nlm.nih.gov/articles/PMC6814049/) (`086`, [PMC7029457](https://pmc.ncbi.nlm.nih.gov/articles/PMC7029457/), PMID 32070360, *Pediatr Rheumatol Online J* 2020-02-18) — Figure 6 legend color only; Table 1 unchanged.
  - **Comments only (5 articles):** [PMC8223653](https://pmc.ncbi.nlm.nih.gov/articles/PMC8223653/) (PMID 33986145), [PMC8755558](https://pmc.ncbi.nlm.nih.gov/articles/PMC8755558/) (PMID 36657924, 36657925, 36963897), [PMC9035511](https://pmc.ncbi.nlm.nih.gov/articles/PMC9035511/) (PMID 35865243), [PMC9755219](https://pmc.ncbi.nlm.nih.gov/articles/PMC9755219/) (PMID 36724830) and [PMC11255387](https://pmc.ncbi.nlm.nih.gov/articles/PMC11255387/) (PMID 39025516).
  - **Missing PMID (1 article):** [PMC9306609](https://pmc.ncbi.nlm.nih.gov/articles/PMC9306609/) (`033`) has no PMID in the XML header and was not queried in PubMed.
- **Second versions (4 articles in [versions.csv](../../discovery/pmc/versions.csv)):** [PMC8786593](https://pmc.ncbi.nlm.nih.gov/articles/PMC8786593/), [PMC9045869](https://pmc.ncbi.nlm.nih.gov/articles/PMC9045869/), [PMC9063242](https://pmc.ncbi.nlm.nih.gov/articles/PMC9063242/) and [PMC9102765](https://pmc.ncbi.nlm.nih.gov/articles/PMC9102765/) are table-identical between versions 1 and 2; all flagged values persist unchanged.

## Verification

Checked 29 December 2026 Eastern time against export `f7a0c0bb7baf927bd0dc12549a633c3b47728a0b`. All 82 archived version 1 XML digests match the inventory. PubMed returned records for all 81 articles carrying a PMID in the XML header. Europe PMC was unavailable and Crossref was not queried during this run because of an active rate-limit window; additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 150000 155000 broad-review-150000
```
