# Direct Asthma Multi-Flag Verification (Set 3)

Independent table-level verification, alternative-explanation testing, supplement inspection, and notice/citation review for five asthma-relevant PMC Open Access articles carrying multiple baseline flags (`20` unique baseline adjudication rows: `17` confirmed numerical/table discrepancies and `3` benign rounding rows), plus `28` additional verified checks from the same cached XML tables and prose.

Checked date: `2026-12-28`. All five targets are sole `v1` records in `research/discovery/pmc/versions.csv` (absent from `current.csv`), with zero overlap in `research/abstracts/crosswalk.csv`, and with `.1.xml` SHA-256 digests verified against `research/fulltext/direct/files.csv`.

## Target Articles and Source Hashes

| ID | PMCID | PMID | DOI | Journal (Year) | Cached `.1.xml` SHA-256 | Baseline Rows (Confirmed / Benign) | Additional Checks | Supplement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | `PMC7408982.1` | `32674292` | `10.3390/jcm9072226` | *J Clin Med* (2020) | `db100716c23dc314271bc8bd0aac4421d335cde40c51b0098e5eef24aaedd389` | 5 (4 / 1) | 3 | `jcm-09-02226-s001.pdf` (Fig S1 + Table S1; no overlap with flagged cells) |
| S2 | `PMC7654393.1` | `33128350` | `10.1002/iid3.368` | *Immun Inflamm Dis* (2020) | `35a2d4128e9787824dc08a3057095276c7b6eac018d9295f616568f402ab3fa2` | 4 (4 / 0) | 5 | None in XML/`objects.csv` |
| S3 | `PMC11331196.1` | `39155735` | `10.4168/aair.2024.16.4.338` | *Allergy Asthma Immunol Res* (2024) | `e9cdd11b3d9131f254b16e483e42d8b25b4ce6ddc2140dd8ed307839ff54ae28` | 5 (3 / 2) | 5 | `aair-16-338-s001.ppt` (binary `.ppt`, Fig S1 label only) |
| S4 | `PMC11950406.1` | `40148570` | `10.1038/s41598-025-95373-4` | *Scientific Reports* (2025) | `f16abfe9d50ae292fb15c67b99fe955f5eaf2b8d9bfb43990626e5e929f09035` | 3 (3 / 0) | 11 | None in XML/`objects.csv` |
| S5 | `PMC12151839.1` | `40503233` | `10.3389/fimmu.2025.1492644` | *Frontiers in Immunology* (2025) | `f1c04eaadbde1b3a1d160bd13b80ef8a08882b6b1f05511b46e599bd932ec5e1` | 3 (3 / 0) | 4 | None in XML/`objects.csv` |

## Deliverables and Reproduction

- [check_direct_asthma_multiflag_3.py](check_direct_asthma_multiflag_3.py) — standalone Python 3 standard-library script; reads no external or cached files at runtime and accepts `--out DIR`.
- [table_checks.csv](table_checks.csv) — `48` rows (`20` baseline adjudication rows + `28` additional checks), `15` columns.
- [alternative_explanations.csv](alternative_explanations.csv) — `21` quantitative hypothesis checks across S1-S5, `9` columns.
- [notices_and_citations.csv](notices_and_citations.csv) — `34` rows (`5` target summaries + `29` unique PubMed-indexed citing articles), `11` columns.

Regenerate into any output directory:

```bash
python3 -B check_direct_asthma_multiflag_3.py --out /tmp/multiflag3_check
```

## Key Findings by Study

### S1 — `PMC7408982.1` (Sprio et al., 2020, *J Clin Med*, SPSS 24 / Prism 8.2.1)

- **Baseline rows (`5`: `4` confirmed, `1` benign):**
  - `Table 1` `r11 c5` (`Mild asthma OE`, `26/119 [21.9%]`): benign two-step rounding (`21.8487% -> 21.85% -> 21.9%`, summing to `100.0%` with `52.9% + 25.2%`).
  - `Table 2` `r18 c2` (`Osteoporosis nFE`, `31/397 [8.4%]`) and `Table 3` `r4 c2` (`LABA nFE`, `265/397 [72.2%]`): typographical denominator `397` for header `nFE=367` (`31/367=8.45%`, `265/367=72.21%`; subgroups `NE+OE` sum to `31` and `265`).
  - `Table 3` `r7 c3` (`Omalizumab FE`, `9/88 [9.3%]`): typographical denominator `88` for header `FE=97` (`9/97=9.28%`; `mFE+hFE=6+3=9`).
  - `Table 2` `r20 c2` (`Chronic pain nFE`, `23/367 [5.9%]`): exact `23/367=6.27%` (`-0.37 pp` vs printed `5.9%`; `NE+OE=13+10=23`; `22/367=5.99%`).
- **Additional checks (`3`):** `Table 2` `r13 c6` (`Heart failure hFE`) prints `1/53 (1.8%)` against header `hFE=54` (`1/54=1.85%`); `Table 1` `r19-r21` prints area unit `cells/mm2` instead of `cells/mm3`; `Table 1` `r5 c5` omits `%` (`7/43 [16.3]`).
- **Supplement:** `jcm-09-02226-s001.pdf` (`Table S1`, functional parameters) uses the exact cohort denominators `367/97/248/119/43/54` and does not overlap the flagged cells.
- **Impact on conclusions:** Low; denominator typos leave printed percentages matching header totals.

### S2 — `PMC7654393.1` (Gorris et al., 2020, *Immun Inflamm Dis*)

- **Baseline rows (`4` confirmed):** All in `Table 2` crude ORs:
  - `Asthma: Age` `1.12 (0.81-1.02)`: reciprocal `1/1.12=0.893` is close to `geom(0.81, 1.02)=0.909`, consistent with an inverted CI direction.
  - `Asthma: Father allergy` `0.32 (0.92-1.12)` and `Eczema: Father allergy` `0.37 (1.14-0.98)`: neither `1/OR` (`3.125`, `2.703`) matches the printed CI centers (`1.015`, `1.057`), which resemble neighboring `Age` CIs.
  - `Food allergy ever: Daycare` `1.67 (0.67-1.12)`: `geom=0.866`, neither `OR` nor `1/OR` (`0.599`) falls inside `[0.67-1.12]`.
- **Additional checks (`5`):**
  - **`Table 3` footnote vs header mismatch:** Footnote states ORs are `"based on multivariate logistic regression analysis adjusted for..."` 9 covariates, whereas all `12/12` reported ORs match **unadjusted `2x2` crude ORs** (max diff `<= 0.01`), matching column header `"OR simple (IC 95%)"`.
  - `Table 3` percentage errors: `Cesarean Med/high Eczema` prints `15 (27.3%), 40 (59.7%)` (`40/55=72.73%`, sum `87.0%`); `Vaginal Low Rhinitis` prints `5 (6.6%), 71 (94.4%)` (`71/76=93.42%`, sum `101.0%`).
  - `Table 2` typos: `".30 (0.12-0.76)"` (missing leading `0`) and `"O/A"` in two breastfeeding cells (for `"N/A"`).
- **Impact on conclusions:** Main cesarean-delivery findings (`Table 2` asthma/wheezing rows) are outside the four flagged confounder cells, but `Table 3`'s adjustment status is misstated by its footnote.

### S3 — `PMC11331196.1` (Park et al., 2024, *Allergy Asthma Immunol Res*)

- **Baseline rows (`5`: `3` confirmed, `2` benign):**
  - `Table 2` `r10 c5` (`COREA Family history`, `1,608/1,228 [58.22%]`): impossible denominator `<` numerator; `1,608/2,762=58.219%` matches `COREA n=2,762` in onset/duration rows.
  - `Table 2` `r11 c3` (`Allergic rhinitis U-BIOPRED`, `248/509 [48.91%]`) and `r12 c3` (`Atopy U-BIOPRED`, `349/509 [68.84%]`): both match `/507` (`48.915%`, `68.836%`), indicating 2 missing observations vs header `509`.
  - `2` benign rounding rows (`REV7500-83` `285/996 [28.60%]`, `REV7500-87` `313/491 [63.8%]`).
- **Additional checks (`5`):**
  - **Swapped `Table 2` sputum P-values:** `r27` `Sputum eosinophil (%)` (`11.61±18.15, n=159` vs `11.92±17.03, n=729`) prints `P < 0.001` (Welch `z=-0.20, p=0.844`), while `r28` `Sputum neutrophil (%)` (`51.59±26.79, n=159` vs `27.61±30.00, n=709`) prints `P = 0.396` (Welch `z=9.97, p<0.0001`). `Table 3` prints the expected order (`eos p=0.292`, `neu p<0.001`).
  - `Table 4` `r2 c4` & `r8 c4` (`ProAR` `0 controller` / `No steroids`): `448/996 (50.00%)` vs exact `44.98%` (`498/996=50.00%`, 50-patient gap).
  - `Table 4` `r6 c3` (`U-BIOPRED >3 controllers`): `55/508 (9.48%)` vs exact `10.83%`.
  - `Table 3` `r2 c3` (`ProAR Age`): `51.90 ± 0.60` (`0.60 * sqrt(544) = 13.99`, SE printed alongside sibling SDs `12.48-14.71`); `Table 2`/`Table 3` footnotes state `"mean ± standard error"` while Methods states `mean ± SD`.
- **Supplement:** `aair-16-338-s001.ppt` (`965,120 B`, binary `.ppt`) contains `Supplementary Fig. S1` only (not parsed into text tables).
- **Impact on conclusions:** Material for the `Table 2` sputum eosinophil vs neutrophil significance claims; denominator errors leave printed percentages aligned with `n=2,762` and `n=507`.

### S4 — `PMC11950406.1` (Iqbal et al., 2025, *Scientific Reports*, SPSS 24.0)

- **Baseline rows (`3` confirmed, all in `Table 3`):**
  - `Passive smoking` `AOR = 214 (0.045-1.021), p=0.053`: missing `"0."` (`geom=0.214`).
  - `RTI=No` `COR = 459 (0.262-0.805), p=0.001`: missing `"0."` (`geom=0.459` and exact unadjusted `PC-vs-C` OR with `U=29`, matching printed `18.6%` and `Table 1 n=156`).
  - `GERD=No` `AOR = 0.356 (1.190-0.669), p=0.076`: reversed CI; unadjusted `U-vs-C` `2x2` OR gives `0.356 (0.190-0.669)` (extra leading `"1"` on `0.190`).
- **Additional checks (`11`):**
  - **Unadjusted multinomial models labeled as Univariate/Crude vs Multivariate/Adjusted:** Across all `8/8` binary predictors (`Rural`, `Obesity=No`, `Family Hx=No`, `Allergic rhinitis=No`, `RTI=No` with `U=29`, `GERD=No`, `Adherence=No`, `Exercise=No`), `"Crude OR"` equals unadjusted **Partially Controlled vs Control** `2x2` OR (`max diff = 0.0005`), and `"Adjusted OR"` equals unadjusted **Uncontrolled vs Control** `2x2` OR (`max diff = 0.0004`).
  - **Log-odds `B=ln(OR)` pasted as `OR`:** `Table 2` `Female` prints `COR=0.314` (`ln[1.369]=0.314`) and `AOR=0.469` (`ln[1.599]=0.469`).
  - Five additional `Table 2` ORs lie outside (or have reversed) CIs (`Clerical AOR 0.061 [0.650-0.780]`, `University AOR 0.067 [0.396-0.208]`, `>2 children AOR 0.206 [0.219-1.062]`, `Divorced COR 1.039 [0.510-0.216]`, `Divorced AOR 0.163 [0.764-0.931]`), plus `Age >65 AOR 0.446 [0.201-0.987], p=0.167` duplicating `COR`.
  - Count/percent typos: `Plant & machine operators` `15 (20.4%)` vs `29.4%`; `Age >65` `C=35` (vs `36/103=35.0%`); `RTI=No` `U=26` (vs `29/156=18.6%`).
- **Impact on conclusions:** High; multiple `1000x` decimal drops, scale mix-ups (`B` vs `OR`), impossible CIs, and unadjusted estimates labeled as multivariate adjusted affect the reported predictor table.

### S5 — `PMC12151839.1` (Chen et al., 2025, *Frontiers in Immunology*)

- **Baseline rows (`3` confirmed) + remaining `2` rows of `Table 4`:** All `5/5` rows follow the erroneous multiplicative formula `[exp(b * (1 + 1.96*SE)), exp(b * (1 - 1.96*SE))]` (using `SE = |ln(OR)| / z(P)`), reproducing the narrow non-significant CIs (`FEV1% pred`: `0.959-0.966` vs bug `0.960-0.966`, true `[0.880-1.054]`; `FEF25-75% pred`: `0.972-0.976`, true `[0.890-1.066]`), the sign-dependent reversals on `b > 0` rows (`FEV1/FVC`: `1.096-1.074` exact, true `[0.961-1.225]`; `Total IgE`: `1.014-1.013` vs bug `1.015-1.013`, true `[0.952-1.081]`), and the collapsed `TSLP` CI (`1.008-1.008` repeated in Results prose, vs true `[1.001-1.017]`).
- **Additional checks (`4`, incl. 2 non-`Table 4` rows):** `Table 2` subgroup headers (`48 + 26 + 36 = 110` Th2-high) conflict with printed `Sex (M/F)` counts (`33/21=54`, `13/14=27`, `24/14=38`; total `70/49 = 119`, matching `Table 1` all-asthma cohort); `Table 1` `r7 c2` contains a stray `"±"` (`172.9±(39.75-263.9)`).
- **Impact on conclusions:** Reported `OR` and `P` values remain mutually consistent (`TSLP` `OR=1.009, p=0.023`), but all `5` printed `95% CIs` in `Table 4` (including `TSLP` in Results prose) are invalid.

## Notices and Citation Audit

All `29` unique PubMed `citedin` records across S1-S5 were fetched as PubMed abstracts (`29/29`), and **`27/28`** with PMCIDs were fetched sequentially from PMC OA S3 (`<= 1 req/s`) and inspected (`PMC10395049` / `PMID:36918038` returned `HTTP 404` on S3 `.1.xml`; `PMID:41968215` has no PMCID):

- **Retractions / errata / EOCs:** None found in PubMed, CrossRef (`update-to`/`updated-by`), or OpenAlex (`is_retracted=False`) for S1-S5 as of `2026-12-28`.
- **S2 secondary-review extraction checks:**
  - `PMC10603136.1` (`PMID:37884557`, *Sci Rep* 2023 SR/MA): `Table 1` lists `Gorris2020`, `Ecuador`, `n=400` (invited sample, vs `189` returned questionnaires), `"Crude OR"`; no flagged confounder ORs reused.
  - `PMC10435734.1` (`PMID:37601128`, *Front Pediatr* 2023 meta-analysis): `Table 2` lists `n=400` (invited) and extracts `Rhinitis aOR 0.99 (0.37-2.65)` (vs printed `0.37-2.62`); `"1.67"` in its text is its own pooled South America estimate.
  - `PMC11150999.1` (`PMID:38584131`, *Clin Exp Otorhinolaryngol* 2024): `Table 1` extracts `n=189`, `8.2±2.7`, `101:88`, but lists country as `"Austria"` instead of `"Ecuador"`.
- **Other `26` citing records:** None reuse the flagged `S1` denominators, `S2` confounder ORs, `S3` `1,228` denominator or swapped sputum p-values, `S4` `214`/`459` values, or `S5` `Table 4` CIs.

## Limits

- Analysis uses published aggregate tables, XML prose, and `jcm-09-02226-s001.pdf`; no individual-participant data, original statistical software logs, or author/journal correspondence were accessed.
- `PMC11331196.1`'s supplementary file `aair-16-338-s001.ppt` is a binary PowerPoint file containing a figure caption (`Supplementary Fig. S1`) and was not converted to tabular data.
- Citation coverage covers PubMed-indexed `citedin` links only (`29` abstracts, `27` PMC OA XMLs). Additional citations recorded in CrossRef/OpenAlex (`S1`: `3` CrossRef / `11` OpenAlex; `S2`: `10` / `14`; `S3`: `3` / `4`; `S4`: `1` / `4`; `S5`: `0` / `1`) lack PubMed `citedin` links and were not audited. `PMC10395049` returned `HTTP 404` on PMC OA S3 `.1.xml` (no access-status inference).
- Forest-plot images in citing meta-analyses (`PMC10603136`, `PMC10435734`, `PMC12333309`) were not parsed optically.
- This check evaluates internal numerical and reporting consistency only and does not determine how any discrepancy arose or certify unchecked elements of any article.
