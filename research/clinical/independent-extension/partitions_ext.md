# Independent Extension: Remaining `research/abstracts/partitions/` Records (rev2)

**Access date:** 2026-12-28
**Source family (read-only):** `research/abstracts/partitions/unequal.csv` (**88** unique records; no new followup `.md` files beyond `README.md`).
**Exclusion & zero-overlap proof:** Removed the **15** normalized PMIDs already audited in `research/clinical/independent-checks/all_independent_checks.csv` (`abstracts_family == "partitions"`): `11263346`, `11926041`, `11951157`, `12125503`, `12174698`, `1380784`, `15631964`, `19484671`, `21679103`, `21821338`, `26632627`, `27001656`, `27729160`, `3453724`, `39998780`.
**Extension scope:** **73** remaining unique records (`0` overlap with prior 15; `73 + 15 = 88` exact).
**Output:** [`partitions_ext.csv`](partitions_ext.csv) (73 data rows × 18 columns).

---

## 1. Evidence Tier & Verdict Summary (`n = 73`)

| `evidence_tier` | Count | Notes |
|---|---:|---|
| `verified_full_text` | **22** | **ALL 22/22** records with linked PMCIDs resolved directly via HTTP 200 NCBI PMC HTML full text (`8` in rev1 + `14` newly resolved in rev2) |
| `pubmed_abstract_marker_only` | **51** | Non-PMC records verified verbatim from 1 batched NCBI PubMed `efetch` XML call (`0` unchecked PMCIDs remain) |
| **Total** | **73** | |

| `challenge_verdict` | Count | Meaning |
|---|---:|---|
| `refuted_alternate_method_or_convention` | **45** | Different trial stage/subset, mixed stages/studies, or enrolled vs. analyzed denominator |
| `refuted_parser_or_extraction_artifact` | **28** | Regex picked an adjacent sex/group/cohort integer as total, or omitted 1–2 named arms |
| **Total** | **73** | Zero new confirmed asthma participant-partition discrepancies emerged |

*(Note: `0` Europe PMC requests were sent. All 73 missing IDs resolved via 1 batched PubMed `efetch` XML call, including `PubmedBookArticle` `PMID:27809421`.)*

---

## 2. All 14 Newly Resolved PMCIDs (rev2, `2026-12-28`)

| `ext_id` | PMID | PMCID | HTTP | Full-Text Confirmation |
|---|---|---|---:|---|
| `PTX-24` | `21324520` | `PMC4852146` | 200 | `843` enrolled, `288` assigned (`71+72+71+74=288` exact) |
| `PTX-28` | `26840703` | `PMC4763824` | 200 | `68` patients (`41` female, `27` male), `34+34=68` exact |
| `PTX-29` | `27499820` | `PMC4951783` | 200 | `34` screened, `30` randomized; regex parsed group IDs `1|2` |
| `PTX-35` | `29755346` | `PMC5932389` | 200 | `240` enrolled, `218` randomized (`109+109=218` exact) |
| `PTX-37` | `31232684` | `PMC6612908` | 200 | `489` consented, `249` screen-failed, `240` randomized (`119+121=240`) |
| `PTX-45` | `33445828` | `PMC8103044` | 200 | `215` adolescents (`149` male), `113+102=215` exact |
| `PTX-47` | `34886880` | `PMC8656080` | 200 | `1,025` randomized overall, `246` Canadian subgroup (`116+130=246`) |
| `PTX-49` | `36176639` | `PMC9513442` | 200 | `240` randomized overall, `144` substudy (`71+73=144`) |
| `PTX-50` | `36225264` | `PMC9533217` | 200 | `973` screened, `649` randomized (`434+215=649`) |
| `PTX-55` | `37255277` | `PMC10365576` | 200 | `280` randomized, `33` excluded (no follow-up), `247` analyzed (`93+154=247`) |
| `PTX-56` | `37703081` | `PMC10534292` | 200 | `151` randomized (`132` female), `76+75=151` exact |
| `PTX-59` | `39408035` | `PMC11478283` | 200 | `342` randomized, `247` per-protocol (`103+144=247`) |
| `PTX-60` | `39412952` | `PMC11498206` | 200 | `10,151` survey participants recruited; `3,654 + 2,192 = 5,846` COVID-19-positive screened subset |
| `PTX-65` | `41678191` | `PMC12902895` | 200 | `170` eligible, `87` randomized (`43+44=87`) |

*(Previously verified 8 PMCIDs from rev1: `PMC4052961`, `PMC6903389`, `PMC7783382`, `PMC10121678`, `PMC10924760`, `PMC11772561`, `PMC12362275`, `PMC13571877` — all HTTP 200.)*

---

## 3. Resolution of All 9 Linked `ErratumIn` Notices Across 7 PMIDs (`2026-12-28`)

| Target PMID | Notice PMID / PMCID | DOI / Citation | Access Status | Bears on Partition Count? |
|---|---|---|---|---|
| `10632281` | `34919121` / **`PMC8684036`** | `10.1001/jama.2021.23340` (*JAMA* 2022;327(2):185) | **PMC HTML HTTP 200** (JAMA 403) | **No** — COI disclosure update only (added Dr. Mundinger UnitedHealth Inc board/shareholder disclosure) |
| `32916135` | `33412107` / **`PMC7854358`** | `10.1016/S2213-2600(20)30601-9` (*Lancet Respir Med* 2021;9(2):e18) | **PMC HTML HTTP 200** + OpenAlex full text | **No** — Table 1 biomarker threshold ranges only (`col "1": ≥15–29, ≥150–299, ≥45–54`; `col "2": ≥30, ≥300, ≥55`) |
| `25736990` | `25890659` / — | `10.1016/S2213-2600(15)00119-8` (*Lancet Respir Med* 2015;3(4):e15) | Elsevier JS redirect only (`HTTP 200`, 2,561 B; OpenAlex bronze OA, no abstract) | Unverified (access-limited) |
| `25736990` | `27707464` / — | `10.1016/S2213-2600(16)30278-8` (*Lancet Respir Med* 2016;4(10):e50) | Closed / no PMCID / no abstract | Unverified (access-limited) |
| `28903864` | `28919285` / — | `10.1016/S0140-6736(17)32466-2` (*Lancet* 2017;390(10109):e40) | Closed / no PMCID / no abstract | Unverified (access-limited) |
| `28903864` | `28965717` / — | `10.1016/S0140-6736(17)32553-9` (*Lancet* 2018;391(10119):430) | OpenAlex bronze OA / no PMCID / no abstract | Unverified (access-limited) |
| `31522849` | `32771105` / — | `10.1016/S0140-6736(20)31570-1` (*Lancet* 2020;396(10248):380) | OpenAlex bronze OA / no PMCID / no abstract | Unverified (access-limited) |
| `32918892` | `33412106` / — | `10.1016/S2213-2600(20)30602-0` (*Lancet Respir Med* 2021;9(2):e18) | OpenAlex bronze OA / no PMCID / no abstract | Unverified (access-limited) |
| `36963417` | `37084752` / — | `10.1016/S2213-2600(23)00152-2` (*Lancet Respir Med* 2023;11(5):e47) | OpenAlex bronze OA / no PMCID / no abstract | Unverified (access-limited) |

---

## 4. `PMID:12510415` Raw XML Unit-Mark Check & Other Nuances

1. **`disagrees_upgrades_or_adds_finding` (1 record): `PMID:12510415`**
   - The partition flag itself is a regex artifact (`21` is males, not total `40`; `20 + 20 = 40` exact).
   - **Raw PubMed XML byte check (`2026-12-28`):** literally stores ASCII **`"B-400 mg of budesonide twice a day."`** (`hex 422d343030206d67`), **not** a stripped UTF-8 `µ` symbol. The same XML abstract writes `"micrograms/mL"` twice in Results.
   - **Source limit:** Closed Italian journal (*La Clinica Terapeutica* 2002 Sep–Oct;153:317–21, no DOI, OpenAlex `is_oa=False`, `cited_by_count=13`); the printed article PDF could not be inspected to verify whether `"400 mg"` originated in print or in PubMed entry.
2. **`partial_or_nuance` (1 record): `PMID:37085538` (`PMC10121678`, non-asthma glioma MR study)**
   - Partition flag paired separate cohorts (`32,851` DNAm vs. `12,488 + 18,169 = 30,657` glioma GWAS). Bonus note inside non-asthma text: subtypes sum to `6,191 + 6,305 = 12,496` vs. `12,488` printed (`+8`).

---

## 5. Coverage & Limits (`2026-12-28`)

- **Complete coverage:** `15` (prior `independent-checks`) + `73` (this extension) = **`88/88` unique records** in `research/abstracts/partitions/unequal.csv`.
- **Full-text boundary:** **22/22** extension records with linked PMCIDs are now verified HTTP 200 PMC HTML full text (`51` non-PMC records remain at PubMed XML abstract level). **2/9** `ErratumIn` notices are verified full text in PMC (`PMC8684036`, `PMC7854358`); **7/9** Lancet/Elsevier notices lack PMCIDs and open abstracts.
- **No recommendations or intent inference** are made.
