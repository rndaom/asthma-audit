# Correction references for two European Respiratory Journal trials

29 December 2026 · [Four references](notices.csv) · [Original inventory](../unkeyed/references.csv)

**All four correction references have candidate DOIs.** The original audit supplied the first DOI for each trial. Crossref records checked on 29 December support the other two by title, original article pages and notice location. The retained files include one publisher access page and no verified notice text. Both trials retain the [original audit](../../clinical/correction-trials/corrections_audit.csv) classification `access_limited_content_unverified`. The search leads in the earlier notes cannot establish what changed or whether either trial’s results were affected.

## CT-064 · [PMID 16264042](https://pubmed.ncbi.nlm.nih.gov/16264042/)

The [shard 2 audit](../../clinical/correction-trials/shard2_audit.csv#L18) records `publisher_http_403_cloudflare_both_notices`. The retained publisher log supports that status for the first notice only.

- **Row 268, December 2005, page 1191.** Two Crossref entries share this page. The title prefix and page label `1191.2-1191-a` support [10.1183/09031936.05.50028305](https://doi.org/10.1183/09031936.05.50028305). The log and saved 5,233-byte response correspond to this DOI.
- **Row 269, August 2011, page 491.** The earlier Crossref search returned HTTP 429. The publisher log has no second entry for this trial. A later [exact DOI lookup](https://api.crossref.org/works/10.1183/09031936.60028305) places [10.1183/09031936.60028305](https://doi.org/10.1183/09031936.60028305) in volume 38, issue 2, page 491. Its title cites the 2005 trial on pages 819–828. The content described in the [shard 2 notes](../../clinical/correction-trials/shard2_notes.md#L62) remains unverified.

## CT-072 · [PMID 17107988](https://pubmed.ncbi.nlm.nih.gov/17107988/)

The [shard 3 audit](../../clinical/correction-trials/shard3_audit.csv#L19) reports HTTP 403 for both notices. The [notes](../../clinical/correction-trials/shard3_notes.md#L51) say “ERJ HTTP 403 (both errata)”. No individual publisher responses for these two references were located in the retained shard. This limits independent verification of the reported attempts.

- **Row 333, June 2007, page 1286.** The [OpenAlex record](https://openalex.org/W4236566740) matches the trial title and original pages 682–689. Its PDF path includes `1286.2`, supporting [10.1183/09031936.50095906](https://doi.org/10.1183/09031936.50095906). The saved metadata gives 31 May 2007 and an open-access flag. PubMed cites the June issue.
- **Row 334, September 2008, page 822.** The [exact DOI record](https://api.crossref.org/works/10.1183/09031936.60095906) places [10.1183/09031936.60095906](https://doi.org/10.1183/09031936.60095906) in volume 32, issue 3, with page label `822.1-822`. Its title cites the 2007 trial on pages 682–689. The [shard 3 table heading](../../clinical/correction-trials/shard3_notes.md#L42-L46) explicitly marks its search leads unverified.

Neither later Crossref record specifies the corrected work in a structured relation or provides an abstract. The matches identify likely notices without establishing the changes.

## Reproduction

Run `python3 -B research/relations/erj-corrections/check.py` to check the trial IDs, four references, historical wording and classifications against the published files. Add `--cache DIR` for the retained PubMed XML, metadata searches and CT-064 access record. Use the parent of the original `shard2` and `shard3` cache directories. Add `--crossref DIR` to check the two linked Crossref JSON records saved as `60028305.json` and `60095906.json`. The check makes no network requests.
