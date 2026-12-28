# GINA Board and Science Committee disclosures

Checked 28 December 2026. The [2023 American Family Physician editorial by Steven Brown](https://www.aafp.org/afp/2023/0400/editorial-changes-international-asthma-guidelines) reports that 12 of 17 members, including both chairs, received personal fees from AstraZeneca. Its reference 5 points to the [2021 disclosure file](https://ginasthma.org/wp-content/uploads/2022/04/GINA-2021-Board-SC-Disclosures-ALL-2.pdf).

**The 12 of 17 count reproduces as a count of marked fields among located forms.** The roster lists 19 distinct people. Two marked forms, [page 6](https://ginasthma.org/wp-content/uploads/2022/04/GINA-2021-Board-SC-Disclosures-ALL-2.pdf#page=6) and [page 15](https://ginasthma.org/wp-content/uploads/2022/04/GINA-2021-Board-SC-Disclosures-ALL-2.pdf#page=15), specify institutional payment. The document alone therefore cannot verify 12 direct individual receipts. Both chair forms carry marks, on pages 4 and 11.

| Disclosure period | Board + science − overlap | Distinct members | Roster forms located | Marked AstraZeneca fee field | Marked chairs |
|---|---|---:|---:|---:|---:|
| Calendar 2021 | 9 + 15 − 5 | 19 | 17 | 12 | 2 of 2 |
| Calendar 2025 | 9 + 16 − 3 | 22 | 17 | 11 | 2 of 2 |

For 2025, the [Board](https://ginasthma.org/board-of-directors/) and [Science Committee](https://ginasthma.org/science-committee/) linked the same [38-page disclosure file](https://ginasthma.org/wp-content/uploads/GINA-2025-DOI-BOD-SC-3.pdf). Its forms include submissions in 2026 covering 2025. Eleven roster-matched forms explicitly answer yes, including both chairs on pages 6 and 13. Counting a written fee description on page 25 raises this to 12. Including a role description on page 11 raises it to 13, but the role alone does not confirm payment. One of the 17 forms shows no visible entity response on page 5. Page 38 is a further submission by someone outside the file's page 2 roster. The [earlier March file](https://ginasthma.org/wp-content/uploads/2026/03/GINA-2025-DOI-BOD-SC.pdf) ends at page 33, omitting the final three forms in the longer copy.

## How the count works

- Use page 2 in each PDF as that file's membership list and page 3 for its reporting period and definitions. Count each person once across the two bodies. Do not replace this roster with current website membership. Resolve initials and name variants against the form headings. Page numbers refer to the PDF viewer.
- Inspect each member's personal-fee field for AstraZeneca, including spacing variants, grouped company lists and the combined AstraZeneca/MedImmune row. Count affirmative checks, crosses, plus signs or yes once per person. Grouped entries do not itemize each company's contribution. Exclude grants, conference support and other categories from the fee decision. Do not infer personal receipts from them.
- The 2021 file includes handwritten or scanned pages 14 and 17 that text extraction misses. Page 9 has overlaid text. The no_mark classification indicates no affirmative entry identified, not evidence of no relationship. A missing form means it was not located in this particular file. These counts cannot establish who complied with any disclosure requirement.
- [Form-level coding](forms.csv) uses B for board, S for science, BS for both, and off for a non-roster form. Institution flags identify explicit institutional routing on the marked fee row. Absence of a flag cannot establish the final payee. Compare the page-coded inputs to the original tables for a transcription audit. Run `python3 recount.py` in this directory to regenerate the [aggregate counts](counts.csv) on standard output without third-party dependencies.
- Different membership, wording and completeness make a trend inference unreliable. Financial relationships are relevant to transparency. They cannot by themselves establish bias, misconduct, an effect on a recommendation or a reason to change treatment.

## Source fingerprints

SHA-256 of the PDFs retrieved on the check date. A changed file calls for reviewing both roster and form pagination again.

| File | SHA-256 |
|---|---|
| 2021, 24 pages | `399319833c170c34e78c7d2bda823fff08ec54b1cfaff50ebb90685686e367ba` |
| 2025, 38 pages | `3268961963d7d0403198aad44d2b00feb3906a22342a2700ffdaa5f3da3ecade` |
| 2025, March copy, 33 pages | `c6cd227af52cd2a874fc6f3ff2276e825af864a87e94fd4154d9a8277d42d594` |
