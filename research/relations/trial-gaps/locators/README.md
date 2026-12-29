# Eleven correction citations in trial-indexed reports

29 December 2026 · [Trial screen](../README.md) · [Page matches and checksums](pages.csv)

Two records on the cited pages reference the original article DOI. A third matches its title. **None of the twelve searches established what changed.** The first five rows cover acute or challenge studies. The other six include mixed populations, follow-up and studies without established random allocation.

| Row and article PMID | Indexed erratum | Evidence in the saved Crossref records |
|---|---|---|
| 150 · [1346562](https://pubmed.ncbi.nlm.nih.gov/1346562/) | Ann Allergy 1992, 68(5), 390 | No records returned for the print month. |
| 157 · [1430708](https://pubmed.ncbi.nlm.nih.gov/1430708/) | J Allergy Clin Immunol 1993, 91(4), 966 | The [correction](https://doi.org/10.1016/0091-6749%2893%2990357-l) points to its own DOI in both update fields. The [article](https://doi.org/10.1016/0091-6749%2892%2990109-f) has a different DOI. |
| 895 · [7587422](https://pubmed.ncbi.nlm.nih.gov/7587422/) | Chest 1996, 109(2), 592 | Two records titled Errata, [592-a](https://doi.org/10.1378/chest.109.2.592-a) and [592-b](https://doi.org/10.1378/chest.109.2.592-b), share the page with an [unrelated item](https://doi.org/10.1378/chest.109.2.592) and the [end of another](https://doi.org/10.1378/chest.109.2.591-c). Neither erratum identifies a target. |
| 935 · [8358180](https://pubmed.ncbi.nlm.nih.gov/8358180/) | Pulm Pharmacol 1993, 6(4), 287 | One [erratum](https://doi.org/10.1006/pulp.1993.1038) on this page. No target link. |
| 974 · [8970342](https://pubmed.ncbi.nlm.nih.gov/8970342/) | Am J Respir Crit Care Med 1997, 155(4), 1491 | The sole [indexed item](https://doi.org/10.1164/ajrccm.155.4.9105103) on the page concerns a different topic. A notice could share the page. |
| 196 · [15215002](https://pubmed.ncbi.nlm.nih.gov/15215002/) | Pediatr Crit Care Med 2004, 5(6), 590 | The [erratum](https://doi.org/10.1097/00130478-200411000-00018) has one reference. Crossref supplies the matching article DOI. Year, volume and first page agree, though the reference omits “Pediatr” from the journal name. |
| 263 · [16176400](https://pubmed.ncbi.nlm.nih.gov/16176400/) | Pediatr Allergy Immunol 2006, 17(4), 318 | The [page 318 record](https://doi.org/10.1111/j.1399-3038.2006.00382.x) has the same normalized title and a publisher-supplied reference to the article DOI. The [comment on page 315](https://doi.org/10.1111/j.1399-3038.2006.00399.x) also cites the study. |
| 396 · [18031559](https://pubmed.ncbi.nlm.nih.gov/18031559/) | Clin Exp Allergy 2008, 38(2), 383 | The [page 383 title](https://doi.org/10.1111/j.1365-2222.2007.02931.x) matches after normalization. No reference or target link. |
| 577 · [20858152](https://pubmed.ncbi.nlm.nih.gov/20858152/) | J Asthma 2011, 48(6), 650–652 | [Corrigendum](https://doi.org/10.3109/02770903.2011.589639) covers the cited range. No target link. |
| 853 · [2837106](https://pubmed.ncbi.nlm.nih.gov/2837106/) | Allergy 1988, 43(5), 399 | [Erratum](https://doi.org/10.1111/j.1398-9995.1988.tb00436.x) on this page. No target link. |
| 914 · [7942023](https://pubmed.ncbi.nlm.nih.gov/7942023/) | Acta Paediatr Sin 1994, 35(6), 565 | Separate November and December searches both returned zero records. |

These are bibliographic leads. A reference can support a link without specifying the role of the citing record. Title matching ignores case, markup, spacing and punctuation. The checks preserve the earlier classifications.

Each Crossref works search used the print ISSN and the same year-month for both print-date bounds. The three empty responses have identical content and checksums. We checked all 279 returned records for page overlap and searched 4,433 deposited references for the study DOIs where available. None of the nine candidates had an abstract in the responses. Incomplete deposits, date differences and shared pages limit identification.

Run `python3 check.py` to compare the ledger with the [screen](../screen.csv) and [original references](../../unkeyed/references.csv). For offline source checks, add `--crossref DIR --direct DIR` with the saved print responses and numbered Europe PMC pages.
