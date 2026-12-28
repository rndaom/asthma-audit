# Bounded Verification: `PMC10109516` (`PMID:36180331`)

Neutral internal verification of Daley et al., *"Association Between Aluminum Exposure From Vaccines Before Age 24 Months and Persistent Asthma at Age 24 to 59 Months"*, *Academic Pediatrics* (2023), checked `2026-12-28` against public NCBI E-utilities, Crossref metadata, and public X oEmbed metadata. No clinical risk advice or causal inference is made.

## Primary Sources & Status

- **Target article:** [PMID:36180331](https://pubmed.ncbi.nlm.nih.gov/36180331/) | [PMC10109516](https://pmc.ncbi.nlm.nih.gov/articles/PMC10109516/) | [DOI:10.1016/j.acap.2022.08.006](https://doi.org/10.1016/j.acap.2022.08.006). XML `SHA-256: a7e814e1493be318b400e26c52a855d23d9b3ebeb1aaedcadcfcf6071e7a01fc` (`108,783` bytes). PubMed `CommentsCorrectionsList`: none; Crossref `update-to`/`updated-by`: none.
- **Related PubMed literature:**
  - Accompanying commentary (2023): [PMID:36180330](https://pubmed.ncbi.nlm.nih.gov/36180330/) (*Academic Pediatrics*, no PMC full text or PubMed abstract).
  - Danish nationwide cohort (2025): [PMID:40658954](https://pubmed.ncbi.nlm.nih.gov/40658954/) (*Annals of Internal Medicine*, linked `ErratumIn` [PMID:40674587](https://pubmed.ncbi.nlm.nih.gov/40674587/), no PMC full text).
  - Systematic review (2026): [PMID:42091164](https://pubmed.ncbi.nlm.nih.gov/42091164/) / [PMC13147496](https://pmc.ncbi.nlm.nih.gov/articles/PMC13147496/) (*BMJ*).
  - Narrative review (2026): [PMID:41334965](https://pubmed.ncbi.nlm.nih.gov/41334965/) / [PMC13366423](https://pmc.ncbi.nlm.nih.gov/articles/PMC13366423/) (*Pediatrics*).
- **Public X oEmbed:** [oEmbed endpoint](https://publish.twitter.com/oembed?url=https%3A%2F%2Fx.com%2Fjsm2334%2Fstatus%2F2127541512124657968) / [post URL](https://x.com/jsm2334/status/2127541512124657968) (`author_name`: `Prof Jeffrey S Morris`, `author_url`: `https://x.com/jsm2334`, date: `November 30, 2026`). Returned excerpt ends `"And the asthma results from the USA paper…"`. **Access limit:** the remainder of the post and thread replies are inaccessible without X authentication.

## Verification Finding

**No independently supportable internal numerical or table-integrity error was found in `PMC10109516` Tables 1–3.**

All `100/100` automated checks in [x122_checks.csv](x122_checks.csv) pass (summarized in [x122_summary.json](x122_summary.json)):

- **Table 1 sums:** `10/10` exact matches (`14,337` eczema + `312,654` no eczema = `326,991` total).
- **Table 1 percentages:** `46/46` within `±0.055 pp` of printed 1-decimal values.
- **Table 2 `aHR` (95% CI) log-scale symmetry:** `30/30` consistent within 2-decimal rounding.
- **Table 3 `aHR` (95% CI) log-scale symmetry:** `14/14` consistent within 2-decimal rounding, covering primary continuous models (`1.26 [1.07, 1.49]` eczema; `1.19 [1.14, 1.25]` no eczema), all five secondary/sensitivity models (including fully vaccinated no delays: `1.08 [0.82, 1.43]` eczema, `1.12 [1.01, 1.24]` no eczema; breast-feeding subset: `1.38 [0.53, 3.60]` eczema, `1.26 [0.99, 1.61]` no eczema; asthma at 36–59 mos.: `1.22 [1.01, 1.47]` eczema, `1.15 [1.09, 1.22]` no eczema), and the negative control outcome (all-cause injury 24–59 mos.: `1.03 [0.94, 1.14]` eczema; `1.01 [0.99, 1.03]` no eczema).

Only two minor notation slips were observed: Table 3 row 5 prints `>3.00 mg vs <3.00 mg` while Methods prose states `≤3.00 mg to >3.00 mg`, and Table 3 row 6 prints `<1 mg or >5 mg` while Methods prose states `<1 mg or ≥5 mg`.

## Governance, Data Access & Author-Stated Limitations

- **Data access & registration:** Intramural CDC funding (`CC999999`, VSD contract `#200-2012-53582`); each participating site's human subjects review board approved the study; authors disclosed no relevant conflicts of interest. PubMed `DataBankList` is empty, and no `ClinicalTrials.gov`, `OSF`, or `PROSPERO` accession appears in the article XML. Two authors (Daley, Reifler) held full data access.
- **Author-acknowledged limitations:** Potential exposure misclassification (e.g., birth-hospital hepatitis B doses not captured in VSD), pooling of aluminum hydroxide and aluminum phosphate, outcome misclassification in young children, unavailable dietary aluminum data, unmeasured confounding (family history of atopy, second-hand smoke, maternal education, household income, and breast-feeding available for `13.3%`/`13.7%` of cohorts), and the fact that a null negative control outcome cannot exclude biases not shared with all-cause injury.

## Reproduction

```bash
python3 -W error check_x122.py
```

Uses Python 3 standard library only and runs offline with zero external path dependencies.
