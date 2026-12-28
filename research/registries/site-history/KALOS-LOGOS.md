# KALOS and LOGOS

Checked 28 December 2026. These two asthma trials share a paper, a statistical analysis plan and a pooled exacerbation outcome. The [US records](https://clinicaltrials.gov/study/NCT04609878?tab=results) [for both trials](https://clinicaltrials.gov/study/NCT04609904?tab=results), [FDA review](https://www.fda.gov/media/197260/download#page=57) and [Japanese review](https://www.pmda.go.jp/drugs/2026/P20260924004/670227000_30800AMX00306_A100_1.pdf#page=17) separate site exclusions from repeat enrollment. A smaller difference between pooled and individual safety totals remains unexplained.

## How the populations change

| Stage | KALOS D5982C00007 | LOGOS D5982C00008 |
|---|---:|---:|
| Screened | 4,254 | 4,566 |
| Randomized | 2,274 | 2,187 |
| Good Clinical Practice (GCP) exclusions | 125 | 16 |
| Additional untreated | 5 | 4 |
| Individual safety set | 2,144 | 2,167 |
| Further exclusions for repeated participation | 0 | 7 |
| Efficacy set | 2,144 | 2,160 |
| FDA Table 50, repeated-measures analysis | 2,140 | 2,150 |
| US result 1, week 24 denominators | 2,064 | 2,038 |

See [arm arithmetic](arms.csv) and [script](kalos.py). FDA Tables 13 and 50, pp. 57 and 128, give the initial, safety, efficacy and model numbers. The untreated counts by arm are residuals. [KALOS EU recruitment](https://www.clinicaltrialsregister.eu/ctr-search/trial/2020-001520-34/results) and [LOGOS EU recruitment](https://www.clinicaltrialsregister.eu/ctr-search/trial/2020-001521-31/results) give the untreated totals. The screened sum 8,820 is termed recruited in the [article abstract](https://pubmed.ncbi.nlm.nih.gov/41692019/). The 4,311 described there as treated equals the sum of the two safety sets. This arithmetic does not show how many of the excluded records had exposure.

- **KALOS.** PMDA PDF p. 17 footnote 20 places 107 of 125 site exclusions in Japan. That is 85.6% of these exclusions and 67.3% of Japan's 159 randomizations, leaving 52. FDA pp. 101–102 report an electronic diary signal in the third quarter of 2023 followed by a June 2024 audit and 18 exclusions at another site. The counts reconcile as 107 + 18 = 125. The Japanese subgroup in PMDA shows a high-dose trough difference of +52 mL (95% CI −95 to +199) with an active comparator, a small and imprecise comparison.
- **LOGOS.** PMDA PDF pp. 19–20 and [CTIS results](https://euclinicaltrials.eu/ctis-public-api/documents/2023-505786-88-00/4906bdab-6f56-47d9-8944-5a543634e6d5/download#page=12) pp. 12–15 identify multiple randomizations across sites or studies. The efficacy losses are 1, 0, 2 and 4 by ascending triple dose, dual Aerosphere and Symbicort. The seven are separate from the 16 removed for GCP. These are participation records. The number of distinct people with repeat enrollment is unknown.
- **Unresolved scope.** FDA p. 102 describes unusual spirometry curves, implausible values and poor reproducibility at a redacted LOGOS site. It describes removal from efficacy with safety data retained. FDA Table 13 and the EU recruitment description account for 16 removed before both sets. The seven-person difference has its own documented reason. The FDA narrative does not supply a site count of participants. Screened-set safety listings could survive exclusion from summaries, or the narratives could concern different sites. The reports available here cannot map that sentence to the 16 or justify adding any further exclusions.
- **Separate endpoint restrictions.** FDA p. 101 reports 46 participants at ten sites flagged for electronic diary timing and correlation. The selected measures included rescue medication, peak flow and questionnaire endpoints. FDA states that primary and key secondary outcomes were unaffected by this restriction. Overlap with other categories is unknown. Adding 46 to 141 would be unjustified.

## When the rules were written

Both early US records in [April 2021](trec.csv) list 2,800 anticipated. Both list 2,200 in the [2024 extract](archives.csv). EU result amendment logs describe a recruitment-driven sample revision on 7 January 2022, stopping lower-dose triple recruitment on 21 February 2023 and revising intercurrent-event methods on 19 November 2024. National protocol sample fields differ by filing. They do not uniquely date the revisions.

The [joint plan, edition 5](https://cdn.clinicaltrials.gov/large-docs/78/NCT04609878/SAP_001.pdf#page=17), also [filed for LOGOS](https://cdn.clinicaltrials.gov/large-docs/04/NCT04609904/SAP_001.pdf#page=23), contains this sequence.

| Plan locator | Action recorded |
|---|---|
| p. 17, 16 April 2024 | Adds a group of site exclusions. See pp. 29–30 on Japanese ministry guidance and retention for screening. |
| p. 23, 22 November 2024 | Specifies removal of site 7822 over a suspected serious breach and data fabrication. Preserves separate safety listings. |
| p. 28, 10 March 2025 | Specifies efficacy exclusion at KALOS site 5712 and selected diary restrictions for additional individuals. |
| §§3.1–3.2, pp. 29–30 | Primary analysis follows clinical data lock. Further sites could be omitted if identified by lock with reasons in the report. The final definitions preserve the screened population and separate adverse-event listings. |
| §§3.2.9–10, p. 32, Table 1 | Removes overlapping participation from efficacy. For sequential participation the first qualifying record is used. Individual safety analyses retain all participations. The pooled safety cells are marked NA. |

The final plan is dated 24 March 2025, after trial completion on 21 and 20 March respectively and before FDA's database lock dates of 11 and 15 April ([p. 41](https://www.fda.gov/media/197260/download#page=41)). Both files were uploaded to ClinicalTrials.gov on 19 February 2026. Internal dates are evidence of planned handling before lock. Neither the upload nor the redacted cross-references establish exactly when each decision was made relative to access to treatment effects.

The [LOGOS CTIS record](https://euclinicaltrials.eu/ctis-public-api/retrieve/2023-505786-88-00), `events.seriousBreaches[0]`, SB-43515, gives 16 April 2024 as breach date, 23 August 2024 as awareness date and 5 November 2025 as submission date. The justification identifies this as follow-up report 2. The date cannot be treated as the initial notification. The referenced supporting document was not located publicly. No link to an individual site is assumed. See also the [CTIS review](../international/ctis/README.md).

## Which results changed with the definition

The [journal supplement](https://ars.els-cdn.com/content/image/1-s2.0-S2213260025004576-mmc1.pdf) Tables S2 and S4–S6 distinguish regulatory comparisons. BGF denotes budesonide, glycopyrronium and formoterol. BFF denotes budesonide and formoterol. High and low doses below follow the paper's 28.8 and 14.4 µg glycopyrronium convention. FDA gives corresponding salt doses of 36 and 18 µg. Intervals are 95%.

| Comparison | KALOS | LOGOS |
|---|---|---|
| US week 24 FEV1 AUC, high dose vs BFF Aerosphere | +68 mL (29 to 106), p=.0006 | +134 mL (93 to 175), p<.0001 |
| US week 24 FEV1 AUC, lower dose vs BFF Aerosphere | +32 mL (−13 to 77), p=.168 | +155 mL (109 to 201), nominal p<.0001 |
| EU morning trough over 24 weeks, high dose vs combined BFF | +56 mL (31 to 82) | +97 mL (70 to 123) |

US result 1 gives the three relevant week 24 counts in agreement with Tables S5 and S6, printed pp. 50 and 56. FDA Tables 17 and 50 use larger counts and state that the repeated-measures model omits missing baseline covariates. Earlier visits can contribute to such a model. The smaller week 24 rows and the larger model counts are consistent with that distinction, though a complete observation-by-visit reconciliation is unavailable. FDA marks the lower-dose tests nonsignificant under the hierarchy. The LOGOS nominal p value alone does not establish confirmatory significance.

Pooled severe exacerbations appear as primary result 2 on both US records. The four arms total 4,304. The high-dose vs BFF Aerosphere rate ratio is 0.896 (0.779 to 1.031), p=.124. The lower dose gives 0.882 (0.754 to 1.033), p=.120. High dose vs combined BFF gives 0.855 (0.757 to 0.966), p=.012, with 1,179 + 1,208 + 1,192 = 3,579. See the [overlap audit](../duplicates/README.md). Regional comparisons and the repeated posting of the pooled outcome must be preserved in any synthesis.

## A two-record safety difference in one arm

[Supplement Table S11](https://ars.els-cdn.com/content/image/1-s2.0-S2213260025004576-mmc1.pdf#page=68) reports individual BFF Aerosphere safety denominators 606 and 604. PMDA PDF pp. 18 and 20 give 310 and 357 with events, so 667/1,210. [FDA Table 33](https://www.fda.gov/media/197260/download#page=90) agrees. FDA uses the term pooled for its three-arm 3,115 population, excluding Symbicort. Its total safety set has four arms.

By contrast, Table S10 uses 1,208 for BFF Aerosphere. [EMA Tables 19–20](https://www.ema.europa.eu/en/documents/variation-report/trixeo-aerosphere-x-0000287664-epar-assessment-report-variation_en.pdf#page=58) and PMDA Tables 29–30, PDF pp. 34–35, give 666/1,208 and a four-arm total of 4,309. The PMDA age subsets add to 17 + 649 = 666 among 39 + 1,169 = 1,208. The abstract reports the larger treatment denominator but the smaller event count. The single-arm shift reduces 2,428/4,311 in the individual totals to 2,427/4,309 pooled. The efficacy population independently removes two BFF records in LOGOS. Equal differences alone do not identify the records or establish that this rule was applied to safety.

Table S10's footnote weights percentages by trial size. Using the individual results gives 100 × (2,144 × 310/606 + 2,167 × 357/604) / 4,311 = 55.15175%, rounding to the published 55.2%. All four percentages reproduce using this method. Hypothetically omitting two BFF records, one with an event, across either study gives 55.1555%–55.1651%, also rounding to 55.2%. Thus percentage rounding cannot discriminate between these totals. The [calculation](safety.csv) also gives 53.2% for the high-dose group, consistent with EMA Table 20 and the abstract. EMA's later discussion gives 54.2%, apparently a textual discrepancy.

## Disclosure and limits

The abstract and searchable journal supplement did not yield an explicit reconciliation of the site exclusions. Main article access was limited to the abstract and preview. The publisher PDF request was denied. The [KALOS](https://www.astrazenecaclinicaltrials.com/study/D5982C00007/) and [LOGOS](https://www.astrazenecaclinicaltrials.com/study/D5982C00008/) report synopses, p. 16, summarize completion without resolving the difference. The [CTIS report statements](ctis.csv) refer to EMA procedures X/0000287664 and X/0000287672. [EMA clinical report access](https://clinicaldata.ema.europa.eu/find-clinical-data/help) requires registration and terms. No restricted report was used. Neither the supplement's covariate and tipping-point analyses nor FDA's missing-data checks restore excluded sites. No numerical site-inclusive estimate was found. FDA pp. 101–102 reports no clinical site inspections for this submission and no major residual concern affecting the conclusions. EMA §5.1.1 describes the sponsor response.

Searches used the two NCT numbers, protocol IDs, PMID 41692019, EudraCT 2020-001520-34 and 2020-001521-31, Breztri, Trixeo, 2,160 例, pooled safety, multiple participation, data integrity, GCP, clinical site, eDiary and spirometry. No linked correction appeared in the Europe PMC record. These are aggregate checks. Neither the exclusion counts nor the differences in reporting establish fabricated observations.
