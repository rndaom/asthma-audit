# Independent Check: `research/abstracts/partitions/`

**Access date:** 2026-12-28
**Source family audited (read-only):** `research/abstracts/partitions/` (`README.md`, `unequal.csv`, `checks.csv`, `review.py`).
**Scope:** Priority record **`PMID:27001656`** plus all 13 other focal records in `partitions/README.md` (`2` `unresolved_groups`, `1` `resolved_by_registry`, `10` `demographic_gap`) and `1` `missing_information_stated` control (`PMID:11951157`) — **15 records total**.
**Output:** [`partitions_check.csv`](partitions_check.csv) (15 data rows × 16 columns).

---

## 1. Verdict Summary (n = 15)

| `challenge_verdict` | Count | PMIDs |
|---|---:|---|
| `confirmed_material_in_primary` | **1** | **`27001656`** (Priority; full PDF visually verified) |
| `refuted_alternate_method_or_convention` | **4** | `26632627` (abstract withdrawal sentence), `39998780` (`PMC11906550` Table 1 `NR=11`), `15631964` (`PMC1550624` Table footnote `N=184`), `11951157` (abstract `"1 without information"`) |
| `confirmed_in_abstract_full_text_unverified` | **10** | **3 overshoots (`sum > total`, missing sex impossible):** `27729160` (`+6`), `11926041` (`+20`), `1380784` (`+54`); **7 deficits (`sum < total`):** `11263346` (`-56`), `21821338` (`-5`), `19484671` (`-12`), `12125503` (`-90`), `21679103` (`-12`), `12174698` (`-14`), `3453724` (`-1`) |
| **Total** | **15** | |

---

## 2. Priority Deep-Dive: Su et al. (`PMID:27001656`, `DOI:10.12932/AP0475`)

- **Primary source:** Open-access PDF `https://apjai-journal.org/wp-content/uploads/2016/10/5.-AP0475.pdf` (HTTP 200, 274,701 B, 6 pages, **journal pp. 206–211** — note pagination ends on p. 211). All 6 pages rendered and inspected visually.
- **Correction/erratum check:** No erratum or retraction in PubMed `CommentsCorrectionsList`, CrossRef `updated-by` (`[]`), or OpenAlex (`is_retracted = False`). Citations: OpenAlex `7`, CrossRef `2`.

### Visual + Arithmetic Verification of All 6 Discrepancies

| Locator | Printed | Independent Check | Result |
|---|---|---|---|
| Abstract, p. 206 | `n=360`, `n=213`, `n=41` (total `620`) | `360 + 213 + 41 = 614`; Results p. 207 & Table 2 give `366` (`366 + 213 + 41 = 620`) | **Confirmed** |
| Methods, p. 207 | `"between June 1, 2004 and November 31, 2006"` | November has 30 days | **Confirmed** |
| Table 2, p. 208 (`NAA type`) | Total `320 (45.2)` | Age strata `199 + 73 + 8 = 280`; sex strata `103 + 177 = 280`; `620 − 340 = 280`; `280/620 = 45.16% ≈ 45.2%` (vs `320/620 = 51.61%`) | **Confirmed** |
| Table 2, p. 208 (`Location`) | Rural `210 (129, 67, 14)`, Urban `410 (237, 146, 27)`, **`p < 0.001**`** | Across-age test per footnote `#`: Pearson `χ²(2) = 0.8652`, **`p = 0.64883`** (`G²(2) = 0.8700`, `p = 0.64727`). **Alternate test:** overall Urban vs. Rural 50:50 goodness-of-fit gives `χ²(1) = 64.5161`, **`p = 9.58 × 10⁻¹⁶ < 0.001`**, a plausible hypothesis mix-up in the `p value#` column. | **Confirmed** |
| Table 3, p. 209 (`D. farinae`) | Total `315 (50.8)`; `150 (41.0)`, `162 (62.0)`, `33 (80.5)` | `162/213 = 76.06%` vs `62.0%`; `150 + 162 + 33 = 345` vs `315`. Value `132` reconciles both (`132/213 = 61.97%`, `150 + 132 + 33 = 315`). Both `162` (`p = 1.11 × 10⁻¹⁷`) and `132` (`p = 3.07 × 10⁻⁹`) yield `p < 0.001`. | **Confirmed** |
| Table 3, p. 209 (`Grass Mix`) | Total `10 (1.8)`; `6 (1.6)`, `5 (2.3)`, `0 (0.0)` | `6 + 5 + 0 = 11`; `11/620 = 1.77% ≈ 1.8%` vs `10/620 = 1.61% ≈ 1.6%` | **Confirmed** |

- **Benchmark rows verified intact:** Table 2 `Gender` (`χ²(2) = 0.2213, p = 0.8953` vs `0.895`), `Phenotype` (`p = 4.99 × 10⁻⁸`), `Female` (`p = 0.0234`), `Male` (`p = 5.35 × 10⁻⁷`), `Allergic rhinitis` (`248+179+38 = 465`, `118+34+3 = 155`), Table 3 `Dog` (`p = 0.0599` vs `0.06`), `Both aeroallergens and food allergens` (`74 = 334 + 80 − 340`).
- **Conclusion impact:** The study's core conclusion (increasing atopic phenotype and aeroallergen sensitization across age strata) survives. No inference of intent is made; the discrepancies reflect internal inconsistencies in the printed report.

---

## 3. Notable Refutations & New Sign-Direction Findings

### 3.1 Four Claims Resolved / Refuted Directly by Primary Sources

1. **`PMID:15631964` (`PMC1550624`, Wantland et al. 2004)** — `11,754` vs `5,841 + 5,729 = 11,570` (`-184`). **Resolved:** Table footnote explicitly states *"Gender data were not reported by Lange et al [45]."* In the same table, `Lange et al. (2003) [45]` has **`N = 184`** exact (`5,841 + 5,729 + 184 = 11,754`).
2. **`PMID:39998780` (`PMC11906550`, *Obes Surg* 2025)** — `2,421` vs `1,664 + 746 = 2,410` (`-11`). **Resolved:** Table 1 explicitly prints **`Sex: Female 1664 (68.7%), Male 746 (30.8%), NR 11 (0.5%)`** (`1,664 + 746 + 11 = 2,421`).
3. **`PMID:26632627` (`NBK327178`, WAIT trial, `NCT01142505`)** — `1,358` randomized vs `669 + 677 = 1,346` (`-12`). **Resolved:** The PubMed Book Abstract itself discloses the 12 children in the very next sentence (*"Consent was withdrawn for 12 (1%) children."*). ClinicalTrials.gov `NCT01142505` confirms actual enrollment = `1,358` (no results section). *(Access limits: EUCTR `2009-015626-11` returned WAF `"Request Rejected"`; NIHR returned HTTP 403 on `2026-12-28`.)*
4. **`PMID:11951157` (*Pneumologie* 2002)** — `49` vs `24 + 24 = 48` (`-1`). **Resolved:** Abstract explicitly states *"49 patients (24 female, 24 male, 1 without information)"*.

### 3.2 Sign-Direction Distinction on Unverified Demographic Gaps

- **Overshoots (`sum > total` — missing/unreported sex mathematically impossible):**
  - `PMID:27729160` (`+6`: `654 + 237 = 891` vs `885`, recurrent croup SR/MA, 41 OA citations)
  - `PMID:11926041` (`+20`: `2,010 + 1,339 = 3,349` vs `3,329`, pediatric ER study, 7 OA citations)
  - `PMID:1380784` (`+54`: `271 + 100 = 371` vs `317`, food allergy study, 60 OA citations; `217 + 100 = 317` is a single-digit typo candidate)
- **Deficits (`sum < total` — unreported sex or exclusions remain possible):**
  - `PMID:11263346` (`-56`, Chinese 1998), `PMID:21821338` (`-5`, `FENASMA`), `PMID:19484671` (`-12` healthy reference; note also 3 named asthmatic treatment subgroups sum to `27+16+45=88` of `99`), `PMID:12125503` (`-90`; weighted check of printed polyp rates `4.4%` men / `3.8%` women matches `4.2%` under both `2,342+1,385=3,727` and digit-transposed `2,432+1,385=3,817`), `PMID:21679103` (`-12`), `PMID:12174698` (`-14`), `PMID:3453724` (`-1`, French 1986).

---

## 4. Access Limits (`2026-12-28`)

- Open full text retrieved & verified: `AP0475_27001656.pdf` (HTTP 200, 6 pp.), `PMC11906550` (HTTP 200), `PMC1550624` (HTTP 200).
- PubMed E-utilities XML + CrossRef + OpenAlex checked for all relevant records; ClinicalTrials.gov v2 API checked for `NCT01142505`.
- Blocked/closed: EUCTR `2009-015626-11` (`Request Rejected` WAF, HTTP 200), NIHR `eme02060` (HTTP 403), and 10 non-OA/closed journal articles (2 non-English without DOI/PMCID: `11263346`, `3453724`).
