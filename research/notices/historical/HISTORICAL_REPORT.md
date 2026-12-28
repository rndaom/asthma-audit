# Phase 6 Historical Scan Recovery Report (`41` Phase 5 `direct` Records, 1929–1996)

Check date: `2026-12-28`
Scope: The **41** pre-digital / scanned / restricted records flagged in Phase 5 `data/direct` shards (`20` from `data/direct/index-0175.csv` + `21` from `data/direct/index-0200.csv`). *(Scope boundary: this report covers Phase 5 `direct` flagged records only; unkeyed erratum references and `commentCorrectionList` target links are tracked separately in `research/relations/`.)*
Merged table: [`historical_recovery.csv`](historical_recovery.csv) (`41` rows, 27 columns; `0` missing, `0` extra, `0` duplicates, `0` raw scan images outside local cache)
Validation & merge script: [`scripts/merge_and_verify_historical.py`](scripts/merge_and_verify_historical.py)

---

## 1. Recovery Summary & Reclassifications (`n = 41`)

Public `cdn.ncbi.nlm.nih.gov/pmc/blobs/` scanned-page PNG retrieval (OCR'd with `tesseract` plus direct visual inspection of rendered notice and target pages) raised verified full-text recovery from `16/41` (`39.0%`) in pass 1 to **`31/41` (`75.6%`)** in pass 2/3 (`+15` newly verified scanned notices). Pass 3 additionally retrieved and visually verified official scans for `PMC1679229`, `PMC1835657`, `PMC463382`, and target article `PMC463185` (p. 407), and separated May 1982 *Pediatrics* `69(5):663` from April 1982 `69(4):471a` via Crossref JSON.

| Recovery Status | Slice 1 (`10`) | Slice 2 (`10`) | Slice 3 (`11`) | Slice 4 (`10`) | Total (`41`) | % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `recovered_full_text_verified` | 4 | 9 | 9 | 9 | **31** | 75.6% |
| `recovered_partial_or_snippet` | 5 | 0 | 1 | 0 | **6** | 14.6% |
| `paywalled_or_restricted_unavailable` | 1 | 1 | 1 | 1 | **4** | 9.8% |

- **Verified dispositions (`n=41`):** `genuine_previously_missed_action` = **34**, `unknown_or_access_limited` = **7**.
- **Verified notice subtypes (`n=41`):** `substantive_erratum` = **20**, `minor_erratum` = **12**, `unknown_erratum_or_notice` = **9**.
- **Classifications changed (`classification_changed=true`):** **34 / 41** (`5` in Slice 1, `9` in Slice 2, `11` in Slice 3, `9` in Slice 4).
- **Consequential dose or primary-outcome flags (`n=41`):** `dose_reporting_error` = **2**, `primary_outcome_error` = **4**, `other_substantive_data_or_figure` = **14**, `none_or_minor` = **12**, `not_applicable_or_unknown` = **9**.

---

## 2. Six Consequential Dose, Guideline, & Primary-Outcome Corrections

All 6 items below were independently checked against official rendered PNG scans or primary Crossref metadata (with verbatim scan wording reported and zero extrapolated dosing advice).

| Hist ID | Phase 5 ID | Record / Journal (Year) | Flag | Visually / Primary-Source Verified Correction |
| --- | --- | --- | --- | --- |
| `HIST-S2-03` | `EXTND-031` | `PMC1835657` / *BMJ* 1989;298(6671):432, col. 2 bottom *(PNG visually verified)* | `dose_reporting_error` | Editorial error in O'Callaghan et al. (p. 160): *"ipratropium bromide 50 mg should have been 10 µg **released into the spacer**, so that five repetitions resulted in a total dose of **100 µg (not 200 mg)**."* (Notice literally prints `100 µg` without reconciling `5 × 10 = 50`.) |
| `HIST-S3-03` | `EXN-D200-09` | `MED:7079028` / *Pediatrics* 1982;69(5):663 (`10.1542/peds.69.5.663`, May 1982) *(Crossref abstract verified; Table 1 values paywalled)* | `dose_reporting_error` | Flags an error in **Table 1** (short-term theophylline dosage for acute symptoms without serum monitoring) and states safer dosage recommendations are presented in the Table. The corrected Table 1 numerical values are **not** in Crossref/PubMed and remain behind the *Pediatrics* paywall. *(Note: this is distinct from the separate earlier April 1982 notice `10.1542/peds.69.4.471a`, `69(4):471`, which corrected p. 876 para. 4.)* |
| `HIST-S4-09` | `EXN-D200-29` | `PMC459574` / *Thorax* 1983;38(5):400, col. 2 bottom *(PNG visually verified)* | `primary_outcome_error` | Patakas et al. beta-blocker asthma paper reported in **both abstract and Table 2** that PEFR fell **`87.4% ± 13.2%`**; corrected to **`12.6% ± 1.6%`** (complement inversion). |
| `HIST-S2-02` | `EXTND-030` | `PMC1835230` / *BMJ* 1988;297(6662):1500, col. 2 bottom *(PNG visually verified)* | `primary_outcome_error` | **10×** Results error in Strachan 1988 damp housing & childhood asthma: **`83% (58/700)` → `8.3% (58/700)`**, plus Discussion para. 6 clarification that null mould–lability findings do not exclude an association. |
| `HIST-S2-01` | `EXTND-029` | `PMC1679229` / *BMJ* 1993;307(6911):1054 *(PNG visually verified)* | `primary_outcome_error` | **Authors' errors** (not typesetting) in Chart 6 of the BTS guidelines summary (pp. 776–82): moderate-asthma pathway `>50–75%` PEF values should read **`50–75%`** throughout, plus dotted-arrow and dotted-line box amendments. |
| `HIST-S2-08` | `EXTND-036` | `PMC464931` / *Thorax* 1993;48(11):1188, col. 3 *(PNG visually verified)* | `primary_outcome_error` | Abstract Results line 8 of Wallin et al. (pp. 611–4) corrected bronchodilatation duration to **`6 hours and 16 minutes`** with salbutamol `400 µg` in formoterol trial (`PMC464582`). |

---

## 3. Fourteen Additional Substantive Data, Unit, Drug-Device, & Figure Corrections

- **`HIST-S2-07` / `EXTND-035` (`PMC463382`, *Thorax* 1991;46(9):688, col. 3 bottom + target `PMC463185`, p. 407 col. 1 line 17 — *both PNGs visually verified*):** Reclassified from `primary_outcome_error` → **`other_substantive_data_or_figure`**. Target page 407 confirms `3% → 31%` is **cat ownership among South Wales ever-wheezers** (secondary exposure covariate), **not** primary asthma prevalence.
- **`HIST-S3-11` / `EXN-D200-20` (`PMC1601292`, *BMJ* 1980;280:1112, col. 2 bottom — *PNG visually verified*):** Reclassified from `primary_outcome_error` → **`other_substantive_data_or_figure`**. Discussion proportion/arithmetic error in Ormerod & Stableforth (p. 687): **`"27·5% (4/51) of deaths"`** (`4/51 = 7.84%`) corrected to **`"25·5% (13/51) of deaths"`** (`13/51 = 25.49%`).
- **`EXTND-033` (`PMC245407`, *Antimicrob Agents Chemother* 1991;35(11):2456 — *PNG visually verified*):** Nearly **10×** Table 2 pharmacokinetic value error in sparfloxacin–theophylline asthma study: **`4.56 ± 1.25` → `42.81 ± 6.64`**.
- **`EXN-D200-21` (`PMC1612864`, *BMJ* 1974;4(5946):726 — *PNG visually verified*):** Two **10×** decimal printing errors in Bianco et al. indoramin study: Results `SGaw` **`0.088` → `0.88 kPa⁻¹·s⁻¹`** and Table II Case 8 at 90 min **`0.10` → `1.00`**.
- **`EXN-D200-15` (`PMC1500475`, *BMJ* 1982;285:1526 — *PNG visually verified*):** **1,000×** lab unit error in eosinophil correction factor: **`×10⁹/l` → `×10⁶/l`** (significance unchanged).
- **`EXTND-028` (`PMC1678152`, *BMJ* 1993;307:254 — *PNG visually verified*):** Valman 1993 drug-delivery table error: **sodium cromoglycate** is not available in the Autohaler device; **beclomethasone dipropionate** is.
- **`EXTND-021` (`PMC1268803`, *CMAJ* 1989;140:792 — *PNG visually verified*):** Unit error in Worthington & Ahuja 1989 acute asthma paper: `FEV1` should be expressed in **litres**, not **litres per minute**.
- **`EXTND-020` (`PMC1020862`, *Thorax* 1989 — *PNG visually verified*):** Ballester et al. Figure 2 legend symbols **reversed** (`●---●` should be *"perfusion"*, `○---○` *"ventilation"*).
- **`EXTND-032` (`PMC1881921`, *BMJ* 1992;304(6834):1092):** Typesetting error in Stewart et al. 1992 table: figures in the **last two columns** must be transposed.
- **`EXTND-037` (`PMC472685`, *Thorax* 1996;51(10):1068):** Corrected Figure 2 X-axis labelling error (`PEF` vs `PIF_TBH`, `r=0.46`, `p=0.01`) and republished full figure.
- **`EXN-D200-27` (`PMC2450018`, *BMJ* 1929;1(3555):382 — *PNG visually verified*):** Late proof for Simpson & Stone (p. 293) changes **`"six"` → `"four"`** improved cases and corrects sentence on Cases 1, 3, and 9.
- **`EXN-D200-13` (`PMC1007420`, *Br J Ind Med* 1985;42:66 — *PNG visually verified*):** Replaces incorrect 2,4-toluendiisocyanate chemical formula reaction diagram.
- **`EXN-D200-08` (`MED:6704858`, *CMAJ* 1984;130:973 — *PNG visually verified*):** Clarifies nasal Portex tube intubation (oral if nasal polyps) and large tube diameter in severe adult asthma.
- **`EXN-D200-19` (`PMC1586872`, *BMJ* 1973;3:648 — *PNG visually verified*):** Corrects clinical statement contrasting grass pollen (rhinitis/asthma) vs mould spores (more likely asthma).

**Selected minor verified corrections (`12` total):** `EXTND-025` (`PMC1663363`, *BMJ* 1990;301:4: `"Hgb blockers"` → `"β blockers"`), `EXTND-034` (`PMC461651`, *Thorax* 1988: ref 1 placement), `EXN-D200-14` (`PMC1441917`, *BMJ* 1984: illustration credit), `EXN-D200-22` (`PMC1674720`, *BMJ* 1975: Dr. D. G. Wraith signature spelling), `EXN-D200-23` (`PMC1689311`, *BMJ* 1976: hospital name), `EXN-D200-24` (`PMC1785534`, *BMJ* 1972: Discussion reference), `EXN-D200-25` (`PMC1786462`, *BMJ* 1972: author credential), `EXN-D200-26` (`PMC1979174`, *BMJ* 1956: booklet price/address), `EXN-D200-28` (`PMC459471`, *Thorax* 1982: delete extraneous `"white blood"`).

---

## 4. Archive Metadata & Pointer Defects

- **`EXTND-022` (`PMC1269330`, *CMAJ* 1989;141:104):** PMC header says *"Management of acute asthma"*, but the printed erratum on p. 104 actually corrects *"Informed consent to HIV testing"* (`140:1127`; page-sharing metadata mismatch; reclassified `non_asthma_broad_hit`).
- **`EXN-D200-16` (`PMC1505204`, p. 1480):** **Mislinked** — corrects p. 1321 letter heading, but PMC XML links to `PMC1503842` (p. 132).
- **`EXN-D200-18` (`PMC1507680`, p. 1338):** **Mislinked** — adds omitted co-author J A Lewis on p. 1121 letter, but PMC XML links to `PMC1507372` (p. 1185).
- **`EXN-D200-17` (`PMC1507390`, p. 1268):** **Correctly linked** (`PMC1507543`, p. 1121).

---

## 5. Remaining Access Barriers (`n = 10` Partial or Unavailable)

- **`paywalled_or_restricted_unavailable` (`4`):** `EXTND-023` (`PMC1336437`, *CMAJ* 1992 — anti-bot challenge stopped cleanly), `EXTND-038` (`PMC475387`, *Thorax* 1994 — 0 CDN scan blobs), `EXN-D200-07` (`MED:6482928`, *NEJM* 1984 — publisher paywall), `EXN-D200-30` (`PMC471144`, *Thorax* 1979 — 0 CDN scan blobs).
- **`recovered_partial_or_snippet` (`6`):** `EXTND-002` (`MED:2299101`, *JACI* 1990 — paywalled body), `EXTND-022` (`PMC1269330`, *CMAJ* 1989 — HIV-testing header mismatch; HTML challenge), `EXTND-024` (`PMC1661868`, *BMJ* 1990 — HTML challenge), `EXTND-026` (`PMC1664138`, *BMJ* 1990 — BTS Part I; HTML challenge), `EXTND-027` (`PMC1664383`, *BMJ* 1990 — BTS Part II; HTML challenge), `EXN-D200-09` (`MED:7079028`, *Pediatrics* 1982;69(5):663 — Crossref abstract confirms Table 1 short-term theophylline dose error; corrected Table 1 numerical values omitted behind paywall).
- `europepmc.org/backend/ptpmcrender.fcgi` returned **HTTP 403**, `ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi` returned **HTTP 404** (non-OA subset), BMJ/Thorax publisher PDFs returned **HTTP 403**, and `pmc.ncbi.nlm.nih.gov/articles/<PMCID>/` presented an anti-bot/reCAPTCHA challenge on 5 Slice 1 PMCIDs (`PMC1269330`, `1336437`, `1661868`, `1664138`, `1664383`); all challenges were stopped cleanly with zero bypass attempts.

---

## 6. Reproducible Scripts

- [`scripts/merge_and_verify_historical.py`](scripts/merge_and_verify_historical.py) — validates schema, closure (`41/41`), paraphrase length, and zero raw scan files outside local cache
- [`scripts/recover_slice1.py`](scripts/recover_slice1.py) (`10` records, `direct/0175`)
- [`scripts/recover_slice2.py`](scripts/recover_slice2.py) (`10` records, `direct/0175`)
- [`scripts/recover_slice3.py`](scripts/recover_slice3.py) (`11` records, `direct/0200`)
- [`scripts/recover_slice4.py`](scripts/recover_slice4.py) (`10` records, `direct/0200`)
