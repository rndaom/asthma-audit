# SMART and the corrected salmeterol death rate

**The authors identified the source of the error.** In [September 2006 correspondence, first page, right column](https://citeseerx.ist.psu.edu/document?doi=b1a57e04acdcdee85fbed2da766158badf10198e&repid=rep1&type=pdf#page=1), [Harold Nelson and Paul Dorinsky](https://doi.org/10.1016/S0012-3692%2815%2952816-X) answered Malcolm Sears's challenge. They reported that the Discussion had inadvertently substituted the rate for **both trial arms combined** for the salmeterol rate. [PubMed indexes the exchange](https://pubmed.ncbi.nlm.nih.gov/16963699/) on pages 928–929. This resolves the population attribution. The exact person-time calculation remains unverified.

## What changed

The [January 2006 article, Discussion, pp. 25–26](https://www.rima.org/web/medline_pdf/Chest2006_15-26.pdf#page=12) reported 1.22 asthma deaths per 1,000 person-years for salmeterol. The [May erratum, p. 1393](https://www.rima.org/web/medline_pdf/Chest2006_15-26.pdf#page=15) corrected it to 1.98, an increase of 0.76 per 1,000 person-years. Both figures are below the UK rates cited by the authors, who cautioned against direct comparisons. The correction concerned the descriptive comparison. The trial's 28-week counts and comparative estimates already appeared in the January article.

| Outcome | Salmeterol, 13,176 | Placebo, 13,179 | Published relative risk (95% CI) |
|---|---:|---:|---:|
| Primary respiratory death or life-threatening respiratory event | 50 | 36 | 1.40 (0.91–2.14) |
| Secondary asthma death | 13 | 3 | 4.37 (1.25–15.34) |

[Original abstract and article](https://pubmed.ncbi.nlm.nih.gov/16424409/), Methods pp. 17–18. The primary interval includes one. It also permits clinically substantial harm. The secondary interval excludes one under the final analysis but is wide. The interim analysis used 99% intervals and did not meet the predefined stopping criteria. The authors used life tables to address censoring, so the published relative risk need not equal a simple ratio of proportions.

## Can the person-years be recovered?

The reply identifies the two populations. Assuming all corresponding reported asthma deaths enter the rates, the pooled numerator is 13 + 3 = 16 and the salmeterol numerator is 13. Dividing 1,000 times each numerator by the displayed rate gives the following **implied** totals. The ranges allow ±0.005 for rounding the displayed rate.

| Population | Implied person-years | Rounding range | Estimated medication exposure in years |
|---|---:|---:|---:|
| Salmeterol | 6,565.7 | 6,549.1–6,582.3 | 6,189.5 |
| Both arms | 13,114.8 | 13,061.2–13,168.7 | 12,279.2 |

[Study SLGA5011](https://www.gsk-studyregister.com/trials/SLGA5011), [clinical study report §7.1, Table 11](https://s3.amazonaws.com/ctr-gsk-7381/SLGA5011/2548c4dc-50d3-4a02-ad2b-9d078c52bf70/37208283-4d27-4e37-8835-5f47c72595b8/gsk-slga5011-clinical-study-report-redact-v1.pdf#page=70) gives mean medication exposure of 176.4 days among 12,807 salmeterol recipients and 175.0 days among 25,611 participants overall with exposure data. The last column multiplies these counts by the rounded means and divides by 365. Dividing all reported deaths by those medication years yields 2.10 and 1.30 per 1,000 respectively. This is a diagnostic mismatch. The exposure summaries omit 369 and 744 records respectively. There is no demonstration that the numerators match those subsets. Neither ratio is a valid replacement for the reported rate.

The [report's statistical appendix §§8.5–8.6](https://s3.amazonaws.com/ctr-gsk-7381/SLGA5011/2548c4dc-50d3-4a02-ad2b-9d078c52bf70/37208283-4d27-4e37-8835-5f47c72595b8/gsk-slga5011-clinical-study-report-redact-v1.pdf#page=1601) specifies different date rules for medication exposure and survival follow-up, including different defaults for missing stop dates. Table 11 flags imputed stop dates and exposure durations as long as 850 days in the nominal 28-week trial. Median exposure of 197 days cannot supply an exact sum. A reproducible rate requires the event definition, censoring rule and aggregate time at risk by arm. [Arithmetic check](check.py) uses aggregate counts only.

## Separate issues and downstream use

- The [2005 GSK advisory submission, p. 14](https://wayback.archive-it.org/7993/20170405092657/https://www.fda.gov/ohrms/dockets/ac/05/briefing/2005-4148B1_01_01-GSK-Serevent.pdf#page=14) distinguishes preliminary data including six months of further follow-up for a cohort of 25,858 from the final analysis restricted to the 28-week treatment period with 26,355 participants. A treatment period describes the trial window. It does not establish actual inhaler use at each death. The correspondence does not attribute the corrected rate to this window change.
- [FDA-hosted 2006 labeling, Table 3](https://www.accessdata.fda.gov/drugsatfda_docs/label/2006/021077s028lbl.pdf#page=22) reports 13 versus three deaths and an estimated **eight excess deaths per 10,000 people**. The crude difference is 7.59 per 10,000. Eight is a scaled difference here. The original article also describes eight additional cases found through a death-index search (p. 18). Neither figure establishes an eight-death salmeterol numerator. Applying a pooled rate to roughly half the person-time can give about eight by construction.
- A [Cochrane review, Results and Discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC4015854/) assessed mortality using comparative event data, including SMART and SNS. Its SMART discussion describes the approximately fourfold relative increase. No dependence of that comparison or the cited regulatory table on the erroneous descriptive rate was identified. A change in clinical practice caused by the erratum has not been demonstrated.

## Search limits

Checked 28 December 2026. Searches combined SMART, SLGA5011, salmeterol, Sears, Nelson, Dorinsky, 1.22, 1.98, person-years, patient-years, exposure, on-treatment and FDA 2005 briefing. Sources included the paper, correction, exchange, GSK trial register, report RM2003/00111/02 and archived sponsor briefing. The direct FDA briefing route returned an access error. The archived sponsor copy was readable, but I did not locate an independent FDA advisory calculation of these person-years. The FDA label was indexed with its table, although the direct download also returned an error. The search of indexed regulatory records and reviews was targeted. No patient-level reconstruction or comprehensive review of subsequent prescribing was performed.
