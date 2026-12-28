# Clinical Asthma Systematic Review, Meta-Analysis, and Guideline Evidence-Chain Audit

**Access date:** 2026-12-28
**Analytical boundary:** All extraction, denominator, unit, coding, and reporting discrepancies documented across this directory are evaluated strictly separately from misconduct. No finding infers intent. Ordinary explanations (transcription/transposition errors, rounding, SE-vs-SD confusion, search-filter misses, secondary-publication overlap, and guideline update lag) are benchmarked alongside every discrepancy.

---

## 1. Directory Map

| Directory | Scope | Primary Report | Key Datasets & Scripts |
|---|---|---|---|
| [vitamin-d/](vitamin-d/) | Vitamin D supplementation systematic reviews, meta-analyses, and umbrella/overview reviews (replication of Liu et al. 2022 + 2011–2026 extension) | [vitamin-d/report.md](vitamin-d/report.md) | `reviews_inventory.csv` (65), `screened_bibliography.csv` (61), `trial_audit.csv` (31), `recalculations.csv` (444), `liu2022_recalculations.csv` (246), `replicate_liu2022.py`, `audit_vitd_reviews.py` |
| [pediatric-reviews/](pediatric-reviews/) | Non-Vitamin-D pediatric asthma clinical trials, retracted-trial downstream pooling, and systematic reviews across 10 therapeutic classes | [pediatric-reviews/report.md](pediatric-reviews/report.md) | `screened_reviews.csv` (179), `extraction_audit.csv` (111), `recalculated_effects.csv` (56), `verify_phase1.py`, `verify_phase2.py` |
| [zinc-sensitivity/](zinc-sensitivity/) | Independent sensitivity analysis, estimator/uncertainty stress-test, downstream citation audit, and dissent review of Ghaffari et al. (2021) (`PMC8223044` / `PMID:34221271`) | [zinc-sensitivity/report.md](zinc-sensitivity/report.md) | `primary_inputs_audit.csv` (24), `sensitivity_grid.csv` (1,642), `downstream_citations.csv` (16), `dissent_comparison.csv` (17), `sensitivity.py` |
| [adult-reviews/](adult-reviews/) | Adult and mixed-age clinical asthma systematic reviews across 11 therapeutic classes, plus downstream pooling checks for 19 flagged/retracted/corrected records | [adult-reviews/report.md](adult-reviews/report.md) | `screened_reviews.csv` (125), `screened_pubmed_metadata.csv` (123), `trial_extraction_audit.csv` (30), `recalculated_effects.csv` (139), `phase1_flagged_audit.csv` (19), `phase1_recalc_pmc11999425.csv` (36), `recalc_pmc6544936.csv` (51), `recalc_pmc9680989.csv` (12), `meta_calc.py`, `audit_*.py` |
| [guidelines/](guidelines/) | Clinical asthma guidelines, regulatory labels, and Recommendation → SR/MA → RCT evidence chains (4,026 structured references, 11 full-text docs, 3 openFDA labels) | [guidelines/report.md](guidelines/report.md) | `guidelines_inventory.csv` (24: 19 checked rows [incl. `GL-18` = 3 openFDA labels] + 5 metadata-only), `evidence_chains.csv` (24), `citation_flags.csv` (23), `source_manifest.csv` (30), `audit_dataset.json`, `crosscheck_guidelines.py`, `verify_chain_numbers.py` |

---

## 2. Reconciled Screened vs. Checked Summary

> **Non-additive note:** Counts below are per sub-audit and must **not** be naively summed across rows where records overlap (for example, `PMC8223044` Ghaffari et al. 2021 appears in `pediatric-reviews/`, `zinc-sensitivity/`, `guidelines/` citation checks, and was excluded from adult scope in `adult-reviews/`; Vitamin D reviews deferred from `pediatric-reviews/` are audited in `vitamin-d/`).

| Sub-audit | Screened / Inventoried | Checked in Depth | Confirmed Discrepancies | Unresolved / Access-Limited |
|---|---:|---:|---:|---:|
| `vitamin-d/` | `65` reviews/leads (`55` primary PubMed + `6` broad PubMed + `2` non-PubMed Chinese refs + `2` unmatched leads) | `17` full-text (`9` with forest-plot extraction audits + `2` 2026 overviews + `1` letter + `5` reference/consistent/secondary) | `7` major, `2` minor (+ `2` overviews & `1` letter propagating prior discrepancies) | `8` paywalled / stub-only / non-PubMed |
| `pediatric-reviews/` | `179` SRs/MAs across 10 classes + `3` primary trial replications + `19` retracted pediatric index entries (`14` checked via citations API) | `15` SRs/MAs deeply audited (`27` OA XML scanned w/ no flag; `31` PubMed-PMC metadata screened) + `3/3` primary trials | `5` major (`PMC8223044`, `PMC7607222`, `PMC8330866`, `PMC12519440`, `PMC12812725`), `4` minor; `3/3` primary trials with internal contradictions | `75` abstract-only/paywalled; `8` HTTP 500 XML restrictions; `1` missing forest-plot images (`PMC9478312`) |
| `zinc-sensitivity/` | `21` unique studies (`24` rows) in `PMC8223044` + `15` citing works (union of OpenAlex/EPMC/PubMed) + `6` guideline bodies | `24/24` rows audited (`109` sensitivity scenarios, `1,642` estimator rows); `15/15` citing works | Confirms prior `PMC8223044` errors plus `Behmanesh 2010` arm swap and Table 3 discrepancies; documents estimator fragility (see Section 3) | `1` unretrieved (`Soliman 2014`); `2` HTTP 403/429 PDFs; `6` paywalled primary full texts; `4` paywalled/blocked citing records |
| `adult-reviews/` | `125` rows in `screened_reviews.csv` (`123` PubMed PMC OA across 11 classes + `2` flagged-record downstream SRs) + `19` flagged/retracted/corrected records traced | `15` reviews numerically audited (`66` eligible XMLs scanned; `40` excluded at scope screen) | `4` major (`PMC6544936`, `PMC9680989`, `PMC6831397`, `PMC11999425`), `4` moderate, `3` minor, `1` methodological sensitivity, `3` consistent benchmarks | `16` HTTP 404/500 XMLs; `PMID 21336739` & `PMC7173749` (Erin 2006 check); `PMID 27925779` notice text; `Dixit 2020` & `Guo 2019` PDFs |
| `guidelines/` | `24` inventory rows (`19` checked [incl. `GL-18` = 3 openFDA labels] + `5` metadata-only); `4,026` structured references; `11` full-text PDF/HTML sets; `205` retracted/EoC/notice rows; `19` watch-list items; `12` OpenAlex DOI checks | `24` evidence chains; `23/23` automated citation flags manually audited (`0` unreviewed) | `1` pre-retraction background cite (`Guven 2014`, cited 8 mo before Dec 2015 retraction); `3` active VESTRI direct cites + `2` FDA labels + `3` via Cates 2018 (+ `1` bibliography-only `GL-12` CTS 2021 Broad); `2` Jolliffe erratum/threshold nuances; `1` superseded BTS/SIGN 158 (`Martineau 2016`) | `GL-12` (`CTS 2021 Broad`) PDF blocked (HTTP 403 anti-bot challenge; bibliography-only); paywalled `ACVID 2021` full text, `JGL 2021`, `SPLF 2021`, `EAACI 2015/2020` |

---

## 3. Cross-Stream Methodological Synthesis

1. **SE-as-SD and extreme correlation-imputation inflation:** Multiple meta-analyses entered standard errors (or change-score SDs derived from extreme correlations) into SD fields, collapsing variance and producing inflated standardized effects and `I² = 94%–100%`:
   - [Dupilumab](dupilumab-check.md). The QUEST registry reports week 12 lung-function change SDs of 0.36–0.45 L. Xiong et al. used 0.02 L for all four arms. In Figure 9, seven of nine log values reproduce from base-10 logarithms, while the graph converts them back using base e. The [48-paper citation check](dupilumab-citations/README.md) traces one later pooled use. Removing that row leaves the later overall ratio at 0.55 to two decimal places.
   - [PMC7607222](inhalers-check.md) (pediatric FP/FORM vs FP/SAL, 2020): entering SEs as SDs over-weighted `Emeryk 2016`. Separating **predose** FEV1 (`Emeryk −0.031 [−0.093, 0.031]` + `Ploszczuk −0.02 [−0.06, 0.02]` → FE `−0.0233 [−0.0568, +0.0102], p = 0.1722`) from **2h post-dose** FEV1 (`Emeryk −0.017 [−0.089, 0.055]` + `Ploszczuk 0.00 [−0.04, 0.04]` → FE `−0.0040 [−0.0390, +0.0310], p = 0.8222, I² = 0%`) removes the spurious precision. In Figs 5b–c, `Emeryk 2016` Table 3 reports **adjusted treatment-period levels** (`Mean ± SE`, negated by [PMC7607222](inhalers-check.md)) whereas `Ploszczuk 2018` Table 3 reports **baseline change scores** (sleep `−0.52` vs `−0.60`, not plotted `−0.53`) — **incompatible measures**, so the sleep-score pooling recalculation is retracted rather than re-pooled. PEFR primary change-score SEs (`Fig 3c`) remain **uncertain** (no definitive reversal claimed).
   - `PMC10276459` (Sobczak & Pawliczak 2023, vitamin D): back-solving Jat 2021 change SDs yields impossible implied correlations (`r > 1.0` in 3 rows), and all 12/12 adult rows for Emami Ardestani 2020 and Martineau 2015 match `r = 0.99` within `0.05` (`I² = 94%–99%`).
   - `PMC9754066` (Wang et al. 2022, Fig 3 FEV1% change): `I² = 100%` (`χ² = 6,745.44`) driven by collapsed SDs (`Arshi 2014`: `0.15/0.17`; `Shabana 2019`: `0.99/0.64`).
2. **Shared-arm, repeated-measures, and baseline+post duplication:**
   - `PMC9680989` (tezepelumab, 2022): stacks 4 timepoints of NAVIGATOR (`90.4%` weight in Fig 3) and 7 rows of PATHWAY (`94.9%` weight in Fig 4) into single fixed-effect totals, halving CI widths.
   - `PMC5058899` (Luo et al. 2015, vitamin D): triple-counts Martineau 2015 (`87.3%` FEV1 / `94.5%` FeNO weight) with placeholder SDs `1.40–1.43` (`≈ √2`).
   - `PMC9277022` (Hao et al. 2022, vitamin D): pools Baseline and After-intervention rows together inside all 5 continuous totals.
   - `PMC12519440` (pediatric probiotics NMA, 2025): enters the same `Huang 2018` placebo arm (`n = 35`) three times in Fig 4H (`1.42×` narrower SE).
3. **Total-vs-first event conflation, denominator mismatches, and arm/sign swaps:**
   - `PMC9300755` (Liu et al. 2022, vitamin D): uses Castro 2014 (VIDA) total placebo events (`45/207`) instead of first-event participants (`37/207`), omits Forno 2020 (VDKA) despite citing it as Ref 109, splices common-effect RR (`0.69`) onto the random-effects CI (`[0.41, 0.88]`), and lists a wrong DOI on Ref 81 (`10.1002/rmv.1909`). High-rigor double-blind syntheses of vitamin D for asthma exacerbations are consistently null (Williamson 2023 Cochrane OR `1.04 [0.81, 1.34]`; Kumar 2022 RR `1.13 [0.86, 1.48]`; Wang 2022 Fig 2 OR `0.98 [0.76, 1.27]`; Liu 2022 SCS-only double-blind subset RR `1.01 [0.82, 1.24], I² = 0%`).
   - `PMC5058899` (Luo et al. 2015, Fig 4): Castro 2014 entered as `28/291` vs `37/207` (`+90` denominator excess, shifting DL RR from `0.66 → 0.84`).
   - `PMC11492411` (Fedora et al. 2024, vitamin D): swaps Jat 2021 exacerbation arms (`38/125` vs `44/125` vs Cochrane 2023 `30.4%` placebo vs `35.5%` vitamin D) and FEV1 sample sizes (`84/90` vs `90/84`), uses the full Urashima 2010 influenza cohort (`2/167` vs `12/167`), and reports Fig 9 `SMD = −0.23 [−0.46, −0.01]` (vitamin D lower than placebo) as an improvement.
   - `PMC6831397` (tiotropium, 2019): opposite-sign SMDs on `Kerstjens 2011` and `Kerstjens 2015`.
   - `PMC11999425` (asthma/OSA prevalence, 2025): extracts `Dixit 2020` uncontrolled-subgroup prevalence (`84.21%`, the **largest** extraction in Table 1 / Fig 2) as overall prevalence for `N = 53` (unique integer partition `24/53 = 45.28%`). The equal-weight arithmetic mean of Table 1 (`35.2467%`, `k = 12`) matches printed `35.25%` to `0.003 pp` (`31.6782%` excl. `Guven 2014`). Separately includes `Guven 2014` (`PMID 25003729`, `74.5%`), whose retraction notice (`PMID 26708400`) cites missing consent in one patient while explicitly stating *"this error does not affect the validity of the study"* — so excluding `Guven 2014` is framed strictly as an ethics/retraction-status sensitivity.
4. **Unit mixing:** `PMC13226577` (Li et al. 2026, vitamin D) pools Liters with % predicted (`I² = 92%/94%`); `PMC8330866` (2021) mixes raw MD/SE values into RevMan SMD fields; `PMC6756741` (macrolides, 2019) mixes `Brusselle 2013` (% predicted) with Liters; `PMC12812725` (pediatric probiotics, 2025) mixes units inside a raw MD plot.
5. **Estimator fragility and uncertainty limits (REML-HKSJ and 95% prediction intervals):**
   - Across `zinc-sensitivity/` (`PMC8223044`), **13/20** DL-significant corrected serum zinc scenarios cross zero under **REML-mHKSJ**, **20/20** cross zero under **95% prediction intervals**, and `65/66` (`98.5%`) leave-two-out pediatric-asthma-only subsets cross zero under REML-mHKSJ.
   - In `vitamin-d/` (Liu 2022), applying truncated REML-HKSJ pushes children-as-plotted (`k = 3`: `[0.19, 1.14]`), full + Castro first-events (`[0.38, 1.01]`), and full + first + VDKA (`[0.45, 1.05]`) across `1.0` even before removing open-label/high-RoB/ABPA trials.
6. **Guideline evidence-chain findings (`guidelines/`):**
   - Across `4,026` structured references and `11` full-text documents, only **1** retracted study matched (`Guven 2014`, cited by Indian ICS/NCCP 2015 **8 months before** retraction as background context). Zero major clinical guidelines cite Liu 2022, `PMC8223044`, `PMC3320558`, `Biltagi 2009`, `PMC10698450` (screened and excluded on protocol relevance by NG245 Rev Q p. 874), `BRONAS`, `Konno 2015`, or `PMC11999425`.
   - **VESTRI (`SAS115358` / `NCT01462344` / Stempel et al. *NEJM* 2016):** The GSK CSR distinguishes **42** randomized-but-untreated participants (`6,250 − 6,208`, excluded from both analyses) from **109** randomized participants (`55` FSC / `54` FP) at a single US center with a data-integrity concern (FDA clinical review identifies US site `205463`; public records strongly connect it to Unlimited Medical Research LLC but do not conclusively link the redacted CSR code to the clinic name). Both full (`n = 6,208`) and reduced (`n = 6,099`) CSR analyses report identical time-to-event **`HR = 1.285 (95% CI: 0.726–2.272), p = 0.006`** against the primary **HR non-inferiority margin of `2.675`** (rounded `2.7` in FDA labels — *not* a crude 2×2 risk-ratio margin). Active reliance without site-exclusion disclosure appears in GINA 2026 (Ref 456 & via Cates 2018 Ref 376), AAH v3.0, Italian J Pediatr 2026 (Ref 59), SINA 2021/2024 (via Cates 2018), and US FDA Advair/Symbicort labels; `GL-12` (CTS 2021 Broad, Ref 48) is **bibliography-only / full-text unverified** (PDF blocked by HTTP 403 anti-bot challenge, so whether its prose includes a site-exclusion caveat cannot be verified). NG245 Rev Q excluded both VESTRI and Cates 2018.
   - **Vitamin D threshold/erratum nuance:** AAH v3.0 explicitly discloses Jolliffe 2017's June 2018 erratum (`PMID 29856328`) alongside Williamson 2023. GINA 2026 (PDF p. 117 / printed p. 116) accurately reflects Williamson 2023's null overall finding, omits Jolliffe's erratum notice, and pairs Jolliffe 2017 (`<25 nmol/L` IPD subgroup) with **ACVID 2021** (`PMID 33154023`, `NCT02805907`) under `"less than approximately 25–30 nmol/L"`; public ACVID records report `<30 ng/mL` (`<74.88 nmol/L`) eligibility and mean baseline `41.8 / 43.7 nmol/L`, with no `<25–30 nmol/L` subgroup in the public abstract or registry (paywalled full text unverified).

---

## 4. Clean-Copy Reproduction Commands

All scripts use **Python 3 standard library only** and run cleanly on a fresh checkout with **no `scratch/` directory or external downloads** (run from repository root):

```bash
# 1. Vitamin D systematic reviews
python3 research/clinical/vitamin-d/replicate_liu2022.py
python3 research/clinical/vitamin-d/audit_vitd_reviews.py

# 2. Pediatric clinical trials & non-Vitamin-D SRs/MAs
python3 research/clinical/pediatric-reviews/verify_phase1.py
python3 research/clinical/pediatric-reviews/verify_phase2.py

# 3. Independent zinc sensitivity & dissent review (PMC8223044)
python3 research/clinical/zinc-sensitivity/sensitivity.py

# 4. Adult & mixed-age SRs/MAs + flagged-record downstream checks
(cd research/clinical/adult-reviews && \
  python3 meta_calc.py && \
  python3 audit_phase1_flagged.py && \
  python3 audit_pmc6544936.py && \
  python3 audit_pmc9680989.py && \
  python3 audit_phase2_classes.py)

# 5. Clinical guideline evidence chains
python3 research/clinical/guidelines/crosscheck_guidelines.py
python3 research/clinical/guidelines/verify_chain_numbers.py
```
