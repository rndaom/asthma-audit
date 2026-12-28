# Shard 2 Erratum Content Audit Notes

**Access date:** 2026-12-28
**Scope:** `shard_assignment == "2"` from [`candidates.csv`](candidates.csv) — **29 records** (**`23` `RCT_only`, `2` `RCT+CCT` [`CT-014`, `CT-092`], `1` `CCT_only` [`CT-010`], `2` `SR+MA`, `1` `SR_only`; `0` OA=Y, `29` OA=N; `7` with PMCIDs; years 1986–2015**).
**Output:** [`shard2_audit.csv`](shard2_audit.csv) (29 data rows × 18 columns; SHA-256 `0a69b3ef15fa25f192a8b4a5a03508f68d9d9ea8009eb6f8aa2b93f4ac984e26`).

---

## 1. Disposition Summary (n = 29)

| `material_category` | `clinical_impact_priority` | Count | Records |
|---|---|---:|---|
| `multiple_material_issues` | `moderate` | **1** | `CT-054` (`PMC1884626`, dosing unit + Table 2 bolding + Ref 10) |
| `numerical_outcome_or_table_error` | `moderate` | **3** | `CT-017` (`PMID:7774317`), `CT-038` (`PMID:10968496`), `CT-102` (`PMID:21810636`) |
| `minor_author_affiliation_funding_or_typo` | `non_material` | **3** | `CT-059` (`PMC2080723`/`PMC2111191`), `CT-092` (`PMC5464214`), `CT-073` (`PMID:17137405`) |
| `access_limited_content_unverified` | `unverified` | **20** | Elsevier redirects, Cloudflare HTTP 403, Springer HTTP 503, or target PMC banner with no open erratum text |
| `erratum_not_located_publicly` | `unverified` | **2** | `CT-001` (*ERJ* 1993), `CT-025` (*Br J Clin Pract* 1997) |
| **Total** | | **29** | |

All 7 classified records (`4 moderate`, `3 non_material`) rest strictly on **directly retrieved PMC erratum full texts** (`PMC1884626`, `PMC2080723`, `PMC2111191`, `PMC5464214`) or **direct PubMed XML `[corrected]` abstract tags** (`PMID:7774317`, `10968496`, `17137405`, `21810636`).

---

## 2. Directly Verified Material & Non-Material Corrections

### 2.1 Moderate-priority (4 RCTs)

1. **`CT-054` — Kaae et al. (2004), *Br J Clin Pharmacol* 58(4):411–418 (`PMID:15373934`, `PMC1884609`)**
   - **Erratum full text:** **`PMC1884626`** (*Br J Clin Pharmacol* 2004;58(5):563, HTTP 200 PMC HTML).
   - **Corrections:** (a) Table 1 inhaled glucocorticosteroid daily dose unit must be **micrograms**: `13 (65%)`, mean (range) `292 (100–800) µg`; (b) Table 2 wrongly bolded two non-significant differences as significant — minimum diastolic BP, formoterol vs. no treatment (`−2.2 [−5.1, 0.7] mmHg`) and maximum QRS duration, formoterol vs. terbutaline (`−0.1 [−2.6, 2.3] ms`); (c) Reference 10 corrected to `Respir Med 2002;96:412–417`.
   - **Disambiguation:** CrossRef page-level DOI `10.1111/j.1365-2125.2004.02272.x` resolves to the adjacent erratum `PMC1884624` (Choonara et al., author spelling `"Howarth"` → `"Haworth"`), **not** `CT-054`.

2. **`CT-017` — Hovell et al. (1994), *Chest* 106(2):440–446 (`PMID:7774317`)**
   - **Primary evidence:** PubMed XML abstract marks `[corrected]` on the final 12-month ETS-exposure decrease sentence: *"the experimental/counseling group sustained a 51% decrease in children's exposure to cigarettes in the home from all smokers, while the monitoring control group showed an 18% decrease and the usual treatment control group a 15% decrease from pre-intervention [corrected]."*
   - **Access limit:** Exact pre-correction figures and full erratum notice text are behind Elsevier/Chest redirect (`10.1378/chest.107.5.1480-a`/`-b`); whether conclusions or unflagged fields changed cannot be guaranteed without verifying the published erratum.

3. **`CT-038` — Reddel et al. (2000), *Eur Respir J* 16(2):226–235 (`PMID:10968496`)**
   - **Primary evidence:** PubMed XML abstract marks `[corrected]` on the week-16 AHR normalization sentence: *"Subjects starting with 3,200 microg x day(-1) were 3.8 times more likely to achieve AHR within the normal range, as defined by a provocative dose of histamine causing a 20% fall in forced expiratory volume in one second (PD20) of > or = 3.92 micromol by week 16 (p=0.03) [corrected]."*
   - **Access limit:** Pre-correction value/p-value and full erratum notice text not printed in PubMed XML; ERS erratum page not retrievable (CrossRef retry HTTP 429). No guarantee about unchanged conclusions or unflagged fields.

4. **`CT-102` — Butz et al. (2011), *Arch Pediatr Adolesc Med* 165(8):741–748 (`PMID:21810636`, `PMC6413330`)**
   - **Primary evidence:** CrossRef DOI `10.1001/archpediatrics.2011.164` confirms title *"Error in Abstract in: A Randomized Trial of Air Cleaners and a Health Coach..."*. PubMed XML abstract marks `[corrected]` on the final Results sentence: *"Symptom-free days were significantly increased [corrected] in both air cleaner groups compared with the control group (P = .03)."*
   - **Access limit:** Pre-correction wording behind JAMA Network HTTP 403 Cloudflare challenge; author manuscript `PMC6413330` carries no erratum banner.

### 2.2 Non-material (2 RCTs + 1 SR/MA)

5. **`CT-059` — Rodrigo & Castro-Rodriguez (2005), *Thorax* 60(9):740–746 (`PMID:16055613`, `PMC1747524`, SR/MA — 4 notices)**
   - **PMC full text verified for notices 1 & 2:** `PMC2080723` (*Thorax* 2006 Mar;61(3):274) and `PMC2111191` (*Thorax* 2006 May;61(5):458) both state verbatim that the article (`10.1136/thx.2005.040444`) was previously published Online First on 17 June 2005 under the wrong DOI (`10.1136/thx.2005.047803`), with a publisher apology and no clinical/data change in notices 1–2 only.
   - **Caveat:** Notices 3 (*Thorax* 2008;63(11):1029) and 4 (*Thorax* 2010;65(12):1118) were not deposited in PMC; `thorax.bmj.com` returned HTTP 403 Cloudflare challenge on `2026-12-28`. No guarantee can be made about notices 3–4 without direct verification.

6. **`CT-092` — Woodruff et al. (2009), *Am J Respir Crit Care Med* 180(5):388–395 (`PMID:19483109`, `PMC2742757`)**
   - **Erratum full text:** **`PMC5464214`** (*AJRCCM* 2009 Oct 15;180(8):796, HTTP 200 PMC HTML). Printer's error in author line transposed **Dr. Joseph R. Arron** and **Dr. Laura L. Koth**. Zero data, dosing, or clinical change.

7. **`CT-073` — Noonan et al. (2006), *Drugs* 66(17):2235–2254 (`PMID:17137405`)**
   - **Primary evidence:** PubMed XML abstract places `[corrected]` inside the manufacturer name: `"(Pulmicort pMDI, Astra [corrected] Zeneca, Lund, Sweden)"`. No numerical or dosing text carries a `[corrected]` tag.
   - **Caveat:** Full *Drugs* 2007;67(5):759 notice could not be inspected directly (Springer unavailable; CrossRef retry HTTP 429); unflagged body/table or conclusion edits cannot be ruled out.

---

## 3. Priority Manual Follow-Up Queue (Paywalled/Cloudflare-Blocked)

- **`CT-064` — Vogelmeier et al. (2005), *Eur Respir J* 26(5):819–828 (`PMID:16264042`)** — 2 errata (`2005;26(6):1191`, CrossRef `10.1183/09031936.05.50028305`; `2011;38(2):491`). Kept `access_limited_content_unverified` because `publications.ersnet.org` returned HTTP 403 Cloudflare challenge; public search index indicates the 2005 notice replaced Figure 4 and changed an as-needed use threshold (`>=4 inhalations/day` → `>=4 inhalations/week`), and the 2011 notice adjusted adverse-event discontinuations text. Highest-priority Shard 2 record for library/full-text follow-up.
- Also note CrossRef-confirmed erratum DOIs blocked on `2026-12-28`: `CT-076` (*NEJM*, `10.1056/nejmx070043`), `CT-088` (*AJRCCM*, `10.1164/ajrccm.182.7.983a`), `CT-110` (*BJOG*, `10.1111/1471-0528.12697`), `CT-116` (*Respir Med*, `10.1016/j.rmed.2014.10.014`), `CT-114` (*JACI* 2014;133(4):1232, 5 generic DOIs), `CT-042` (*Respir Med*, `10.1053/rmed.2003.1450`), `CT-046` (*JACI*, `10.1016/s0091-6749(03)70098-0`), `CT-050` (*Int J Clin Pract*, `10.1111/j.1742-1241.2006.01231.x`), `CT-060` (*Pediatrics*, `10.1542/peds.2005-2068`), `CT-081` (*J Asthma*, `10.1080/02770900902782734`), `CT-098` (*Clin Respir J*, `10.1111/j.1752-699x.2009.00141.x`), `CT-018` (*Arch Pediatr Adolesc Med*, `10.1001/archpedi.1995.02170180075012`).

---

## 4. Access-Limit Summary (`2026-12-28`)

- **Open PMC full text:** 4 erratum notices across 3 targets (`PMC1884626`, `PMC2080723`, `PMC2111191`, `PMC5464214`).
- **PubMed XML `[corrected]` abstract tags:** 4 targets (`PMID:7774317`, `10968496`, `17137405`, `21810636`).
- **Elsevier `linkinghub` JS redirect only (HTTP 200, no text):** `CT-004`, `CT-010`, `CT-017`, `CT-032`, `CT-042`, `CT-046`, `CT-084`, `CT-114`, `CT-116`.
- **Publisher Cloudflare HTTP 403:** JAMA (`CT-018`, `CT-102`), Wiley (`CT-050`, `CT-054`, `CT-098`, `CT-110`), BMJ/Thorax (`CT-059`), AAP (`CT-060`), ERS (`CT-064`), NEJM (`CT-076`), Taylor & Francis (`CT-081`), OUP/AJRCCM (`CT-088`, `CT-092`).
- **Springer HTTP 503:** `CT-014` (`10.1007/bf00541312`).
- **NCBI Books reCAPTCHA (stopped immediately, not bypassed):** `NBK71880` (`DARE` record for `CT-059`).
- **Not located publicly:** `CT-001` (*ERJ* 1993), `CT-025` (*Br J Clin Pract* 1997).
