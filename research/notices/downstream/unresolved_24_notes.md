# Resolution of the 24 Unresolved Post-Retraction Citation Records

Checked date: `2026-12-28`. Source queue: `research/citations/inventory.csv` (20 `reference_only` + 4 `index_only`).
All records were probed via OpenAlex, Unpaywall, Semantic Scholar, PMC E-utilities (when a PMCID existed), and direct open-access repository/journal URLs without bypassing paywalls or access checks.

## Summary counts

- **Resolved to full-text verified `supporting_text`:** 2 (`Z16`, `H6`)
- **Remained `reference_only` (closed/blocked full text):** 19
- **Remained `index_only` (OA endpoint HTTP 403/502 or unreachable):** 3 (`L11`, `Z15`, `Z18`)
- **OA status breakdown:** `bronze`=1, `closed`=17, `gold`=2, `green`=4

## Newly resolved records

### Z16 (`index_only` -> `supporting_text`)
- **Document:** Rafael Sanguinetti Czepielewski (2016), PUCRS PhD thesis (`http://tede2.pucrs.br/tede2/handle/tede/7588`).
- **Verified full text:** `https://tede2.pucrs.br/bitstreams/0a880970-42e0-4d8f-af76-d045550e27a0/download` (HTTP 200, 5.49 MB, 191 pages).
- **Retracted paper cited:** Zhou et al., *PNAS* 2011;108(5):2100-5 (`10.1073/pnas.1014792108`, retracted 2015-03-30, `PMC4394302`).
- **Locators and verbatim excerpts:**
  - PDF p. 27: `"demonstrando que o GRP pode modular a producao de citocinas de linfocitos Th1 e Th2 em um modelo de asma (ZHOU et al., 2011)"`
  - PDF p. 50: `"increased GRP production is linked with proinflammatory conditions, modulating immune cells in asthma (ZHOU et al., 2011)"`
  - PDF p. 92: `"correlate the increased production of GRP with immune cells function and, therefore, its involvement in asthma (Zhou et al. 2011)"`
  - Bibliographies: PDF pp. 66 and 152 (no mention of retraction).

### H6 (`reference_only` -> `supporting_text`)
- **Document:** Barrera-Mendoza CC et al., *Vitaminas antioxidantes en asma*, *Rev Alerg Mex* 2018;65(1):61-77 (`10.29262/ram.v65i1.306`).
- **Verified full text:** `https://www.scielo.org.mx/pdf/ram/v65n1/2448-9190-ram-65-01-61.pdf` (HTTP 200, 337 KB, 18 pages).
- **Retracted paper cited:** Hemila et al., *Clin Transl Allergy* 2011;1(1):9 (`10.1186/2045-7022-1-9`, retracted 2012-03-16, `PMC3320558`).
- **Locator and verbatim excerpt:** PDF p. 12 (journal p. 72), summary evidence table (Vitamin C, `200 mg/dia`, 60 children aged 7-10 years, Tanta, Egypt), ref 75 (listed on PDF p. 17 / journal p. 77, no mention of retraction): `"Efecto heterogeneo de la ingesta de vitamina C en los sintomas del asma. El efecto de este nutriente en C-ACT y en VEF1 fue dependiente de la edad, presentando el mejor efecto los ninos de 7-8.2 anos75"`.

## Unresolved OA/blocked records (5)

- **L11** (`10.22541/au.170663856.63528533/v1`, green OA Authorea preprint): PDF URL returned HTTP 403 Forbidden (`index_only`).
- **Z9** (`10.1177/1010428317694321`, gold OA *Tumor Biology*): SAGE PDF URL returned HTTP 403 Forbidden; no PMCID (`reference_only`).
- **Z12** (`10.1039/c8md00632f`, bronze OA *MedChemComm*): `PMC6533884` XML contains `<front>` metadata only (no `<body>`); RSC PDF URL returned HTTP 403 Forbidden (`reference_only`).
- **Z15** (`http://hdl.handle.net/10183/157918`, green OA UFRGS thesis): bitstream PDF returned HTTP 502 Bad Gateway and landing page was unreachable (`index_only`).
- **Z18** (`https://digitalcommons.unmc.edu/etd/345`, green OA UNMC dissertation): landing page returned HTTP 200 exposing PDF link (`article=1348&context=etd`), but direct PDF download returned HTTP 403 Forbidden (`index_only`).

## Closed-access `reference_only` records (17)

No open-access PDF or manuscript was found in OpenAlex, Unpaywall, or Semantic Scholar for the remaining 17 records (`N1`, `N3`, `L5`, `L6`, `L9`, `Z1`, `Z3`, `Z6`, `Z7`, `Z8`, `Z14`, `Z19`, `Z20`, `H2`, `H3`, `H5`, `V1`); all retain exact Crossref DOI metadata verification and require subscriber or library access to inspect in-text usage.
