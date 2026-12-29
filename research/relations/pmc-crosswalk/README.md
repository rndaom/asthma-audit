# PMC links for correction references without a partner PMID

29 December 2026 · [114 references](links.csv) · [Source keys and checksums](sources.csv)

**The 114 references connect 108 source PMIDs to 111 distinct correction notices.** For 109 `ErratumIn` references the paper points to a notice, with a notice PMCID in every case and a notice DOI in 66. Five `ErratumFor` references start at a notice and identify the corrected paper by DOI. [One notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC13546819/) has four different DOI targets. Ten of the 71 partner DOIs already appear in the citation.

| Frozen reference inventory | References | Source PMIDs | Candidates | Included |
|---|---:|---:|---:|---:|
| [Direct](../unkeyed/references.csv) | 1,029 | 994 | 111 | 63 |
| [PubMed](../../abstracts/pubmed-unkeyed/references.csv) | 1,197 | 1,168 | 38 | 36 |
| [Complementary MED](../../abstracts/med-links/unkeyed.csv) | 53 | 50 | 18 | 15 |
| Total | 2,279 | 2,212 | 167 | 114 |

The screen counts references, including repeated sources. The [separate 99-target notice](../../abstracts/pubmed-recheck/README.md) stays outside this table. In the CSV, `row` is the direct ledger’s `source_row` or the one-based data row in the complete PubMed or MED file. The direct group includes 41 earlier `no_local_match`, 11 `pmcid_lead_only` and 11 `citation_only_candidate` rows.

## What the links establish

The archived PMC front matter supplies the literal source PMID and a partner identifier in the applicable role. Thirteen references have both `correction-forward` and `corrected-article` links, 11 have only the former and 90 only the latter. The two XML columns identify supporting files. A correction can itself be corrected. For example, [PMC1909149](https://pmc.ncbi.nlm.nih.gov/articles/PMC1909149/) links back to [the paper](https://pubmed.ncbi.nlm.nih.gov/7912155/) and forward to [PMC1909547](https://pmc.ncbi.nlm.nih.gov/articles/PMC1909547/).

For journal citations the check compares the normalized journal abbreviation, year, volume, issue when cited, and first page or electronic locator. It uses the nested `fpage` in forward links. Five `page` attributes carry an extra suffix, for example `428b` alongside `fpage` 428. Ten references match a DOI directly, including five DOI-form electronic locators. No identifier is inferred from a page or title.

Earlier notice ledgers contain the notice PMCID for 103 rows. The other 11 have a source PMID entry. These columns show record presence only. Eight references also match the [trial audit](../../clinical/correction-trials/corrections_audit.csv) by PMID and citation. This crosswalk leaves historical assessments intact and makes no judgment about correction content or impact.

## Limits and replay

Of 167 candidates found in retained article XML, 37 direct references already had a DOI or a prior assignment, and five were covered in the [Thorax](../thorax-16055613/README.md), [European Respiratory Review](../err-21357889/README.md) and [record role](../../notices/record-roles/README.md) checks. Four lacked a partner ID, five differed in page, volume or year, and two had a journal abbreviation or page suffix difference. Local coverage is incomplete. Absence from this crosswalk cannot rule out a link.

Run `python3 check.py` here to check the published references, earlier ledgers and counts. From the repository root, `python3 research/relations/pmc-crosswalk/check.py --cache .` also verifies the 58 listed XML files if retained locally. This replays the included links. It does not search for additional candidates or retrieve files.
