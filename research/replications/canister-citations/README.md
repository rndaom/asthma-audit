# Downstream Citation & Alternate-Cohort Audit: `PMID 34734512` / `PMC8569021`

Access date: `2026-12-28`

## 1. Target Record & Corrections Check

- **Article:** Lee H, Ryu J, Chung SJ, Yeo Y, Park TS, Park DW, Moon JY, Kim TH, Sohn JW, Yoon HJ, Kim SH. *Short-Acting Beta2-Agonist Use in Asthma in Korea: A 10-Year Population-Based Study.* *Allergy Asthma Immunol Res*. 2021 Nov;13(6):945–953.
- **Identifiers:** `PMID 34734512` | `PMCID PMC8569021` | `DOI 10.4168/aair.2021.13.6.945` | OpenAlex `W3203398255`.
- **Cohort & coding definitions (`PMC8569021.1.xml`, HTTP 200):** Cross-sectional analysis of the Korean National Health Insurance Service–National Sample Cohort (`NHIS-NSC`, 2.2% sample, 2002–2012; `n = 153,481` patients with asthma aged `>= 10` years per Methods; Table 1 prints `11–19` age band). SABA is restricted to *metered-dose inhaler of salbutamol sulfate*; overuse is defined as `>= 3` canisters (`200 doses/canister`) per year.
- **Internal target range note:** The Abstract prints `1.93–2.05 canisters/patient/year` among SABA users (and `0.15–0.22` overall; overuse `2%–4%`), whereas Results prints `1.93 ± 1.27 to 2.07 ± 1.32` among users (and `0.15 ± 0.65 to 0.22 ± 0.76` overall; overuse `2.4%–3.5%`).
- **Corrections & retraction status (`2026-12-28`):**
  - PubMed `CommentsCorrectionsList`: empty (`0` errata, corrections, expressions of concern, or retractions).
  - CrossRef (`api.crossref.org`): `update-to: None`, `updated-by: None`, `relation: {}`, `is-referenced-by-count: 7`.
  - OpenAlex (`api.openalex.org`): `is_retracted: False`, `cited_by_count: 7`.
  - Journal landing (`e-aair.org/DOIx.php?id=10.4168/aair.2021.13.6.945`): HTTP 200 (`0` erratum/corrigendum/retraction notices on page).

## 2. Citation discovery (`n = 7` Unique Works)

The [Europe PMC citation list](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/34734512/citations?format=json) was checked separately. All six returned PubMed identifiers already appear in the inventory. The initial search across six sources yielded **7 distinct citing works** (`0` duplicates, `0` preprint-of-published pairs):

| Source | Count | Status (`2026-12-28`) |
| --- | ---: | --- |
| OpenAlex `cited_by_count` | 7 | Metadata HTTP 200 (`filter=cites:W3203398255` returned HTTP 429) |
| CrossRef `is-referenced-by-count` | 7 | HTTP 200 |
| OpenCitations API v2 | 7 | HTTP 200 (all 7 DOIs returned) |
| Semantic Scholar API | 5 | HTTP 200 (`CC-01`–`CC-05`) |
| PubMed `elink` (`pubmed_pubmed_citedin`) | 4 | HTTP 200 (`CC-01`–`CC-04`) |
| PMC `elink` (`pmc_pmc_citedby`) | 4 | HTTP 200 (`CC-01`–`CC-04`) |
| **Deduplicated union** | **7** | **4 full-text checked (PMC OA S3 XML), 3 access-limited (HTTP 403)** |

## 3. Per-Citer Audit Summary

| ID | Record | `0.15–0.22` / `1.93–2.05`? | Int'l ranking? | `alternative_numerical_use` | Key Citing Context & Locator |
| --- | --- | :---: | :---: | --- | --- |
| `CC-01` | Tsao 2025, *Allergy* (`PMC12186600`, `PMID 40491263`) | **NO** | NO | `mortality_or_clinical_outcome_link` | Ref 32, Table 1 & Table 3A (`NOS 8/9`): extracts `>=3` vs `0` canisters/yr mortality `aOR 1.72 (1.61–1.84)` only. *(Notes `aged >= 12` vs target Methods `>= 10`.)* |
| `CC-02` | Fung 2024, *BMC Pulm Med* (`PMC11094848`, `PMID 38745268`) | **NO** | **YES** | `overuse_category_or_proportion` | Ref 14, Intro & Discussion: cites `2–4%` overuse rate; Discussion contrasts Hong Kong (`~60%`) vs Taiwan, Korea, Sweden, Europe (*"ranging from 16 to 30%"*, loosely grouping Korea with `16–30%`). |
| `CC-03` | Yoo 2024, *Korean J Intern Med* (`PMC10790050`, `PMID 38057957`) | **NO** | NO | `mixed_numerical` | Ref 12, Intro & Discussion (4 para): cites low SABA use qualitatively, mortality `aOR 1.72 (1.61–1.84)` & asthma-related `aOR 3.25 (2.72–3.89)` for OTC regulation policy, and low ICS / high OCS context. |
| `CC-04` | Kim 2023, *World Allergy Organ J* (`PMC10148228`, `PMID 37128250`) | **NO** | NO | `qualitative_background_only` | Ref 45, Discussion: cited once solely as an example of prior sampled Korean database studies (`2.2%`) vs whole-population NHISS (`~98%`). |
| `CC-05` | Ban 2024, *J Asthma* (`PMID 38832793`, `10.1080/02770903.2024.2361780`) | UNVERIFIED | UNVERIFIED | `access_limited_unverified` | Direct fetch to `tandfonline.com` returned HTTP 403 (`2026-12-28`). |
| `CC-06` | Yoon 2024, SSRN preprint (`10.2139/ssrn.5063321`) | UNVERIFIED | UNVERIFIED | `access_limited_unverified` | Distinct GERD/bronchiectasis Korean cohort preprint (`type=posted-content`); `papers.ssrn.com` returned HTTP 403 (`2026-12-28`). |
| `CC-07` | Kim 2022, *J Allergy Clin Immunol Pract* (`PMID 35752435`, `10.1016/j.jaip.2022.06.009`) | UNVERIFIED | UNVERIFIED | `access_limited_unverified` | DOI redirected via Elsevier `linkinghub` to `jaci-inpractice.org`, which returned HTTP 403 (`2026-12-28`). |

**Headline result:** Among the 4 accessible full-text citing works (`CC-01`–`CC-04`), **0/4** carry the contested `0.15–0.22` (overall) or `1.93–2.05` / `2.07` (user) annual canister averages. Only `CC-02` uses `PMC8569021` for a cross-country comparison, using the `2–4%` overuse proportion (not mean canisters/year). Three citing works (`CC-05`–`CC-07`) remain unverified due to HTTP 403 blocks.

## 4. Alternate Korean National Cohort Reports & Coding Differences

Three companion Korean / Asian database XMLs/HTMLs were checked read-only (`2026-12-28`) to compare SABA utilization metrics and definitions without inferring misconduct:

| Study | Cohort & Window | SABA Definition / Coding | Reported SABA Metric(s) |
| --- | --- | --- | --- |
| `PMC8569021` (target, Lee 2021) | NHIS-NSC `2.2%` sample, 2002–2012 (`n = 153,481`, age `>=10`) | MDI salbutamol sulfate only (`200 doses/canister`) | `8%–11%` users; `2.4%–3.5%` overuse (`>=3` canisters/yr); mean `0.15–0.22` overall, `1.93–2.07` (`Abstract: 2.05`) users |
| `PMC10790050` (SABINA III Korea, Yoo 2024) | 28 sites, 2019–2020 (`n = 476`, `83.7%` specialist, `91.0%` mod-to-severe) | Prescribed SABA canisters/inhalers in prior 12 mo | `83.8%` none; `16.0%` (`n=76`) add-on + `1` mono; `7.6%` (`36/476`) `>=3` canisters/yr. Add-on mean `6.4 ± 24.0`, median `2.0 (1.0–210.0)` *(primary `n=4`: `53.5 ± 104.3`, range `1–210`; specialist `n=72`: `3.8 ± 4.3`, range `1–30`; bins: `1–2`: 40, `3–5`: 17, `6–9`: 15, `10–12`: 0, `>=13`: 4)* |
| `PMC6051784` (Cho 2018, cited in `PMC10790050`) | HIRA nationwide, 2013–2014 (`N = 729,343`: `595,748` primary, `3,553` secondary, `130,042` tertiary) | Broader HIRA SABA claims (no canister counts reported) | `197,165 / 729,343 = 27.0%` overall (`23.6%` primary, `71.5%` secondary, `41.7%` tertiary) |
| `PMC10148228` (Kim 2023) | NHISS whole population (`~98%`), 2006–2015 | ICS canister severity definitions only | `0` SABA canister metrics reported |

Additional companion checks (`PMC8914610`, `PMC8569023`, `PMC10587767` SABINA III Asia, `PMC5708454` Choi 2017 HIRA) contained neither references to `PMC8569021` nor alternate Korean mean SABA canister counts (`PMC10587767` pools the same `n = 476` Korean SABINA III sample inside an 8-country Asian cohort). Differences across NHIS-NSC, HIRA, and SABINA III reflect narrower vs broader drug definitions (MDI salbutamol sulfate vs all SABA claims), care-setting mix (specialist vs primary care), time period (2002–2012 vs 2013–2014 vs 2019–2020), and skew from rare high-count outliers (e.g., `210` canisters/year in `PMC10790050`).

## 5. Reproduction & Clean-Copy Verification

From `research/replications/canister-citations/` (requires Python 3 stdlib only; no `scratch/` dependency):

```sh
python3 summary.py
```

Outputs `summary_counts.csv` (`22` rows × `4` columns) deterministically from `citations_audit.csv` (`7` rows × `19` columns).

## 6. Limitations

- Three citing works (`CC-05`–`CC-07`) could not be read due to HTTP 403 responses (`2026-12-28`); whether any of them repeats `0.15–0.22` or `1.93–2.05` remains unverified.
- Citation discovery reflects indexed public databases as of `2026-12-28`; unindexed domestic/gray-literature citations are outside scope.
- This folder tracks downstream citations, corrections, and cohort-definition comparisons only; no inference of intent or misconduct is made.
