# Author Disclosures & Dated Source Access Limits (`PMC12162592`)

**Access date:** 2026-12-28
**Target umbrella review:** Xiao Q, Huang Y, Xue B, Wang M. *The efficacy and safety of biologics for patients with severe asthma: an umbrella review of systematic reviews and meta-analyses.* **Front Med (Lausanne).** 2025;12:1573596 (`PMID:40520782`, `PMCID:PMC12162592`, `DOI:10.3389/fmed.2025.1573596`, PROSPERO `CRD42024607393`).
**Companion ledger:** [`source_access_limits.csv`](source_access_limits.csv) (`24` rows: `PMC12162592` + `23` included SR/MAs, Refs 6–8 and 15–34).

## 1. What `PMC12162592` Explicitly Discloses — and Omits

Full-text XML (`125,169` chars, 47 references, 3 tables), Fig 2 (`fmed-12-1573596-g002.jpg`), **and** supplementary `Data_Sheet_1.docx` (`21.7 MB`, PMC OA S3 bucket: Supplementary Tables S1–S4 and Figures S1–S21) were audited directly on `2026-12-28`.

| Disclosure topic | Exact status in `PMC12162592` | Locator / verbatim evidence |
|---|---|---|
| Primary-trial overlap / CCA / patient double-counting | **Not disclosed (`0` mentions)** | Full-text keyword counts: `overlap` = `0`, `CCA` = `0`, `corrected covered area` = `0`, `double` = `0`. All `4` `duplicate` hits refer to EndNote deduplication of SR/MA citations (Methods 2.3; Results 3.1). |
| Sample-size summation across overlapping SRs | **Arithmetic sum** | Results 3.1 states: *"23 studies with 112,513 patients were ultimately included in this umbrella review"*, matching the exact sum of Table 1's 23 `N` values (`sum(k) = 276`, `sum(N) = 112,513`). |
| Multiple rows from single references | **Not disclosed** | Fig 2 contains **`14 assigned references across 26 rows plus F2-17`**, with **`17 rows for refs 25–28 and 30`** (`Ref 25` = `4`, `Ref 26` = `5`, `Ref 27` = `3`, `Ref 28` = `1`, `Ref 30` = `4`). No hierarchical/dependence adjustment is described in Methods 2.6. |
| Fig 2 suffix notation (`O/D/B/M/R/MRB/T`, `a/b/c`) | **Partially defined in supplement** | No legend in main Fig 2 caption; `Data_Sheet_1.docx` Figs S3–S4 and S9–S14 define drug letters (`O/D/M/R/B/T`), but not `a/b/c` distinguishing `Agache 2020` papers. |
| Table 1 vs. Fig 2 consistency | **Unexplained omission** | Table 1 lists outcome `(1)` (annualized asthma exacerbation rate) for **Normansell et al. (2014, Ref 33)**, yet Normansell 2014 is absent from Fig 2. |
| `F2-17` `Jinfeng Li (2019)` in `Data_Sheet_1.docx` | **Linked in Table S4 & Figs S3A/S4A-B** | Table S4 (AMSTAR 2) **13th row** is **`Jinfeng Li (2019)`** (`1,1,1,1,0,1,0,1,1,0,1,1,1,1,1,0`, rating **`Low`**), aligning with **13th row of Table 1 (`Li et al. (8)`, reslizumab, `PMID 27435534`)**. **Fig S3A** repeats `RR 0.63 [0.53; 0.74]` (`10.7%` wt) in anti-IL-5/5Rα; **Fig S4A** `FEV1 0.16 [0.10, 0.23]` and **Fig S4B** `ACQ −0.26 [−0.36, −0.16]` match published SMDs in `PMID 27435534`. |
| Table S4 / Table 2 AMSTAR 2 assessment | **Formal checklist only** | Rates `5` High (`Agache 2020a/b/c`, `Normansell 2014`, `Farne 2022`), `1` Moderate (`Lai 2015`), `13` Low (incl. `Xiong 2019`, `Jinfeng Li 2019`, `Lee 2022`, `Kyriakopoulos 2024`), and `4` Critically low. No discussion of `Xiong 2019`'s scaling or duplicate post-hoc study issues. |
| Adult-scope caveat | **Explicitly disclosed** | Discussion notes adult focus despite Methods 2.4 (`"over 6 years old"`) and 3 pediatric SRs in Table 1 (`Fu 2021`, `Li 2023`, `Rodrigo 2015`). |
| Conflicts of interest & funding | **Explicitly declared** | Declares absence of commercial/financial COI; lists 6 Chinese public grants (`NSFC 82474483`; `2023YFC3502602`; `2023YFC3502600`; `23IRTSTHN027`; `2022JDZX046`; `232102310472`). |

## 2. Author Disclosures Inside Key Full-Text Source SRs

1. **Agache et al. (2020) — `all.14221` (Ref 26), `all.14235` (Ref 27), `all.14268` (Ref 28) [Sfera OA PDFs, HTTP 200]:**
   - **Multi-arm rule (Methods 2.6 in all 3 papers):** *"Where multiple arms were compared to a common placebo arm, standard errors were adjusted to avoid the unit of analysis error."*
   - **COI:** Extensive respiratory-pharma grants/consulting/honoraria disclosures across EAACI Guideline Development Group (GDG) authors (e.g., AstraZeneca, Boehringer Ingelheim, Chiesi, GSK, Novartis, Sanofi/Regeneron, Teva, Genentech/Roche); `IA` serves as associate editor of *Allergy*; Cochrane methodologists (`JB, CC-A, CR, MP, YS, IS, CS, PA-C`) received EAACI funding.
   - **Limitations noted by authors:** Industry-only sponsorship across included RCTs (downgraded for potential publication bias in several GRADE tables), English-only inclusion, lack of observational safety data, and (in `all.14221`/`all.14268`) limited pediatric data.
   - **Internal publication-count note (`all.14221`):** Results 3.1 reports *"Twenty-eight publications from 19 RCTs"*; `PMC12162592` Table 1 prints `28` (copying publication count as study count).
2. **Lee et al. (2022, Ref 25, `PMC9171665`, XML + Fig 2 JPEG):** Declares no COI (Jeju National University Hospital Research Fund). Limitations note heterogeneity, variable AE definitions, and 24–52 wk duration; zero mention of cross-review overlap.
3. **Xiong et al. (2019, Ref 18, `PMC6544936`, XML + Fig 9 JPEG):** Declares no competing interest; states statistical analysis was performed by an independent statistician in RevMan 5.3 / Stata 12.0. No mention of `log10` or SE entry; body text mislabels Fig 9 (exacerbations) as `"Fig. 8"`.
4. **Kyriakopoulos et al. (2024, Ref 30, `PMC11040390`, PMC HTML + `ERR-0238-2023.02.jpg`):** Multi-arm rule selects single dose arm close to approved dose. Gogali & Kostikas disclose respiratory-pharma consulting/grants/honoraria; Kyriakopoulos & Markozannes declare none.
5. **Lai et al. (2015, Ref 22, `PMC4314644`, PMC HTML):** Overlap rule selects larger sample size when subjects partly overlap. Contains verbatim phrasing *"We double-counted two end points (stable steroid phase and steroid-reduction phase)..."* (quoted neutrally without inferring intent).
6. **Other full-text accessible SRs (`Refs 6, 17, 20, 31, 32, 33, 34`):** Checked for overlap/COI disclosures; none are plotted in Fig 2.

## 3. Verbatim Internal Abstract-vs-Body / Label Discrepancies

- **`Agache 2020` `all.14221` (Ref 26, `PMID 32034960`):**
  - **Dupilumab (`F2-11`):** **Abstract (p. 1024)** prints `IRR 0.43 (0.32 to 0.59)`, whereas **both main Results 3.3.1 (p. 1027) and Table 4 (p. 1032)** print **`IRR 0.44 (0.32 to 0.59)`**, matching `PMC12162592` Fig 2. (Internal abstract-vs-body inconsistency inside `all.14221`, not a `PMC12162592` transcription error.)
  - **Mepolizumab (`F2-21`):** **Abstract (p. 1024), main Results 3.3.1 (p. 1027), and Table 5 (p. 1033)** all print **`IRR 0.49 (0.38 to 0.66)`** (`n = 1,071`, `3 RCTs`), whereas `PMC12162592` Fig 2 prints `0.50 [0.38; 0.66]`.
  - **Publication vs. RCT count:** Abstract states `19 RCTs`; Results 3.1 states `28 publications from 19 RCTs`; `PMC12162592` Table 1 prints `28`.
- **`Agache 2020` `all.14235` (Ref 27, `PMID 32064642`):**
  - **Omalizumab (`F2-06`):** **Abstract (p. 1044)** prints `IRR 0.56 (0.42–0.73)`, whereas **both Results 3.3.1 (p. 1047) and Table 3 (p. 1050)** print **`IRR 0.56 (0.45–0.69)`**, matching `PMC12162592` Fig 2. (Internal abstract-vs-body inconsistency inside `all.14235`, not a `PMC12162592` transcription error.) The six cited sources (`refs 42, 44, 51, 54, 55, 68`) may overlap (`Ayres 2004` & `Niven 2008`); Table 3 **footnote `f` describes a pooled risk-ratio analysis at 24–28w and 48–52w (also citing `ref 63` `Vignola 2004` and listing `ref 68` `Lanier 2009` twice) rather than direct IRR proof**, and exact study weights cannot be determined from Table 3 alone.
- **`Zayed 2018/2019` (Ref 19, `PMID 30273510`):** Abstract prints typo `"RR 0.44; 95% CI 0.35-0.055"` (Fig 2 prints `[0.35; 0.55]`).
- **`Li 2016/2017` (Ref 8, `PMID 27435534`):** Abstract prints `OR = 0.46 [0.35–0.59]`, `FEV1 SMD = 0.16 [0.10, 0.23]`, `ACQ SMD = −0.26 [−0.36, −0.16]`. `Data_Sheet_1.docx` S3A/Fig 2 `F2-17` prints `RR 0.63 [0.53; 0.74]` (plausible conversion from `OR 0.46` at baseline risk `~0.50`); S4A/B match the published SMDs; year label is ambiguous (`2019` vs `2016/2017`). No definitive claim of error is made.
- **`Chagas 2023` (Ref 29, `PMID 37191902`):** Abstract mislabels AAER as `"MD 0.47 [95% CI 0.39-0.56]"` (Fig 2 plots `RR 0.47 [0.39; 0.56]`).

## 4. Dated Per-Source Access Summary (`2026-12-28`)

Across all **`24`** ledger rows (`PMC12162592` + `23` included SRs):
- **Full text retrieved (15 rows):**
  - `12` via PMC / Europe PMC (`PMC12162592` + `Data_Sheet_1.docx`, `Refs 6, 17, 18` [+ Fig 9 JPEG], `20, 22` [+ `srep08191-f2.jpg`], `25` [+ Fig 2 JPEG], `30` [+ `ERR-0238-2023.02.jpg`], `31, 32, 33, 34`), plus
  - **`3` via University of Ferrara Sfera open-access PDFs** (`Ref 26` `all.14221.pdf` [plus cited `ref 51` `Casale 2018` `PMC5813202` EPMC XML HTTP 200 + `ALL-73-490-g002.jpg` HTTP 200; Wiley HTTP 403; cited `ref 50` `Busse 2013` Medicinrådet PDF pp. 192 & 195 HTTP 200, while PubMed `23591271` returned HTTP 429 and ERS `1800730` returned HTTP 403], `Ref 27` `all.14235.pdf` [also on IRIS Unica], `Ref 28` `all.14268.pdf`; Wiley publisher URLs returned HTTP 403 on `2026-12-28`).
- **Abstract-only, HTTP 200 landing redirect (2 rows):** `Ref 7` (`Yancey 2017`), `Ref 23` (`Li D/Lang D 2023`).
- **Abstract-only, HTTP 403 publisher block (5 rows):** `Refs 8, 15, 19, 21` (*J Asthma*), `Ref 24` (*PAI*).
- **Abstract-only, HTTP 503 backend unavailable (2 rows):** `Ref 16` (`Liu T 2018`), `Ref 29` (`Chagas 2023`).
