# Independent Verification: Direct Table Reuse (`15` Match Groups, `22` PMCIDs)

Access date: `2026-12-28`

Source inventories: `research/fulltext/patterns/matches.csv` (`30` rows, `15` pairwise match groups) and `research/fulltext/direct/files.csv` (`22/22` unique `.1.xml` SHA-256 digests matched verbatim after sequential downloads from PMC OA S3).

## 1. Deliverables

- [check_direct_table_reuse.py](check_direct_table_reuse.py): standalone Python 3 stdlib script embedding verbatim metadata extracted on `2026-12-28`; reproduces all three CSVs byte-identically in an isolated temporary directory without external files.
- [articles.csv](articles.csv): `22` unique PMCIDs (`16` columns) with byte counts, full `.1.xml` SHA-256 digests verified against `direct/files.csv`, PMIDs, DOIs, article types, publication dates, journals, titles, authors, table counts, PMC version/current status, and extracted trial registry IDs.
- [match_groups.csv](match_groups.csv): `15` match groups (`20` columns) spanning `11` unique article pairs, with normalized author-surname overlap/Jaccard, shared registry IDs, table captions/labels, cell-level equality, cross-citations, factual classification, and notes.
- [notices_check.csv](notices_check.csv): `22` rows (`12` columns) documenting PubMed `CommentsCorrectionsList` (`20/20` PMIDs HTTP `200`; `2` records without PMID in XML), CrossRef work updates/citations (`22/22` DOIs HTTP `200`), and OpenAlex status (batch query HTTP `429`, rate-limited, not retried).

## 2. Classification Summary (`15` Groups / `11` Unique Pairs)

| Classification | Groups | Unique Pairs | Summary |
| --- | ---: | ---: | --- |
| `corrigendum_or_reprint` | `5` | `4` | Publisher-linked errata/corrections (`G06`, `G08`, `G12`, `G13`) and one corrected republication linked via `PMC8530193` (`G03`) |
| `duplicate_pmc_deposit_or_republication` | `4` | `2` | `Critical Care` duplicate republication (`G01`, `G02`, `G15`) and simultaneous `JACC` / `JACC Case Reports` co-publication (`G09`) |
| `cited_shared_cohort_baseline_table` | `3` | `3` | Cross-cited baseline/material tables: rat chow spec (`G05`), extract GC-MS (`G10`), and `NL5317` cohort demographics (`G11`) |
| `shared_author_results_overlap` | `3` | `2` | Author *Letter in Reply* reprinting RCT `Table 2` (`G04`) and single-author review vs book chapter reference tables (`G07`, `G14`) |
| `uncited_shared_cohort_baseline_table` | `0` | `0` | None observed |
| `distinct_author_unexplained_overlap` | `0` | `0` | None observed |

Every one of the `15` match groups (`11` pairs) involves **identical or substantially overlapping author teams** (surname Jaccard `0.60–1.00`) and falls into a documented republication, correction, cross-cited material/cohort reuse, letter-in-reply reprint, or single-author reference-table category.

## 3. Group-by-Group Findings

- **`G01`, `G02`, `G15` (`PMC4097141` vs `PMC420044`, `Tables 3/1/5`, `8/8` authors, `duplicate_pmc_deposit_or_republication`):** Same title, authors, journal (*Critical Care*), and epub date (`2004-03-03`), with exact cell-for-cell identical tables. `PMC4097141` (`9 Suppl 3:S14`, `2005`, `10.1186/cc3746`, no PMID) includes an explicit *Editor's note* stating: *"This artcle was previously published in this journal as: Critical Care 8:R112-R121"* (`PMC420044`, `10.1186/cc2835`, `PMID:15025785`).
- **`G03` (`PMC8025916` vs `PMC8530195`, `Table 1 vs Table 1`, `5/5` authors, `corrigendum_or_reprint`):** Same title, authors, and citation (*Tobacco Induced Diseases* `19:81`), published under two DOIs (`10.18332/tid/132833` on `2021-04-07` vs `10.18332/tid/142579` on `2021-10-21`). Linked correction `PMC8530193` (`10.18332/tid/141989`, fetched HTTP `200`) explicitly identifies `132833` as *Original Article*, `141989` as *Correction*, and `142579` as *Corrected Article*. `Table 1` corrects column header `"Smokers (N=4368)"` to `"E-cigarette users (N=4368)"` and adds footnote `a`.
- **`G04` (`PMC7354352` vs `PMC7885161`, `Table 2 vs Table 1 [labeled Table 2]`, `3/5` authors, `shared_author_results_overlap`):** Authors' *Letter in Reply* (`editorial`, *Oman Medical Journal*, `2021`) explicitly cites the original RCT (`ref 2`, `2020`) and reprints `Table 2` verbatim cell-for-cell (correcting footnote typo `"convidence interval"` to `"confidence interval"`).
- **`G05` (`PMC11354849` vs `PMC11643937`, `Table A1 vs Table A1`, `10/15` unique surnames / `11/16` authors, `cited_shared_cohort_baseline_table`):** Standard rat-chow manufacturer specification table (`INCDMI "Cantacuzino"`) reused in two 2024 rat-model papers (*IJMS* and *Nutrients*); `PMC11643937` cites `PMC11354849` (`B -> A`). Two authors share the surname `Zimbru`.
- **`G06`, `G08` (`PMC10522979` vs `PMC10825531`, `T3/T2` and `T2/T1`, `5/5` authors, `corrigendum_or_reprint`):** Bidirectional `correction-forward` / `corrected-article` link (*World Allergy Organization Journal*); `PMC10825531` is the publisher Erratum replacing Tables 2 and 3 (fixing `"NERD"` to `"N-ERD"` and merging the `Asthma attack` row).
- **`G07`, `G14` (`PMC7091307` vs `PMC7120300`, `T2/T2` and `T17/T15 [labeled Table 16]`, `1/1` author, `shared_author_results_overlap`):** Single author Christopher Chang reuses two reference lookup tables (*Asthma prevalence by country* and *Emergency equipment and medication doses in children*) across a *Clin Rev Allergy Immunol* review (`2011/2012`) and a Springer *Bronchial Asthma* book chapter (`© 2012`, epub `2011-05-03`, no PMID). No cross-citation appears between the two texts.
- **`G09` (`PMC8961313` vs `PMC8961314`, `Table 1 vs Table 1`, `10/10` authors, `duplicate_pmc_deposit_or_republication`):** Simultaneous co-publication (`epub: 2022-03-29`) in sister journals *JACC* (`79[21]:2144`, `10.1016/j.jacc.2022.03.346`) and *JACC Case Reports* (`4[10]:567`, `10.1016/j.jaccas.2022.03.013`), with identical `21,868`-character body text and exact identical `Table 1`. `PMC8961314` also has a newer PMC version (`versions=1|2`, `current=2`).
- **`G10` (`PMC11003327` vs `PMC7567342`, `Table 1 vs Table 1`, `5/7` authors, `cited_shared_cohort_baseline_table`):** GC-MS characterization of *Allium cepa* bulb extract across two murine asthma papers; `PMC11003327` (`2024`) explicitly cites `PMC7567342` (`2020`) and states in the `Table 1` footnote: *"Taken with permission from El-Hashim et al. 2020."*
- **`G11` (`PMC6877087` vs `PMC7594027`, `Table 6 vs Table 1`, `7/8` authors, `cited_shared_cohort_baseline_table`):** Baseline demographics of the same `12` healthy and `12` mild asthmatic participants registered under **`NL5317` (`NTR5426`)**; `PMC7594027` (`2020`) explicitly cites `PMC6877087` (`2019`, `ref 15`).
- **`G12` (`PMC4466235` vs `PMC6611634`, `Table 2 vs Table 1 [labeled Table 2]`, `10/10` authors, `corrigendum_or_reprint`):** Bidirectional *PLoS ONE* correction link; `PMC6611634` (`2019`) corrects the `Table 2` footnote rate unit from `"per 1000 person-year"` to `"per 10000 person-year"`.
- **`G13` (`PMC11223352` vs `PMC11954330`, `Table 1 vs Table 1`, `10/10` authors, `corrigendum_or_reprint`):** Bidirectional *Clinical Epigenetics* correction link; `PMC11954330` (`2025`) addresses `Table 1` demographics/otitis-prone rows (raw XML cell shift accounts for the `21` row differences; Unicode vs ASCII hyphen normalized in `Diray-Arce`).

## 4. Notices and Version Status (`2026-12-28`)

- **`0` retractions** were found in PubMed `CommentsCorrectionsList` (`20/20` PMIDs HTTP `200`; `PMC4097141` and `PMC7120300` carry no PMID in PMC XML) or CrossRef `update-to`/`updated-by` (`22/22` DOIs HTTP `200`).
- All `4` explicit correction/erratum links (`PMC10522979↔PMC10825531`, `PMC11223352↔PMC11954330`, `PMC4466235↔PMC6611634`, and `PMC8530195` → `PMID:34727146` / `PMC8530193`) are confirmed in PubMed and/or CrossRef.
- `PMC8961314` is the sole article among the `22` with multiple PMC versions (`1|2`, `current=2`); `v2` was not audited separately because `matches.csv` matched `.1.xml`.
- OpenAlex batch DOI lookup returned HTTP `429` (rate-limited; not retried).

## 5. Limits

- This check evaluates the `15` exact-number-set direct match groups listed in `research/fulltext/patterns/matches.csv`; it does not cover partial table reuse, image/figure duplication, or articles outside the PMC OA direct corpus.
- OpenAlex retraction metadata could not be retrieved on `2026-12-28` due to HTTP `429`; retraction status therefore rests on PubMed (`20/22` with PMIDs) and CrossRef (`22/22` DOIs).
- Dual publication/co-publication policies for `G09` and book-chapter reprint permissions for `G07`/`G14` were not verified against private editorial records. No inference regarding intent is made.

## Reproduction

```bash
python3 -B check_direct_table_reuse.py --out .
```
