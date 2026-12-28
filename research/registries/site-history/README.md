# Site exclusions in 31 asthma-linked studies

Checked 28 December 2026 UTC. [Audit table](audit.csv) gives one row per trial, including the primary result, enrollment and analysis counts, article disclosure, plan timing, alternative analyses, regulatory evidence and access limits. [History table](history.csv) and [history notes](history.md) distinguish when a change was publicly visible from when a decision was made.

All 31 records marked “reported GCP or integrity exclusion” in the [earlier screen](../duplicates/quality.csv) were checked. This is a selected set. It cannot estimate misconduct prevalence. Some trials studied skin disease, nasal polyps, rhinitis or respiratory infection and only a subset of outcomes concern asthma. Site-level concerns justify checking whole-site removals, but the number removed does not count individual falsifications. Do not sum participants across extensions, pooled results or different populations.

## Results worth checking first

- The [early reports](early/README.md) resolve the IA05 gap. Of 628 treated, one was never randomized. Two sites account for 51 of 627 randomized, leaving 576 for efficacy. The FDA analysis including those sites retains the direction of the exacerbation result. The [fluticasone reports](fluticasone/README.md) identify another 19 and 20 efficacy exclusions. Ten withdrawals at a closed site in the first trial are only a subset.
- In [ADhere](lebrikizumab/README.md), the week 16 skin assessment changed from an adjusted difference of 11.3 percentage points with all sites (p=.110) to 18.3 after removing one site (p=.011). The eligibility problem was detected after unblinding. The agency reviews explain the clinical rationale. No equivalent paired asthma control estimate was found.
- [SWIFT-1 and SWIFT-2](depemokimab/README.md) retained their exacerbation rate ratios to two decimal places with the sites included. [PATHWAY](other/README.md) has original and corrected estimates. [FRONTIER-3](extensions/README.md) reports unchanged interpretation after a post-unblinding check without providing the paired estimates.
- [KALOS and LOGOS](KALOS-LOGOS.md) have 4,311 individual safety records and 4,304 efficacy records. Seven repeats in LOGOS explain this gap. The pooled safety table has 4,309, two fewer than the individual sum, still unresolved. [VATHOS and LITHOS](../../trial-followup/vathos.md) separate site exclusions, repeated enrollment and endpoint contributions. See also [Japan](../../japan/medipharma.md).
- [WAYFINDER](../../trial-followup/wayfinder.md) changed the account of treatment starts between EU result versions. [PERFORM](../PERFORM.md) has an unresolved conflict between the withdrawal narrative and records added in supportive analyses. The [timing review](history.md) distinguishes those issues from enrollment revisions.

## Reading the table

There are 28 numerical exclusion counts with trial-specific definitions, one mixed consent or fraud category in the RSV extension and two unknown site counts. For FpS-AS-201 and 202 the conditional upper bounds within the full analysis sets are 35 and 26. They are not estimates.

The publication column distinguishes 17 explicit disclosures, one correction, one discrepant flow, eight abstract-only checks, two abstract-plus-supplement checks, one partial text search and one study without a located main paper. Abstract silence cannot establish nondisclosure. Sources and search terms are given in the linked case reports. Regulatory links can also identify an agency-hosted sponsor filing. Such filings are sponsor evidence.

Nine rows have paired numerical efficacy evidence, including PATHWAY's corrected comparison, and AGILE has a paired primary safety analysis. Five more have site-inclusive safety evidence only, two have larger efficacy populations with unverified site inclusion, one gives a qualitative comparison and 13 have no located restoration. These categories describe the evidence found, without assuming that restoring unreliable data is preferable. Missing-data checks, excluding another site, or retaining listings do not answer the same question.

## Files and reproduction

- [Primary measurements](primary.csv) covers all 62 US results labeled primary. It includes 180 measured entries and two explicit zero-person comparator rows. [Tests](tests.csv) contains 52 reported analyses. Indices and array locators start at one in the full results list. Use the trial report for contrast direction. The pooled KALOS and LOGOS result is repeated in both records.
- [Serious events](serious-events.csv) contains 100 reporting groups with periods and denominators. Eight studies retain sites in US event summaries, 20 exclude them including LOGOS per the tables, two appear inclusive without confirmation and one has no adverse-event collection. Repeated follow-up periods and induction and maintenance groups can overlap.
- [History notes](history.md) link the source extracts, [documents](documents.csv), [country records](countries.csv), [EU versions](eu-versions.csv), [CTIS](ctis.csv) and [supplementary searches](eu-lookup.csv). The US history is sampled. No full continuous version log was available.
- [Assessments](assessments.csv), the six linked review tables and [follow-up cases](followup.csv) contain the manual judgments. Use Python 3 from this directory. The local rebuild below uses the previously retrieved records in scratch. Numerical checks use aggregate public data only.

```sh
python -B primary.py
python -B compare.py
python -B comparison.py
python -B rsv.py
python -B kalos.py
(cd fluticasone && python -B counts.py)
python -B build.py
python -B validate.py
```

For fresh sources run documents.py first, followed by snapshots.py, archives.py, earlier.py, trec.py, european.py, countries.py, versions.py, lookup.py and ctis.py before the local rebuild. The scripts use the parent registry inventories or public URLs, curl, pdftotext and Python with requests for CTIS. The 2017 and 2019 archives are large streaming transfers on first use. The scripts retain only selected XML records. Live records can change. Archive revisions and cohort checks guard against silently mixing versions. Manual assessments require review if sources change.
