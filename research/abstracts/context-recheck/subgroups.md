# Rechecking 40 subgroup estimates against aggregate counts

Checked 29 December 2026. The [allergic asthma meta-analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC10715742/) lists counts in Table 1 and odds ratios in Table 2. The overall recessive comparison reproduces at 1.48 (1.14–1.93). Its [P of 0.37](meta.md) refers to heterogeneity. Two other comparisons in the South Asian subgroup require a closer look.

## South Asian estimates

Table 1 rows 2 and 7 in study order include 443 cases and 292 controls. The following calculations use only the published group counts.

| Table 2 comparison | Printed OR (95% CI) | From Table 1 |
|---|---|---|
| CT vs CC | 2.36 (0.59–0.46) | 2.36 (0.59–9.46) |
| CT and TT combined vs CC | 0.65 (0.15–2.85) | 2.07 (0.86–4.99) |

The first interval runs backwards and excludes the printed estimate even after sorting. The reconstruction matches the point estimate, lower limit, heterogeneity P of 0.0007 and I² of 91% at the printed precision. Changing the first digit of the upper limit would reconcile this entry. The intended value remains unconfirmed.

For the second comparison, reversing the contrast in both studies gives about 0.48, leaving I² at 84%. Reversing just the first study gives 0.65 (0.15–2.85) and I² of 94%, close to the table. This diagnostic does not reproduce every field. The resulting heterogeneity P is about 0.000022 and the paper prints less than 0.00001. The two studies would also be measuring opposite contrasts. The original coding cannot be inferred from the numerical match.

## Scope and method

We checked the 11-study total, the three regional groups and their subtotal, and the two age groups and their subtotal, each for five contrasts. The regional subtotal omits the Southeast Asian study and the age subtotal omits two mixed-age studies. The six East Asian rows sum to 2,148 cases, versus 2,146 in Table 2.

We used CT vs CC, TT vs CC, T vs C, TT vs the other two categories, and CT plus TT vs CC. These are reconstruction choices. The age section's dominant heading gives the opposite order. The [transcription](subgroups.csv) counts XML rows from one including headers, and closes a space within the children's TT estimate.

The [script](subgroups.py) compares each triple of estimate and limits to a fixed-effect Mantel–Haenszel calculation or a DerSimonian–Laird random-effects calculation. It computes Q around the Mantel–Haenszel log odds ratio using inverse variances. The Methods threshold for random effects is a heterogeneity P at or below 0.10 or I² above 50%.

* Applying the rule separately to each comparison reproduces 32 of 40 triples within 0.005 on every value.
* Choosing the method from the regional subtotal for all regions and the age subtotal for both age groups, separately for each contrast, reproduces 36 of 40. The paper does not establish which selection procedure was used.

Besides the two South Asian entries, the second approach leaves the overall CT contrast at 1.28 (0.95–1.73) versus 1.33 (1.00–1.78), and the overall allele comparison at 1.2646 versus 1.27. The latter could reflect rounding first to 1.265 and then to 1.27. These are checks of published aggregates. They do not verify the underlying study data or identify a single corrected association.

Run `python3 -B research/abstracts/context-recheck/subgroups.py` from the repository root. For each mismatch the script prints the contrast, selection rule, calculated odds ratio, two limits, Q, I² and heterogeneity P.
