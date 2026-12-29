# What could be recovered for the 193 unresolved citation links?

[Per-link evidence](access.csv) · [Source and access checks](routes.csv) · [Original findings](../direct-citations/README.md) · [Offline checks](check.py)

We located **76 citation contexts** across 68 article copies and eight indexed passages. **117 links remain unresolved**. Of the 52 links with a PMC identifier, 50 yielded context. The rows correspond one for one to the [193 unresolved records in the frozen ledger](https://github.com/rndaom/asthma-audit/blob/31fce44e954321e1966993ad76ae7616e10f03bc/research/replications/direct-citations/citations.csv), in the same order. The original 171 reviewed links are outside this follow-up.

## A review repeats a disputed occupational asthma estimate

In [section 4, reference 99](https://www.mdpi.com/2076-3298/12/10/382), item 20 reports an odds ratio of **1.397 (1.09–1.96)** for women. The review's Table 3 gives **1.40 (1.08–1.96)**. The text matches the point estimate and the rounded limits in [Ahmed et al., Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC8761047/). The original lower limit of 1.092 rounds to 1.09. The source of the table’s 1.08 is unclear.

The [earlier check](../scit-rct-review/README.md) found that the coefficient 0.434 implies an odds ratio of 1.543. With the printed standard error 0.175, the coefficient gives a two-sided Wald P of 0.0131 while the log of 1.397 gives 0.0561. The repeated estimate cannot resolve the conflict. [Item 16, manuscript p. 8 and the Ahmed row](https://idus.us.es/bitstreams/bf3b02eb-db2d-44c3-9255-53b8974a648a/download) describes a significant sex difference. The unadjusted comparison also supports that wording, so reliance on the adjusted row is uncertain.

## Two hospitalization percentages need their denominators

Both passages below cite [Izquierdo et al., Tables 2–3 and Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC7651839/). These questions are separate from the [mortality estimate in Table 4](../direct-citations/README.md).

- [Item 32, Discussion, reference 39](https://pmc.ncbi.nlm.nih.gov/articles/PMC12433278/) calls 48.3% and 61.5% hospitalization rates. The original describes inhaled corticosteroid use by admission status. If the treatment row and column headings in Table 3 are taken literally, 127/263 admitted patients gives 48.3% and 619/1,006 gives 61.5% across **all infected patients**. The implied share among those outside hospital is 492/743, or 66.2%. Reversing the question to admissions among users and nonusers gives 127/619 and 136/387 under the same assumptions.
- [Item 102, Discussion, reference 86](https://pmc.ncbi.nlm.nih.gov/articles/PMC8022341/) describes 0.23% hospitalized among those with COVID-19. The figure matches 2/865 among **all patients on biologics**. The original Results report two admissions among 20 infected patients on biologics. Table 3 lists 18 infected, giving 11.1% instead of 10% for two admissions. Neither 2/20 nor 2/18 gives 0.23%. Reference 86 is outside the review's stated list of included studies (3, 9, 11–62).

The first comparison also gives a numerical clue. Treating the admitted group and the overlapping total as independent yields 0.58 (0.44–0.77), matching the original odds ratio and limits. Overlap violates that calculation's independence assumption. Comparing the admitted group with its complement gives 0.48 (0.36–0.63). These are conditional reconstructions. They cannot determine the authors' analysis, repair the treatment labels or establish an effect of therapy.

## Other uses and limits

| Result in the ledger | Links | Evidence |
|---|---:|---|
| estimate | 1 | Item 20 repeats the disputed point estimate. |
| direction | 2 | Item 16 above and [item 80, Discussion, reference 12](https://pmc.ncbi.nlm.nih.gov/articles/PMC9240101/). The latter describes the direction of the Spanish mortality comparison without quoting the disputed odds ratio. |
| secondary | 4 | Items 32 and 102 above, plus items 26 and 136 below. |
| included | 1 | [Item 177, Study selection](https://pmc.ncbi.nlm.nih.gov/articles/PMC8661061/) includes reference 52 in the range 23–69. Eligibility does not identify which estimate entered a pool. |
| version | 1 | [Item 94, reference 24](https://pmc.ncbi.nlm.nih.gov/articles/PMC8236934/) cites the [preprint](https://doi.org/10.1101/2020.07.24.20161596). Use of the journal version is unconfirmed. |
| other | 67 | Located passages concern other findings, methods or background. |
| unresolved | 117 | No attributable passage verified. |

[Item 26, Overall asthma control, reference 43](https://patsjournal.org/asthma-control-among-teenagers-attending-the-respiratory-outpatient-clinic-of-an-academic-hospital-in-pretoria-south-africa/) repeats 73% controlled at transition. [Dufrois et al., Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC8909487/) report 31 controlled. Neither all 54 transitions nor the 52 people counted across the three control categories yield 73% with that numerator. [Item 136, table row 46](https://aujmsr.com/pathobiological-bases-of-asthma-covid-19-interaction-a-theoretical-viewpoint/) names four comorbidities and gives three odds ratios. These match the first three in Izquierdo Table 1. The fourth, 1.35 for obesity, is absent from the row.

Ten November 2021 journal PDFs had no identifiable reference to the Spanish study on inspection of the extracted text and references. The issue links multiple articles together, including [item 157, reference 15](https://www.mejfm.com/November%202021/Covid%20and%20Asthma.pdf), which cites it. We cannot determine why the other links were indexed. They remain unresolved, including item 117 with inconsistent DOI printing. Text extraction can miss citations.

## Reading the files

Checks on 29 December 2026 UTC started with existing article caches. We read 41 PMC XML files, 27 other article copies and eight passages indexed from PMC. The eight passages permit local attribution only. SHA-256 values identify retrieved article files including the ten additional PDFs with no located target. Grouped citations cannot assign a claim to one source. No count measures reliance, effect on care or the frequency of errors outside this set.

For the 152 links without usable PMC XML, routes.csv records Crossref lookups, article URLs and additional file routes. Its Crossref URLs are individual equivalents of batched DOI queries. Positions count deposited entries from one and can differ from printed numbers. The target DOI matched a structured entry in 123 lists. Missing matches can reflect incomplete deposits. The 11 PMC listings had no article files. The [Europe PMC PDF request for item 102](https://europepmc.org/articles/PMC8022341?pdf=render) returned HTTP 403 and we stopped that route. We also used Europe PMC metadata and [OpenAIRE](https://api.openaire.eu/) for alternative locations. OpenAIRE labels for 111 remaining candidates describe metadata, without guaranteeing access or a version match.

For item 162, the target is reference 31 in PubMed and entry 30 in Crossref. We used the PubMed sequence for the PMC passage.

A host pause records a URL identified but left unrequested after an earlier failure. Redirect pages, challenges and connection errors reflect the access attempt on that date. A blank additional route means none recorded. Other public copies may exist.

From the repository root run `python3 research/replications/direct-citation-access/check.py`. It checks the frozen file digest, ordered identifiers, source fields and counts, and repeats the arithmetic. Passage interpretation requires the linked originals.
