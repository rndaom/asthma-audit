# Broad full-text review, records 170,001–175,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. In this slice the [candidate list](../broad/candidates.csv) contains 147 flags from 53 articles, including 3 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV170000-001 through BREV170000-147.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 15 | 66 | 19 | 100 |
| Column or scale mismatch in screening | 0 | 11 | 9 | 0 | 20 |
| Plausible denominator or rounding explanation | 0 | 1 | 19 | 7 | 27 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 27 | 94 | 26 | 147 |

Of the 53 articles, none is primarily a direct human asthma study, 9 concern respiratory or allergy topics, 31 mention asthma incidentally in the XML text and 13 are other broad matches with no asthma mention. Forty articles have at least one discrepancy among the selected entries. One flagged row concerns an explicit clinical asthma variable (summarized below). These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- **Primary claims (4 flags in 1 article):**
  - [PMC10333871, Table 5 rows 4 and 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC10333871/) (BREV170000-134–137, `Religious belief` and `Working condition`): the abstract repeats verbatim `religious belief (OR = 0.445, 95%CI: 1.510–11.181)` (`exp(1.413) = 4.108`, `GM = 4.109`; `0.445 = exp(-0.809)` from row 5) and `working condition (OR = 0.161, 95%CI: 0.299–0.664)` (`exp(-0.809) = 0.445`, `GM = 0.446`), reversing the stated protective direction for "No religious belief".
- **Secondary claims (26 flags across 4 articles):**
  - [PMC7719659, Table 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC7719659/) (BREV170000-036–053, 9 factors): all 9 factors named in the abstract Results as independent *H. pylori* risk factors remain positive in direction with `Wald`/`B/SE` `p < 0.05`, yet `B`, `SE`, `Wals`, `P`, `OR` and `95% CI` are mutually incompatible across the flagged cells.
  - [PMC10163857, Table 3 row 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10163857/) (BREV170000-077, `Fever`): prints `OR 0.170 (0.34–0.81)` repeated verbatim in the abstract (unchanged in version 2).
  - [PMC8323473, Table 3 rows 5, 9, 11 and 13](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323473/) (BREV170000-113, -115–118): the Results summary cites `CAL`, `saliva flow rate`, `regular teeth brushing` and `flossing` from Table 3, where `B/SE` Wald `p` values fail printed significance (`0.045` vs `0.1252`, `0.041` vs `0.1206` with `exp(-25.692) = 6.95e-12` vs `0.054`, `exp(-7.192) = 0.000753` vs `0.011`, and `0.047` vs `0.1517`).
  - [PMC7418435, Table 4 rows 2 and 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC7418435/) (BREV170000-146–147, `Age` and `PD course`): prints `r = -2.56, P < 0.001` (abstract reports `P = 0.017`) and `r = -2.76, P < 0.001` (abstract omits `r`).

## Asthma-variable flag in a non-asthma paper

- [PMC10982919, Table 1 row 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC10982919/) (BREV170000-025, `Asthma`): prints positive `beta = 0.28`, `SE = 0.08`, `P = 0.0004`, `OR = 0.75 (0.64, 0.88)`. Although `exp(-0.28) = 0.75578` rounds to `0.76` rather than `0.75`, reversed-sign witness `beta = -0.284, SE = 0.080` yields `OR = 0.75277 (0.64352–0.88056), P = 0.000385`, matching the printed coefficient magnitude and the other rounded values. Across all 43 numeric rows in Table 1, none reports a negative `beta`, and all 6/6 rows with `OR < 1` (`025–030`, including `COPD` row 22 counted separately) admit analogous joint reversed-sign rounding witnesses at `z = 1.96`; cause or contrast orientation is not stated in Methods or footnotes and remains uncertain. Crude OR from `358/3,182` vs `14,019/154,482` is `1.2702` (adjusted OR need not agree). Asthma is absent from Tables 2–4 and the final risk score. Row 5 (`Gender: F`, BREV170000-024: `beta = 0.33, OR = 1.22 [1.13–1.31]`) is distinct and admits no joint witness for either sign.

## Alternative explanations, notices and versions

- **Column and scale mismatches (20 flags):**
  - [PMC9120579](https://pmc.ncbi.nlm.nih.gov/articles/PMC9120579/) (11 flags, `009–014, 016–020`): `pos/neg` splits matching `a/(a+b)` (flag `015` `48/18 [72.8%]` vs `72.73%` is a discrepancy).
  - [PMC8309700](https://pmc.ncbi.nlm.nih.gov/articles/PMC8309700/) (6 flags, `138–143`): residual summary row 10 (`Max`) aligned under the `p-Value` header.
  - [PMC9505759](https://pmc.ncbi.nlm.nih.gov/articles/PMC9505759/) (1 flag, `002`) and [PMC9408507](https://pmc.ncbi.nlm.nih.gov/articles/PMC9408507/) (1 flag, `067`): fit-summary `Std. Dev.` aligned under a reused `p-Value` header.
  - [PMC9392175](https://pmc.ncbi.nlm.nih.gov/articles/PMC9392175/) (1 flag, `001`): surgical/clinical split `0/11 (100%)`.
- **Denominator, rounding and reporting-floor explanations (27 flags):**
  - **Two-step `ROUND_HALF_UP` (12 flags):** [PMC10000622](https://pmc.ncbi.nlm.nih.gov/articles/PMC10000622/) (3, plus 1 sum-to-100.0% balancing flag `062`), [PMC7788407](https://pmc.ncbi.nlm.nih.gov/articles/PMC7788407/) (3), [PMC8401365](https://pmc.ncbi.nlm.nih.gov/articles/PMC8401365/) (2), [PMC9938761](https://pmc.ncbi.nlm.nih.gov/articles/PMC9938761/) (2), [PMC9269526](https://pmc.ncbi.nlm.nih.gov/articles/PMC9269526/) (1) and [PMC9926562](https://pmc.ncbi.nlm.nih.gov/articles/PMC9926562/) (1).
  - **Reduced subgroup denominator per footnote (6 flags):** [PMC8526877](https://pmc.ncbi.nlm.nih.gov/articles/PMC8526877/) (`101–106`, footnote excluding self-employed; reduced Control `n` reconciles `%`, `RR`, `CI` and `P`).
  - **Table-wide `0.0001` reporting floor (5 flags):** [PMC8760115](https://pmc.ncbi.nlm.nih.gov/articles/PMC8760115/) (`119–123`; note secondary `B = 5.593` vs `ln(296.711) = 5.6928` discrepancy on `119`).
  - **Rounding/truncation and column policy (3 flags):** [PMC8970880](https://pmc.ncbi.nlm.nih.gov/articles/PMC8970880/) (`124`, uniform Table 5 column policy truncating `B`, `Exp(B)` and `CI` to 2 decimals and nearest-rounding `SE`, `Wald` and `P` fits all 5 rows simultaneously; article retracted under PMID 38075319), [PMC9415252](https://pmc.ncbi.nlm.nih.gov/articles/PMC9415252/) (`035`, dual 2-dp truncation reproducing `t = 0.19` and `p = 0.84` at `df = 559`) and [PMC9328591](https://pmc.ncbi.nlm.nih.gov/articles/PMC9328591/) (`033`, 2-dp truncation `2.88/7.62 = 0.378 → 0.37`).
- **Other notable discrepancies:** [PMC9053797, Table 7 row 13](https://pmc.ncbi.nlm.nih.gov/articles/PMC9053797/) (`023`, `30,411/13,716.71 = 2.21708`, `df = 102`, `p = 0.028838` vs printed `0.024`), [PMC7817229, Table 2 row 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7817229/) (`100`, `Age`: printed `t = -1.42, P = 0.08` fits one-tailed `p1 = 0.07803`, whereas displayed means/SDs give Welch `t = -1.532` [`p2 = 0.12601`] and nearby rows such as `BMI` [`t = 1.75, P = 0.09`, `p2 = 0.08057`] follow two-tailed testing), [PMC9495530](https://pmc.ncbi.nlm.nih.gov/articles/PMC9495530/) (`094–099`, 6 upper CI bounds missing leading integer digit), [PMC10570346](https://pmc.ncbi.nlm.nih.gov/articles/PMC10570346/) (`144–145`, Table 2 rows 22 and 47 print `/413`; reduced denominators `377` and `302` are plausible from adjacent subtotals, though unverified), [PMC8359490](https://pmc.ncbi.nlm.nih.gov/articles/PMC8359490/) (`071–075`), [PMC10573828](https://pmc.ncbi.nlm.nih.gov/articles/PMC10573828/) (`031`, `r = -1.99`) and [PMC8701724](https://pmc.ncbi.nlm.nih.gov/articles/PMC8701724/) (`003`, `p = 2.096`).
- **Retraction, errata and comment (5 articles via PubMed; no expressions of concern):**
  - **Retraction (1 article):** [PMC8970880](https://pmc.ncbi.nlm.nih.gov/articles/PMC8970880/) (PMID 35372576, `124`, *BioMed Res Int* 2022): linked `RetractionIn` PMID 38075319 ([PMC10699893](https://pmc.ncbi.nlm.nih.gov/articles/PMC10699893/), *Biomed Res Int* 2023 Nov 29;2023:9763567, `doi:10.1155/2023/9763567`; peer-review notice not targeting Table 5 row 6).
  - **Errata (3 articles):** [PMC8691656](https://pmc.ncbi.nlm.nih.gov/articles/PMC8691656/) (PMID 34932589, `089–090`, `ErratumIn` PMID 37967109 / [PMC10651013](https://pmc.ncbi.nlm.nih.gov/articles/PMC10651013/), author name spelling only), [PMC8834335](https://pmc.ncbi.nlm.nih.gov/articles/PMC8834335/) (PMID 35162072, `082–083`, `ErratumIn` PMID 36294297 / [PMC9602773](https://pmc.ncbi.nlm.nih.gov/articles/PMC9602773/), added author only) and [PMC9269526](https://pmc.ncbi.nlm.nih.gov/articles/PMC9269526/) (PMID 35749211, `064`, `ErratumIn` PMID 35802904 / [PMC9308071](https://pmc.ncbi.nlm.nih.gov/articles/PMC9308071/) footnote removal and PMID 41060689 / [PMC12547336](https://pmc.ncbi.nlm.nih.gov/articles/PMC12547336/) self-citation removal; Table 2 unchanged).
  - **Comment only (1 article):** [PMC8686447](https://pmc.ncbi.nlm.nih.gov/articles/PMC8686447/) (PMID 34942370, `086–088`, `CommentIn` PMID 35123090).
- **Second versions (3 articles in [versions.csv](../../discovery/pmc/versions.csv)):** [PMC10031712](https://pmc.ncbi.nlm.nih.gov/articles/PMC10031712/), [PMC10163857](https://pmc.ncbi.nlm.nih.gov/articles/PMC10163857/) and [PMC8401365](https://pmc.ncbi.nlm.nih.gov/articles/PMC8401365/) are table-identical between versions 1 and 2; all flagged values persist unchanged.

## Verification

Checked 29 December 2026 Eastern time against export `a6ad19f47de697aeb4a7f14f485d7872712919f8`. All 53 archived version 1 XML digests match the inventory. PubMed returned records for all 53 articles (no missing PMIDs). Europe PMC was unavailable and Crossref was not queried during this run because of an active rate-limit window; additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 170000 175000 broad-review-170000
```
