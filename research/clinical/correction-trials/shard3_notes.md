# Correction-Notice Content Audit — Part 3 (29 Records)

Access date: `2026-12-28`

## 1. Scope & Method

This audit examines the 29 asthma clinical trial and systematic-review/meta-analysis records assigned to partition 3 of `candidates.csv` (`22` `RCT_only`, `4` `CCT_only` [`CT-011`, `CT-034`, `CT-039`, `CT-051`], `2` `MA_only`, `1` `SR_only`; publication years 1987–2015; 0 open-access-flagged targets, 3 with PubMed Central records: `PMC1881096`, `PMC1746619`, `PMC4500671`). CSV SHA-256: `187e8d4d9ae280ee70b2686129c062d2f8ab11b0373fffc6629605997bf5d1e7`. All 29 target records had PubMed `CommentsCorrectionsList` `ErratumIn` entries lacking a linked erratum PMID (30 total erratum notices, because `CT-072` carries two `ErratumIn` entries).

Public discovery used targeted NCBI E-utilities (`efetch` XML and `esearch`), Europe PMC REST lookups (no bulk scans), CrossRef REST (`works/` and targeted bibliographic queries), OpenAlex REST (`works/`), and direct HTTP checks of open publisher/repository endpoints. Every HTTP 403, HTTP 503, login redirect, JS anti-bot interstitial, or proof-of-work gate was logged and stopped immediately without circumvention.

### Disposition & Verification Counts

| Classification | Count | Candidate IDs |
| --- | ---: | --- |
| Primary erratum full text retrieved & visually verified (HTTP 200 PDF) | **2** | `CT-065`, `CT-096` |
| `multiple_material_issues` (`moderate`) | 1 | `CT-065` |
| `minor_author_affiliation_funding_or_typo` (`non_material`) | 1 | `CT-096` |
| `access_limited_content_unverified` (`unverified`) | **27** | All remaining 27 records |
| — of which: direct publisher/PDF HTTP 403 (incl. `CT-047` w/ PoW) | 17 | `CT-002`, `CT-005`, `CT-011`, `CT-019`, `CT-022`, `CT-026`, `CT-034`, `CT-047` (+PMC PoW), `CT-055`, `CT-061`, `CT-072`, `CT-077`, `CT-089`, `CT-093`, `CT-103`, `CT-111`, `CT-120` |
| **Total rows audited** | **29** | `CT-002` through `CT-120` (partition 3) |

*(Exact HTTP-block breakdown across the 27 unverified records: HTTP 403 direct publisher/PDF block on 16 records [`CT-002`, `CT-005`, `CT-011`, `CT-019`, `CT-022`, `CT-034`, `CT-055`, `CT-061`, `CT-072`, `CT-077`, `CT-089`, `CT-093`, `CT-103`, `CT-111`, `CT-120`, plus `CT-026` `jiaci.org`], plus `CT-047` [publisher PDF 403 + PMC proof-of-work gate = 17 with 403/PoW]; Elsevier `linkinghub` JS redirect without separate erratum DOI on 5 records [`CT-012`, `CT-029`, `CT-039`, `CT-085`, `CT-115`]; Springer HTTP 503 on 2 records [`CT-069`, `CT-079`]; Wolters Kluwer login redirect on 1 record [`CT-043`]; Thieme-Connect JS anti-bot interstitial on 1 record [`CT-097`]; DNS resolution failure on 1 record [`CT-051`]. Sum: 17 + 5 + 2 + 1 + 1 + 1 = **27**.)*

## 2. Directly Verified Primary Erratum Texts (2/29)

### `CT-065` — `PMID:16424409` (SMART Trial, *Chest* 2006)
- **Original article:** Nelson HS, Weiss ST, Bleecker ER, Yancey SW, Dorinsky PM; SMART Study Group. *Chest*. 2006;129(1):15–26. DOI: `10.1378/chest.129.1.15`.
- **Erratum citation & URL:** *Chest*. 2006 May;129(5):1393 (`http://www.chestjournal.org/cgi/content/full/129/5/1393-a`). Direct `journal.chestnet.org` fetch returned HTTP 403 (`2026-12-28`). Full verbatim *Chest* May 2006 p.1393 erratum page was retrieved from the open PDF copy `https://www.rima.org/web/medline_pdf/Chest2006_15-26.pdf` (HTTP 200, 15 pp., erratum appended on PDF p.15; SHA-256 `498990fd88460fad7a970a7607cd8080db4d22eb4e06cccb939be127bfbc72cc`). Page 15 was rendered to PNG and inspected visually.
- **Category / Priority:** `multiple_material_issues` / `moderate`.
- **Exact text changes verified against original PDF pp.10–12 (journal pp.24–26):**
  1. **Adverse Events (p.24 col.1, last sentence):** Original read *"time to first serious adverse event causing discontinuation (salmeterol survival rate, 95.61%; placebo survival rate, 96.18%; p = 0.022)."* Erratum deletes *"causing discontinuation"* and appends *"; data not shown"*, broadening the stated Kaplan-Meier endpoint from discontinuations to all serious adverse events.
  2. **Discussion mortality-rate comparison (pp.25–26):** Original printed the SMART salmeterol-exposed asthma-related death rate as **`1.22 per 1,000 person-years`** and Martin & Shakir as **`2.76 per 1,000 person-years`**. Erratum revises these to **`1.98 per 1,000 person-years`** (**+62.3%** relative increase, applying solely to this Discussion comparative rate, with **no change to the primary Table 4 RCT death counts** [`13 vs 3`, `37 vs 22`]; check: `(1.98 - 1.22) / 1.22 = +62.30%`; Table 3 reports only median exposure, not total person-years, so any denominator is inferred/back-calculated as `~6,566` person-years [`13 × 1,000 / 1.98 = 6,565.66`] assuming `13` as numerator and `1.98` as rounded rate, not directly printed in the paper or erratum) and **`2.80 per 1,000 person-years`** (**+1.45%**, clarifying *"long-acting β2-agonist death rate"*).
  3. **Discussion case-control comparison (p.26, Ref 19, n=532):** Original read *"salmeterol use in the prior 3 months was not associated with an increased risk of asthma death (odds ratio, 1.05)."* Erratum revises this to *"long-acting β2-agonist use in the prior 3 months ... (odds ratio [OR], 0.97)."*
- **Why `moderate` (not `high`) and ordinary caveats:** Primary Table 4 RCT death counts (`13` vs `3` asthma-related deaths; `37` vs `22` combined) and relative risks were **not** altered by the erratum. Note that the May 2006 erratum text itself contains minor citation typos (*"January 2005 issue"*, *"Dorinsky et al"*, *"Castle at al."*). As separate qualified context (not printed inside the May 2006 erratum text), a follow-up analysis in `research/trial-followup/smart/` examines correspondence attributing `1.22` per 1,000 person-years to the pooled total population rate rather than the salmeterol-exposed rate (`1.98`); a direct check of the cited CiteSeerX URL (`https://citeseerx.ist.psu.edu/document?doi=b1a57e04acdcdee85fbed2da766158badf10198e&repid=rep1&type=pdf`) redirected to `web.archive.org` and returned HTTP 404 on `2026-12-28`, so that reply PDF was not independently verified here.

### `CT-096` — `PMID:19852559` (Goodman et al. SR/MA, *Crit Rev Toxicol* 2009)
- **Original article:** Goodman JE, Chandalia JK, Thakali S, Seeley M. *Crit Rev Toxicol*. 2009;39(9):719–742. DOI: `10.3109/10408440903283641`.
- **Erratum citation & URL:** *Crit Rev Toxicol*. 2010 Mar;40(3):286. DOI: `10.3109/10408441003598370`. Direct `tandfonline.com` fetch returned HTTP 403 (`2026-12-28`). Full 1-page Informa Healthcare erratum PDF retrieved from the official US EPA public docket `https://downloads.regulations.gov/EPA-HQ-OAR-2013-0146-0075/content.pdf` (HTTP 200; SHA-256 `8e6e6da21f673b474e2a5c7f3172c6fe9d92d092c0aab2bbbfd252c92672c791`). Rendered to PNG and inspected visually to verify subscript typography.
- **Category / Priority:** `minor_author_affiliation_funding_or_typo` / `non_material`.
- **Exact verbatim text:** *"Within the Review Article a few instances of FEV₁,NO₂, were incorrectly written as FEV₁,NO2."* (subscript formatting of `NO2` only; no numerical, dosing, safety, or conclusion impact).

## 3. Unverified Records with Secondary Search-Index Leads (Strictly Caveated)

Direct access to the primary erratum text was blocked on all 27 remaining rows; **none** of the leads below have been upgraded to verified dispositions in `shard3_audit.csv` (`access_limited_content_unverified` / `unverified`). They are listed here solely to prioritize manual or institutional library follow-up:

| Candidate ID | Journal / Erratum Ref | Access Block (`2026-12-28`) | Unverified Search-Index Lead (Follow-up Only) |
| --- | --- | --- | --- |
| `CT-097` | *Int J Sports Med* 2010;31(6):439 | Thieme-Connect JS anti-bot page | Caffeine dose units in Figures 1–4 printed as `ml/kg` instead of `mg/kg` (potential `dosing_correction` — top manual priority) |
| `CT-002` | *BMJ* 1992;304(6834):1092 (`10.1136/bmj.304.6834.1092-a`) | BMJ landing HTTP 200 (restricted), PDF HTTP 403 | Typesetting error transposing the last two columns of a table |
| `CT-079` | *Eur J Pediatr* 2008;167(7):737-8 (`10.1007/s00431-008-0699-9`) | Springer HTML & PDF HTTP 503 | Table 1 col.4 age-range typo for Bisgaard 2005 (`6–12 yr` -> `2–5 yr`) |
| `CT-072` | *Eur Respir J* 2007;29(6):1286 & 2008;32(3):822 | ERJ HTTP 403 (both errata) | One notice replaces `AE` (adverse events) with `Adverse drug reactions`; second notice unchecked |
| `CT-111` | *JAMA* 2013;310(6):647 (`10.1001/jama.2013.48989`) | JAMA HTTP 403; Ovid fulltext redirects to empty abstract | *Clarification of Data*: p.1281 Rhinitis sentence (*"majority of studies (94%)..."*) and Table 1 row 2 col.7 wording (distinct from unrelated PCI figure-label correction `10.1001/jama.2013.65529` on same page) |
| `CT-047` | *Thorax* 2003;58(4):370 (`PMC1746640`, `10.1136/thorax.58.4.370-b`) | Thorax PDF HTTP 403; PMC PDF/suppl PoW gate | Minor text error in abstract background statement |
| `CT-061` | *Eur Respir J* 2006;27(3):658 | ERJ HTTP 403 | Corrected citation in Discussion Reference 26 (Ballester et al., *Thorax* 1989) |
| `CT-011` | *Am Rev Respir Dis* 1989;139(4):1065 | OUP HTTP 403 | Omitted affiliation (The Purdue Frederick Company) for co-author Paul D. Goldenheim |

Clinically important records lacking even a search-index text snippet that warrant manual library lookup include `CT-039` (*JACI* 2001;107(4):614, fluticasone/salmeterol vs ICS+montelukast), `CT-120` (*J Allergy Clin Immunol Pract* 2015;3(5):793, pediatric ICS differential response), `CT-085` (*Ann Allergy Asthma Immunol* 2009;102(2):175, budesonide/formoterol onset), `CT-103` (*J Asthma* 2012;49(6):663, MART), `CT-089` (*Eur Respir J* 2009;34(3):783, ciclesonide/fluticasone cortisol), `CT-005` (*N Engl J Med* 1991;324(19):1380, IM triamcinolone), and `CT-029` (*Ann Emerg Med* 1998;31(6):795, IM triamcinolone vs prednisone).

## 4. Disambiguation Notes

- Several PubMed `esearch` volume/page queries matched unrelated items sharing the same journal print page (`CT-002`: `PMID:1586824` inguinal hernia; `CT-019`: `PMID:7911219`/`7911218` antihypertensives/telling the truth; `CT-047`: `PMID:12668814` Pancoast's syndrome; `CT-111`: `PMID:23942693` persuasion reply and CrossRef `10.1001/jama.2013.65529` PCI bleeding figure). All were excluded from target attribution after title/DOI inspection.
- Three records (`CT-026`, `CT-051`, `CT-093`) have confirmed PubMed `CommentsCorrectionsList` `ErratumIn` entries despite web-search misses; they are retained as `access_limited_content_unverified` rather than `erratum_not_located_publicly`.
- No record in this partition matches `PMID:40535465`.
