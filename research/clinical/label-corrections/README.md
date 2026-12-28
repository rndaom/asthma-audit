# Two corrections to asthma summaries

Checked 28 December 2026. This review compares historical documents. It provides no prescribing or dosing advice. Both journals issued explicit corrections. One unrevised secondary copy was retrievable. Neither notice establishes deliberate misconduct or documents a patient outcome.

## BMJ summary and original UK guidance

The [BMJ summary](https://www.bmj.com/content/390/bmj.r1162) appeared on 21 July 2025. Its [18 August correction](https://www.bmj.com/content/390/bmj.r1735) identifies the accompanying infographic. The error switched the pharmacological class from antagonist to agonist. The indexed HTML notice gives the original as “leukotriene receptor agonist” and the replacement as “leucotriene receptor antagonist”. The indexed [PDF notice](https://www.bmj.com/content/bmj/390/bmj.r1735.full.pdf#page=1) and NICE use the spelling with k. The substantive correction reverses the mechanism. The notice gives no change in dose.

The source guideline, [BTS/NICE/SIGN NG245](https://www.nice.org.uk/guidance/ng245/chapter/Recommendations), was published on 27 November 2024. Recommendations 1.7.5, 1.8.4 and 1.9.5 and the terms section use the antagonist label. I checked all three official pharmacological algorithm PDFs linked from [NICE resources](https://www.nice.org.uk/guidance/ng245/resources) by inspecting the abbreviation keys.

| Official document | Footer update | Expansion of LTRA |
|---|---|---|
| [Algorithm C](https://www.nice.org.uk/guidance/ng245/resources/algorithm-c-pharmacological-management-of-asthma-in-people-aged-12-years-and-over-bts-nice-sign-pdf-13556516367) | November 2024 | Leukotriene receptor antagonist |
| [Algorithm D](https://www.nice.org.uk/guidance/ng245/resources/algorithm-d-pharmacological-management-of-asthma-in-children-aged-5-to-11-years-bts-nice-sign-pdf-13556516368) | November 2025 | Leukotriene receptor antagonist |
| [Algorithm E](https://www.nice.org.uk/guidance/ng245/resources/algorithm-e-pharmacological-management-of-asthma-in-children-under-5-bts-nice-sign-pdf-13556516369) | November 2024 | Leukotriene receptor antagonist |

C and E carry dates before the BMJ summary. D is a later version. These are the official algorithms, separate from the BMJ graphic. The evidence supports an error in the secondary graphic. It gives no basis for attributing that reversal to the source guideline. Direct BMJ retrieval returned an access challenge. The indexed notices establish the correction, but I could not visually compare the original and amended BMJ graphics.

## JAMA adult review and surviving earlier text

The [18 July 2017 review](https://jamanetwork.com/journals/jama/article-abstract/2643767) was followed by an [October 24 correction](https://jamanetwork.com/journals/jama/fullarticle/2658296), also [archived by PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC12549148/). The affected cell is in Table 2, printed page 281, long-acting muscarinic antagonist row, usual dosing column. The journal changed “1 puff daily” to “2 inhalations once daily”. This doubled the stated number of inhalations while keeping the same frequency. These are quotations from a historical erratum. They do not establish what any patient used.

A [public transcription of the review](https://www.readkong.com/page/diagnosis-and-management-of-asthma-in-adults-a-review-8024831) still displayed the original entry next to tiotropium when checked. Its pages carry 26 July 2017 source-download marks, before the correction. The upload date and subsequent readership are unknown. The evidence supports persistence of a pre-correction copy, with no demonstration of knowing republication after the correction. Searching only for the old phrase can falsely match a separate combination-drug row. The specific medicine and table position matter.

The journal says the online article was corrected. The direct full article returned HTTP 403, so I could not independently inspect its current Table 2. The archived notice and public transcription establish what changed. The [2015 US FDA label for Spiriva Respimat, page 3](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2015/207070Orig1s000lbl.pdf#page=3) agrees with the corrected count for that product. The FDA text was available through the indexed PDF, while the direct request returned an error page. The comparison is limited to that formulation and asthma indication.

## Scope and reproducibility

- Cross-checked PubMed relationships via Europe PMC. [PMID 40691008](https://pubmed.ncbi.nlm.nih.gov/40691008/) links to [40825604](https://pubmed.ncbi.nlm.nih.gov/40825604/). [PMID 29067403](https://pubmed.ncbi.nlm.nih.gov/29067403/) corrects [28719697](https://pubmed.ncbi.nlm.nih.gov/28719697/).
- Searched the public web using each original DOI with the old and new phrases, then journal titles and the drug name or abbreviation. Excluded correction notices quoting both variants from the stale-copy count. A [teaching slide search result](https://www.wvctsi.org/media/12910/asthma-talk-resident-talk-2017-9-28.pdf#page=29) returned HTTP 404 on direct retrieval and is excluded. Search snippets and apparent duplicate uploads were not counted as independent evidence.
- Run `python3 search.py` for the [Europe PMC citation search](https://europepmc.org/doc/EBI_Europe_PMC_Web_Service_Reference.pdf#page=64). It queries records citing each original, first without a phrase, then with each specified phrase. [Recorded results](screen.csv) are a snapshot. A search match may concern another drug or quote a correction. Indexed text can miss figures, paywalled content and alternative wording. These searches cannot establish exhaustive absence or harm.

The query returned 153 records citing the JAMA original. Each phrase matched only the JAMA correction itself. Nine records cited the BMJ original, with no exact old or new phrase hits. The BMJ correction itself was not retrieved by those phrase filters despite quoting both terms, illustrating a coverage gap. The counts describe search results, not a completed manual review of 162 full texts.
