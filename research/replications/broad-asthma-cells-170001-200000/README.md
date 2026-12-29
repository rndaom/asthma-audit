# Clinical asthma variables in broad records 170,001–200,000

Six of 986 flags in 341 articles refer to a separate clinical asthma variable. Two show discrepancies, two fit a plausible rounding convention and two reflect a misreading of paired counts. The [six cells](evidence.csv) come from five studies. None primarily investigates asthma. This selection extends the [earlier review](../broad-asthma-cells-100001-170000/README.md) and preserves the decisions in the [six screening batches](../../fulltext/broad/reviewed.csv). It excludes wheezing alone, combined diagnoses and unflagged rows. The counts describe selected flags only.

## Two discrepancies

- **[Spine surgery, Table 1 row 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC10982919/).** The asthma coefficient of +0.28 implies an odds ratio of 1.323 for a positive unit contrast. The reported OR is 0.75 (0.64–0.88). Reversing the sign alone gives 0.756, rounding to 0.76. Allowing for rounding, −0.284 with SE 0.080 gives 0.753 (0.644–0.881) and P = 0.000385, matching the displayed OR, limits and P at printed precision. The [full review](../../fulltext/broad-review-170000/README.md) found this pattern in all six rows with OR below one. A missing sign or opposite contrast is possible. The crude OR from 358/3,182 and 14,019/154,482 is 1.270. It cannot establish the adjusted association in the mixed effects regression. Asthma is absent from Tables 2–4.
- **[Anaphylaxis, Table 1 row 10](https://pmc.ncbi.nlm.nih.gov/articles/PMC4274465/).** Results repeats the table’s 10.2% asthma history. The fraction 137/1,411 gives 9.71%, a difference of 0.49 percentage points. With the numerator fixed, denominators from 1,337 to 1,349 would round to 10.2%. With the denominator fixed, only 144 cases would do so. The denominator varies across diagnoses. These alternatives do not establish a correction or a change in the paper’s main findings.

## Rounding and column layout

- **[Mallampati score, Table 1 row 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC9181244/).** Group III has 3/78, or 3.8462%. Rounding to 3.85% and then half up to tenths gives 3.9%. The [batch review](../../fulltext/broad-review-190000/README.md) records mixed rounding across tables. Counts of 6/69, 3/57, 3/78 and 28/289 sum to 40/493 and give Pearson χ² = 3.519 (3 df), P = 0.318, consistent with 0.32.
- **[Sleep apnoea, Table 5 row 13](https://pmc.ncbi.nlm.nih.gov/articles/PMC7487348/).** Among women on CPAP, 10/81 gives 12.3457%, which rounds to 12.35% and then 12.4%. For men versus women, Pearson P = 0.0140 on CPAP (35/650 versus 10/81) and 0.1060 off CPAP (8/179 versus 5/47). Pooling sexes gives P = 0.8241 for 45/731 versus 13/226. All reproduce the printed P values at two decimals and exceed the footnote threshold of 0.05/12. These denominators are the row counts, smaller than the header totals.
- **[Experimental and validation groups, Table 1 row 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC10414638/).** Both cells give zero men and two women. The slash separates these counts. Using the two group totals gives 2/60 and 2/30, matching 3.3% and 6.7%.

## Verification and limits

The [script](check.py) compares the selected flags with their original reviews and checks the calculations. The PubMed checks on 29 December 2026 found no linked correction or retraction for these five articles. Each had one listed XML version. These checks cannot rule out changes elsewhere. The calculations use published counts, uncorrected Pearson tests and conventional log-Wald intervals as indicated. They cannot recover missing observations or fitted coefficients.

Run from the repository root. Adding `--xml DIR` checks the five archived version 1 XML hashes and selected cells in a local directory containing the corresponding files.

```sh
python3 -B research/replications/broad-asthma-cells-170001-200000/check.py
```
