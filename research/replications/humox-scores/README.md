# Changes in asthma severity scores in HUMOX

Two changes in [Table 2](https://doi.org/10.1371/journal.pone.0263044.t002) cannot be ordinary mean changes among all children with both observations if the published group sizes, means and SDs are correct. The same numbers appear in the [journal PDF](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0263044&type=printable) and [version 1 XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC8812987.1/PMC8812987.1.xml).

| Group and time | Baseline mean (SD), n | Follow-up mean (SD), n | Printed change (95% CI) | Outer bounds on paired mean change |
|---|---|---|---|---|
| Cold humidified oxygen, 6 hours | 5.79 (0.80), 19 | 9.00 (1.27), 9 | −0.2 (−1.8 to 1.4) | +1.464 to +4.956 |
| Standard oxygen, 2 hours | 6.11 (1.20), 18 | 5.41 (1.28), 20 | +0.6 (−1.2 to 0.0) | −1.139 to −0.261 |

Table 1 gives 21 children in the cold group. At least 19 + 9 − 21 = 7 and at most 9 have both scores. Even with seven pairs the change must be positive. All 18 baseline observations in the standard group must have a follow-up because all 20 children were observed at two hours. A missing minus sign would place the standard group's estimate at the midpoint of its interval and within the bounds. The cold group's interval already centers on −0.2. Neither the summaries nor the interval identify which field to change.

## Checking missing observations

For a subset of k out of n scores whose mean differs from the full mean by d, the remaining scores must offset that difference. The two subsets contribute at least k·n·d²/(n−k) to the sum of squared deviations, even with no variation inside either subset. This sum is at most n·SD² under either common SD convention. Therefore |d| ≤ SD·√((n−k)/k), with zero shift when k = n. The calculation enlarges each SD and each mean range by half its last printed unit and subtracts the baseline range from the follow-up range. These are deterministic limits, separate from sampling uncertainty.

The [methods and results](https://doi.org/10.1371/journal.pone.0263044) report no imputation and warn that missing assessments and completed treatments limit interpretation by six hours. A different analysis subset, weighting, time definition or transcription error could change the comparison. The other 13 group visits pass this necessary check for at least one overlap size. The two discrepancies affect interpretation of the score trajectories. They do not establish a treatment difference or resolve the pilot's feasibility questions.

## Time to step down treatment

The abstract lists the standard, heated and cold groups in that order just before the time to switch from nebulised to inhaled treatment. It gives 5.6 (SD 14.3), 35.1 (28.2) and 32.7 (20.1) hours. The results explicitly assign 25.6 (14.3) hours to standard oxygen, with the other two pairs unchanged. The two summaries differ by 20 hours even after aligning groups by SD. A dropped digit would explain the difference. The available summaries cannot establish which value is correct.

### Earlier report and correspondence

The indexed text of the [2018 conference abstract, OA341](https://doi.org/10.1183/13993003.congress-2018.OA341) reports 258 screened, 66 recruited and group sizes of 25, 21 and 20. [Figure 1 of the final paper](https://doi.org/10.1371/journal.pone.0263044.g001) distinguishes 258 screened in person from 675 potential participants identified. The conference table gives mean hours to step down treatment with 95% confidence intervals. In heated, cold and standard order the values are 36 (23–49), 32 (22–43) and 26 (19–33). The standard estimate agrees with 25.6 hours to the nearest hour. The other two means differ from the rounded final results. Direct access to the conference page returned HTTP 403, so this comparison relies on the indexed publisher table.

The [second decision letter](https://doi.org/10.1371/journal.pone.0263044.r003) queried the 5.6 hours in the abstract and suggested 35.6. In [the reply to the fourth editor comment](https://pmc-oa-opendata.s3.amazonaws.com/PMC8812987.1/pone.0263044.s012.docx), the authors say the issue was corrected without specifying a replacement. The published abstract still gives 5.6. The proposed 35.6 also differs from the Results. The correspondence leaves the discrepancy unresolved.

On 29 December 2026 UTC, [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/35113903/citations?format=json) and [PubMed](https://pubmed.ncbi.nlm.nih.gov/35113903/#citedby) each linked one citing article, the same [2019 congress report](https://doi.org/10.1183/23120541.00241-2018). Its [reference 41](https://pmc.ncbi.nlm.nih.gov/articles/PMC6487274/#C41) explicitly identifies OA341 from 2018. The [archived XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC6487274.1/PMC6487274.1.xml) associates that entry with the 2022 paper's identifiers. The 2019 passage discusses tolerability and treatment escalation. It gives neither the step-down times nor the disputed score changes. This link provides no evidence of subsequent reuse of the 2022 values. Other citations may be unindexed.

## Reproduction

Run `python3 check.py` with Python 3.10 or later to reproduce [all 38 overlap checks](bounds.csv) for the 15 visits. Add `--online` to verify the XML digest, arm totals and Table 2 entries. The [original screen](../../fulltext/review-17500/adjudications.csv) flagged the standard group interval at REV17500-19.

Checked 29 December 2026 UTC. The [archive catalog](../../discovery/pmc/versions.csv) lists one version. [Europe PMC](https://europepmc.org/article/MED/35113903) and the Crossref updates query for the article DOI returned no linked correction. Unindexed revisions and individual pairings remain unverified.
