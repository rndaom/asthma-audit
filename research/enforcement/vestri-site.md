# VESTRI and site 205463

Checked December 28, 2026. **The evidence strongly connects the numbered site to the 109-person US center in VESTRI. The public records checked do not conclusively identify that center as Unlimited Medical Research.** The difference matters because a confirmed criminal case at a participating clinic and the identity of a center omitted in a statistical check are separate questions.

## Connecting the records

1. The [FDA clinical review, printed p. 14, §3.2](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2017/021077Orig1s056.pdf#page=110) identifies site 205463, 109 randomized participants, no reported serious asthma outcomes, and unchanged primary conclusions when the site was omitted. This section covers a submission involving two age populations. I verified the passage in the indexed FDA text. Direct PDF retrieval returned an FDA service notice.
2. GSK's pediatric report for SAS115358 identifies exactly one center needing a change in analysis among three investigated centers out of 566. [Attachment 6, printed p. 743][sites] identifies that center as the US site with 109 randomized participants. The Peruvian site had six and the South African site had 110. The report states that those other two investigations did not concern data integrity. The site and investigator fields are redacted. The joint match on enrollment, concern, event history and sensitivity analysis supports the link to the FDA number.
3. [FDA's inspection letter](https://www.fda.gov/media/155764/download) explicitly links Dr. Villaman-Bencosme to SAS115358, and [FDA's order concerning a coordinator](https://www.govinfo.gov/content/pkg/FR-2024-05-28/html/2024-11546.htm) links Unlimited to the VESTRI trial. A [2021 federal court order, background section](https://www.casemine.com/judgement/us/614216e3372b700f1b4eb0fc) recites the indictment's allegation of more than 100 children enrolled at Unlimited. This approximate figure is compatible with 109. Enrollment and randomization are different counts, and the order does not give the site code. [ClinicalTrials.gov](https://clinicaltrials.gov/api/v2/studies/NCT01462344) lists nine Miami entries under a generic GSK site label. Geography alone cannot distinguish them.

## What changed when the US center was omitted?

The following values come from GSK's [full safety table][safety], [reduced safety table][safety2], [full exacerbation table][eff] and [reduced exacerbation table][eff2]. Each pair lists fluticasone plus salmeterol first and fluticasone alone second.

| Measure | Full analysis | Without center | Difference |
|---|---:|---:|---:|
| Participants analyzed | 3,107 / 3,101 | 3,052 / 3,047 | 55 / 54 |
| Participants with a serious asthma outcome | 27 / 21 | 27 / 21 | 0 / 0 |
| Serious asthma events | 28 / 22 | 28 / 22 | 0 / 0 |
| Participants with at least one qualifying exacerbation | 265 / 309 | 265 / 309 | 0 / 0 |
| Qualifying exacerbations including repeats | 304 / 362 | 304 / 362 | 0 / 0 |
| Participants in the zero-exacerbation category | 2,842 / 2,792 | 2,787 / 2,738 | 55 / 54 |

**All 109 removed records fall in the reported zero-exacerbation category.** This follows directly from the two trial-arm differences in that row and independently agrees with the unchanged event counts. It assumes the stated single-site exclusion was the only change between the paired tables. The 109 differ from the 42 randomized participants who never took treatment and were already outside both analysis populations. See [§§5.2–5.3][pop].

The [full][time] and [reduced][time2] safety analyses report the same hazard ratio of 1.285 and 95% interval of 0.726–2.272 at displayed precision. Absolute risk difference shifts from 0.0019 to 0.0020. The reported p = 0.006 tests noninferiority against a margin of 2.675. It does not establish superiority. Table 7.46 provides counts, so these comparisons alone cannot reproduce the time-to-first-exacerbation model.

**Interpretation.** Zero recorded qualifying events does not establish that nobody had symptoms, that all 109 completed follow-up or that any specific record was fabricated. The [analysis definitions][windows] use the same participants for safety and efficacy with different observation rules. For example, the [statistical analysis plan][censor] censors early treatment withdrawals without an exacerbation at the last known event-free date. Site-level exposure, withdrawal and case mix remain unknown. Estimating a chance probability as if 109 independent children each had the full trial's average exposure and risk would give unwarranted precision.

## A second unresolved question

The [July 16, 2012 steering committee minutes][minutes] record agreement on a proposed 78-person cap per site. Attachment 6 lists two centers above that figure. The minutes alone do not establish that the cap became binding or remained unchanged. No violation follows from this comparison without the final enrollment rules and any amendments.

An unredacted public investigator directory or an official inspection record pairing SAS115358 and 205463 with a named clinic would resolve identity. The available aggregate evidence supports retaining a distinction between the main analysis of 6,208 and the supplemental analysis of 6,099. It does not support an assertion that the named clinic's data were omitted from every analysis.

[sites]: https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf#page=632
[safety]: https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf#page=217
[safety2]: https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf#page=281
[eff]: https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf#page=286
[eff2]: https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf#page=415
[pop]: https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf#page=46
[time]: https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf#page=232
[time2]: https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf#page=282
[windows]: https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf#page=35
[censor]: https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf#page=733
[minutes]: https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf#page=536
