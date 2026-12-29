# Direct Asthma Multi-Flag Verification (Set 5)

Independent table-level verification, alternative-explanation testing, supplement inspection, overlap checks, and notice/citation review for five asthma-relevant PMC Open Access articles (`3` from the direct index, `2` from the broad index) carrying `14` unique baseline adjudication rows (`14/14` confirmed), plus `16` additional verified checks from the same cached XML tables, prose, and supplementary PDFs.

Checked date: `2026-12-28`. All five targets are sole `v1` records in `research/discovery/pmc/versions.csv` (absent from `current.csv`). All five `.1.xml` SHA-256 digests match their respective source manifests (`direct/files.csv` for S1-S3; `broad/files.csv` for S4-S5).

## Target Articles, Source Hashes, and Overlaps

| ID | PMCID | Index | PMID | DOI | Journal (Year) | Cached `.1.xml` SHA-256 | Baseline / Additional | Supplements & Existing Audit Overlap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | `PMC4341338.1` | `direct` | `25729624` | `10.4168/aair.2015.7.2.167` | *Allergy Asthma Immunol Res* (2015) | `8fe658b23399a10d27271bd9e8fc957f30f1f98079dcc22d37c42c21096d2cba` | 3 / 3 | `aair-7-167-s001.pdf`, `aair-7-167-s002.pdf` (both fetched & checked) |
| S2 | `PMC7574932.1` | `direct` | `33077557` | `10.1136/bmjopen-2019-034136` | *BMJ Open* (2020) | `068144b4f56be05dae9735589aee1b5a223bb839e0770421c38752e280b08266` | 3 / 3 | `supp001.pdf`, `reviewer_comments.pdf` (fetched & checked); `draft_revisions.pdf` (5.47 MB) not fetched |
| S3 | `PMC9410399.1` | `direct` | `36013110` | `10.3390/jcm11164865` | *J Clin Med* (2022) | `c23fa38bff8302a91067088f70025fd7a570e63a491418e6a7c3be5cf0dc0b13` | 3 / 4 | None in XML/`objects.csv` |
| S4 | `PMC13297123.1` | `broad` | `42353904` | `10.3390/children13060734` | *Children* (2026) | `8a9e60e7bc63e87e63d68ff7e87469d9f4bce8d4961993b00e15881598a5b683` | 1 / 4 | None in XML/`objects.csv` |
| S5 | `PMC11937007.1` | `broad` | `40145001` | `10.3389/fpubh.2025.1507882` | *Front Public Health* (2025) | `258dcee6bfed03c47e5218edc769ca480fdda6b3c12e78ed84f9a10aaa7a2642` | 4 / 2 | Overlaps [rng-crosswalk](../../datasets/rng-crosswalk/README.md) & [pollution](../../replications/pollution/README.md) |

No target overlaps `research/abstracts/crosswalk.csv` (`0` hits). S1-S4 have `0` hits in `research/datasets/rng-crosswalk/` and `research/replications/pollution/`.

## Deliverables and Reproduction

- [check_direct_asthma_multiflag_5.py](check_direct_asthma_multiflag_5.py) — standalone Python 3 standard-library script; reads no external or cached files at runtime and accepts `--out DIR`.
- [table_checks.csv](table_checks.csv) — `30` rows (`14` baseline adjudication rows + `16` additional checks), `15` columns.
- [alternative_explanations.csv](alternative_explanations.csv) — `13` quantitative hypothesis checks across S1-S5, `9` columns.
- [notices_and_citations.csv](notices_and_citations.csv) — `36` rows (`5` target summaries + `31` unique PubMed-indexed citing articles), `11` columns.

Regenerate into any output directory:

```bash
python3 -B check_direct_asthma_multiflag_5.py --out /tmp/multiflag5_check
```

## Key Findings by Study

### S1 — `PMC4341338.1` (Lee et al., 2015, *AAIR*)

- **Baseline rows (`3` confirmed):**
  - `E-Table 2` `r1 c1` (XML and `aair-7-167-s002.pdf`): `223/33488 (6.66%)` — extra trailing `"8"` in denominator (`223/3348 = 6.661%`; `3348+948+680 = 4976`, near `5,020` included).
  - `E-Table 2` `r3 c1` (XML and `aair-7-167-s002.pdf`): `89/680 (13.92%)` vs exact `13.09%` (`+0.83 pp`).
  - `Table 3` `r24 c3-c4` (`TLR4 CT+TT`): `aOR 0.20 (0.27-0.94)` lies below LCL `0.27`; symmetric log-CI midpoint is `0.504` (cf. crude `OR=0.45 [0.25-0.84]`).
- **Additional checks (`3`):**
  - **`Table 4` middle panel (`Antibiotic x TLR4`, 4 cells):** Prints **column shares** (`28/86 = 32.6%`, `22/86 = 25.6%`, `15/86 = 17.4%`, `21/86 = 24.4%`, sum `100.0%`) alongside row denominators (`28/585`, `22/318`, `15/230`, `21/140`), whereas the left and right panels print row prevalence (`4.79%`, `6.92%`, `6.52%`, `15.00%` for the middle panel).
  - `Table 2` `r4 c3`: `115/6,609 (1.74%, 95% CI 1.25-2.09)` vs symmetric binomial Wald CI `1.42-2.06`.
  - `Table 3` `r5-r6`: income category typo `"30,000-4,990"` (cf. `Table 1` `"3,000-4,999"`).
- **Supplements:** `aair-7-167-s001.pdf` (`E-Table 1`) matches XML verbatim; `aair-7-167-s002.pdf` (`E-Table 2`) contains the same `223/33488` and `89/680 (13.92%)` errors as the XML.
- **Impact on conclusions:** Low for antibiotic/bronchiolitis associations; `Table 4`'s middle-panel percentages distort cell-level prevalence comparisons.

### S2 — `PMC7574932.1` (Carlsen et al., 2020, *BMJ Open*)

- **Baseline rows (`3` confirmed, all `Table 1`):**
  - `Current asthma`: `462/4698 (9.0%)` vs `9.83%` (`462/5216 = 8.86%`; implied denominator `5,133`).
  - `Doctor-diagnosed asthma`: `348/4828 (6.9%)` vs `7.21%` (`348/5216 = 6.67%`; implied denominator `5,043`).
  - `Allergy (Phadiatop+)`: `1220/3887 (23.9%)` vs `31.39%` (`1220/5216 = 23.39%`; implied denominator `5,105`).
  - No survey weighting is described in the article XML or `reviewer_comments.pdf`; all three printed percentages lie between non-missing and `N=5,216` denominators, consistent with implied denominators of `5,043-5,133` (cannot be verified without pre-exclusion counts).
- **Additional checks (`3`):**
  - `Table 3` `r11` (`PM2.5 Marine traffic FVC`): `-0.05 (-0.85 to 0.75), p=0.66` — CI-implied Wald `p=0.903`; `0.66` duplicates the `PM10 Marine traffic` FVC row (`-0.05 [-0.27 to 0.17], p=0.66`).
  - Results prose states `PM2.5 total vs traffic r=0.040` and Discussion cites `0.42`, whereas `supp001.pdf` `Table S1` prints `0.40`. `Table S1` also confirms `r=1*` between `PM10` and `PM2.5` for residential heating and marine traffic, explaining the identical rows in `Table 2`/`Table 3` (benign).
  - `Table 1` Education counts sum to `5,215` (vs `N=5,216`).
- **Impact on conclusions:** Low for main lung-function associations; `Table 1` allergy prevalence is understated by `7.49 pp` relative to `3,887` tested participants.

### S3 — `PMC9410399.1` (Dębińska et al., 2022, *J Clin Med*)

- **Baseline rows (`3` confirmed):**
  - `Table 2` `r8 c4` (`HRNR GC+CC Polysensitization`): `6/62 (12.9%)` — exact `6/62=9.68%` and `11+6=17 != Total 19`; `8/62=12.90%` and `11+8=19` match both printed percentage and total.
  - `Table 3` `r4 c3` (`FLG2 GG Eczema`): `74/146 (50.9%)` vs exact `50.68%`.
  - `Table 5` `r12 c4` (`HRNR GG / FLG2 GT+TT`): impossible `p = 1.191`.
- **Additional checks (`4`):**
  - `Table 1` `r7 c1` (`Total IgE`, Atopic Eczema): geometric mean `24.6` lies below its printed `95% CI [27.8-53.4]` (`geom=38.53`).
  - **`Table 3` `r4` (`FLG2 Mild/Moderate`):** Prints `GG: 50/60 (83.3%), 24/60 (40.0%)` and `GT+TT: 10/43 (23.3%), 19/43 (47.5%)`. Denominators `60` and `43` are copied from `Table 2` `HRNR`; actual row sums are `74` (`67.6%`, `32.4%`) and `29` (`34.5%`, `65.5%`).
  - `Table 3` `r7 c5` (`FLG2 Polysensitization`): prints `OR=2.88 (1.33-6.26)` vs raw `2x2` `OR=4.76 [1.79-12.67]` from row counts `9/146` vs `10/42`.
  - `Table 4` `r5-r6 c2` (`FLG2 FLG Null`): Allele `OR=1.44` exceeds printed UCL `1.40` (`0.99-1.40`); Dominant `OR=1.66` equals its UCL (`0.96-1.66`).
- **Impact on conclusions:** Main eczema/asthma associations in `Table 2`/`Table 3` are unchanged in direction; `Table 3` severity row percentages are distorted by copied `HRNR` denominators.

### S4 — `PMC13297123.1` (*Children*, 2026)

- **Baseline row (`1` confirmed):** `Table 2` `r10 c4` (`Rhinitis`): `4 (2.1%)` vs `2 (1.0%)`, printed `OR=1.5 (0.4-1.3), p=0.41` — `OR 1.5` exceeds UCL `1.3` (raw `2x2` `OR=2.02 [0.37-11.17]`).
- **Additional checks (`4`):** `Table 2` `Wheezing` prints `OR=1.5 (1.1-2.5)` vs raw `2x2` `OR=2.24 [1.09-4.61]` (while `Cough`, `Impaired LF`, and `Obstructive` closely match crude `2x2` ORs); `No Obstructive` prints `1 (0.61%)` vs `0.52%`; `Table 1` `Atopy` (`135/193 [70.1%]` vs `17/193 [8.8%]`) prints `p=0.03` (two-proportion `z=12.29`, `p<1e-30`); `Table 1` `PEFR` (`4.1±1.0` vs `5.0±1.1`) is labeled `L/min` instead of `L/s`.
- **Impact on conclusions:** Low; main lung-function findings (`Impaired LF`, `Obstructive`) match raw `2x2` counts closely.

### S5 — `PMC11937007.1` (*Front Public Health*, 2025) — Overlap with Existing Audits

This article is already analyzed in detail in [rng-crosswalk](../../datasets/rng-crosswalk/README.md) (`hits.csv:5`, `broad` index only; external Zenodo file link explicitly marked unverified) and [pollution](../../replications/pollution/README.md) (minimum-SE bounds and omitted-participant bounds). Our independent verification confirms:

- **Baseline rows (`4` confirmed, `Table 2` Moderate exposure):**
  - `Asthma`: `b=0.62 (0.14)`, printed `p=0.002` vs Wald `p=9.49e-6` (worst-case ±0.005 rounding `p<=2.22e-5`).
  - `COPD`: `b=0.74 (0.17)`, printed `p=0.001` vs Wald `p=1.34e-5` (worst-case rounding `p<=2.67e-5`).
  - `Chronic bronchitis`: `b=0.65 (0.15)`, `exp(0.65)=1.916` vs printed `OR=1.75`, and printed `p=0.004` vs Wald `p=1.47e-5` (worst-case rounding `p<=3.16e-5`).
- **Additional checks (`2`):** `Table 2` High-exposure `SE_CI` vs printed `SE` (`Asthma 0.181 vs 0.16`, `COPD 0.214 vs 0.22`, `CB 0.194 vs 0.18`); `Table 1` `FEV1` mean (`2.90±0.68 L`, min rounded `2.895 L`) exceeds the maximum possible `Table 4` upper bounds (`2.5760 L` across age strata, `2.4576 L` across smoking strata).
- **Impact on conclusions:** High; multiple `Table 2` and `Table 4` discrepancies require clarification from the underlying analysis tables (see linked existing audits for full derivations).

## Notices and Citation Audit

All `31` unique PubMed `citedin` records across S1-S5 were scanned at the abstract level (`31/31`), and **`27/28`** with PMCIDs were fetched sequentially from PMC OA S3 (`<= 1 req/s`) and inspected (`PMC8661061` / `PMID:34934469` returned `HTTP 404` on S3 `.1.xml`; `3` PMIDs lack PMCIDs: `28456910`, `26801504`, `42047719`):

- **Retractions / errata / EOCs:** None found in PubMed, CrossRef (`update-to`/`updated-by`), or OpenAlex (`is_retracted=False`) for S1-S5 as of `2026-12-28`.
- **Secondary-review extraction checks:**
  - `PMC13326466.1` (`PMID:42106720`, *BMC Public Health* 2026 SR citing S1): `Table 2` extracts unflagged father-smoking aORs (`1.02`, `0.99`) and lists `n=1,395` (`TLR4` genotyped subsample) rather than `7,389`/`6,434`.
  - `PMC8166632.1` (`PMID:34049905`, *BMJ Open* 2021 meta-analysis citing S1): extracts unflagged bronchiolitis `aOR 3.27 (2.32-4.60)`, `n=7,389`, and lists publication year `2014` instead of `2015`.
  - `PMC12152583.1` (`PMID:40500128`, *Eur Respir Rev* 2025 meta-analysis citing S2): extracts `N=5,216`, age, sex, and traffic PM metrics only (no flagged `Table 1` asthma/allergy or `Table 3` marine-traffic FVC rows).
  - `PMC12704933.1` (*Rev Paul Pediatr* 2025 SR/MA) and `PMC10379179.1` (*Genes* 2023 SR/MA) citing S3: extract `103/85` (`n=188`) and gene names; no flagged cells reused.
  - All `7/7` PubMed-indexed citing XMLs for S5 (`PMC11937007.1`) cite it narratively without reusing the flagged `Table 2` or `Table 4` numbers.
- **No citing record** reuses any of the `14` baseline-flagged erroneous cells.

## Limits

- Analysis uses published aggregate tables, XML prose, and four fetched PDF supplements (`s001.pdf`, `s002.pdf`, `supp001.pdf`, `reviewer_comments.pdf`). `PMC7574932.1`'s `draft_revisions.pdf` (`5.47 MB`) was not fetched.
- No individual-participant data, original statistical outputs, or author/journal correspondence were accessed; external dataset links for `PMC11937007.1` remain unverified per [rng-crosswalk](../../datasets/rng-crosswalk/README.md).
- Citation coverage covers PubMed-indexed `citedin` links only (`31` abstracts, `27` PMC OA XMLs). Additional CrossRef/OpenAlex citations (`S1`: `8`/`11`; `S2`: `7`/`9`; `S3`: `3`/`3`; `S4`: `0`/`2`; `S5`: `18`/`31`) lack PubMed `citedin` links and were not audited. `PMC8661061` returned `HTTP 404` on PMC OA S3 `.1.xml` (no access-status inference).
- This check evaluates internal numerical and reporting consistency only and does not determine how any discrepancy arose or certify unchecked elements of any article.
