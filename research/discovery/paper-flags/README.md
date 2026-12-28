# PaperFlags Inventory Join & Asthma-Query Review

Offline join of the cached `24,152` unique PaperFlags records (`243` pages: `242` `all-*.json` + `1` `asthma-00000.json`) against the direct (`223,698`) and broad (`733,039`) PubMed/PMC inventories, `research/notices/master_notices_audit.csv`, and `research/discovery/withdrawn/complete/matches.csv`. Checked `2026-12-28` using public NCBI E-utilities and existing repository audits only.

## Outputs

- **[join_inventory.py](join_inventory.py)** — offline join script reading the cached PaperFlags pages and writing `matches.csv` and `summary.json`.
- **[matches.csv](matches.csv)** — `448` unique records matching `direct`, `broad`, or `asthma-00000.json` (`in_master=97`, `in_withdrawn=443`, `in_direct=85`, `in_broad=441`, `in_asthma_query=60`). By `remediation_note`: `already_in_master_notices_audit=97`, `in_withdrawn_matches_only=346`, `uncovered_direct_hit=2`, `uncovered_broad_only_hit=3`.
- **[summary.json](summary.json)** — exact overlap counts and totals.
- **[asthma_60_review.csv](asthma_60_review.csv)** — record-level audit of all `60` `asthma`-query items (`57` already in `master_notices_audit.csv`, `2` retracted records verified via PubMed, `1` questioned observational study audited under `research/replications/x122/`).

## Non-Master `asthma`-Query Items (`3 / 60`)

1. **`r45340`** — [PMID:33676551](https://pubmed.ncbi.nlm.nih.gov/33676551/) / [PMC7936503](https://pmc.ncbi.nlm.nih.gov/articles/PMC7936503/) (*Allergy, Asthma & Clinical Immunology*, 2021; `10.1186/s13223-021-00527-4`). Mouse allergic rhinitis study (`adjacent_respiratory_or_allergy`; journal name contains `"asthma"`). PubMed lists `Retracted Publication` with linked `RetractionIn` [PMID:37316883](https://pubmed.ncbi.nlm.nih.gov/37316883/) (`2023-06-14`, `10.1186/s13223-023-00807-1`). Present in `research/discovery/withdrawn/complete/matches.csv`.
2. **`r72640`** — [PMID:27471520](https://pubmed.ncbi.nlm.nih.gov/27471520/) / [PMC4963993](https://pmc.ncbi.nlm.nih.gov/articles/PMC4963993/) (*Allergy, Asthma & Clinical Immunology*, 2016; `10.1186/s13223-016-0135-z`). *Lantana camara* pollen allergy study (`adjacent_respiratory_or_allergy`; journal name contains `"asthma"`). PubMed lists `Retracted Publication` with linked `RetractionIn` [PMID:39748234](https://pubmed.ncbi.nlm.nih.gov/39748234/) (`2025-01-02`, `10.1186/s13223-024-00946-z`). Present in `research/discovery/withdrawn/complete/matches.csv`.
3. **`x122`** — [PMID:36180331](https://pubmed.ncbi.nlm.nih.gov/36180331/) / [PMC10109516](https://pmc.ncbi.nlm.nih.gov/articles/PMC10109516/) (*Academic Pediatrics*, 2023; `10.1016/j.acap.2022.08.006`). `direct_asthma`, PaperFlags status `Questioned`; no PubMed or Crossref notice. Audited in [research/replications/x122/README.md](../../replications/x122/README.md): `100/100` internal Table 1–3 checks pass, with no independently supportable internal numerical or table-integrity error beyond ordinary observational limitations acknowledged by the authors.

## Other Uncovered `direct` / `broad` Matches (`4` outside `asthma`-query)

- **`popcorn-workers`** (`uncovered_direct_hit`) — [PMID:12151470](https://pubmed.ncbi.nlm.nih.gov/12151470/) (*N Engl J Med*, 2002; `10.1056/nejmoa020300`). Clinical bronchiolitis obliterans (not asthma); PubMed lists `Journal Article` with no linked notice.
- **`preschool-dyes`** (`uncovered_broad_only_hit`) — [PMID:15155391](https://pubmed.ncbi.nlm.nih.gov/15155391/) / [PMC1719942](https://pmc.ncbi.nlm.nih.gov/articles/PMC1719942/) (*Arch Dis Child*, 2004; `10.1136/adc.2003.031435`). Hyperactivity challenge RCT (non-asthma); PubMed links `ErratumIn` [PMID:16040891](https://pubmed.ncbi.nlm.nih.gov/16040891/) (`2005-08`, `10.1136/adc.2005.072157`).
- **`upf-evidence`** (`uncovered_broad_only_hit`) — [PMID:38418082](https://pubmed.ncbi.nlm.nih.gov/38418082/) / [PMC10899807](https://pmc.ncbi.nlm.nih.gov/articles/PMC10899807/) (*BMJ*, 2024; `10.1136/bmj-2023-077310`). Ultra-processed food umbrella review (broad health outcomes, non-primary asthma); no PubMed notice.
- **`x92`** (`uncovered_broad_only_hit`) — [PMID:34446707](https://pubmed.ncbi.nlm.nih.gov/34446707/) / [PMC8390461](https://pmc.ncbi.nlm.nih.gov/articles/PMC8390461/) (*Nature Communications*, 2021; `10.1038/s41467-021-25040-5`). COVID-19 ARDS tracheal aspirate RNA-seq (non-asthma); no PubMed notice (`UpdateOf` preprint only).
