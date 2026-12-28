# Vitamin D and Asthma Systematic Review Audit

Replication and extension audit of published vitamin D + asthma systematic reviews, meta-analyses, and umbrella/overview reviews (access date: 2026-12-28).

See [report.md](report.md) for full methodology, screened-vs-checked accounting, primary-source findings, ordinary explanations, caveats, and unresolved records.

## Files

- `report.md` — full structured audit report
- `screened_bibliography.csv` — 61 minimal PubMed bibliographic records (no abstracts or full texts) for standalone offline reproduction
- `reviews_inventory.csv` — 65 screened records with PMID/PMCID/DOI, scope, access status, and disposition
- `trial_audit.csv` — 31 arm-by-arm extraction comparisons vs primary trial records and reference syntheses
- `recalculations.csv` — 444 recalculated effect rows across IV-FE, MH-FE, Peto-FE OR, DL, REML, PM, and REML-HKSJ (truncated and raw)
- `liu2022_recalculations.csv` — 246 Liu et al. (2022) replication, subgroup, sensitivity, and leave-one-out rows
- `replicate_liu2022.py` — self-contained Python 3 stdlib script replicating Liu et al. (2022) (`doi:10.3389/fnut.2022.860628`)
- `audit_vitd_reviews.py` — Python 3 stdlib script regenerating `reviews_inventory.csv`, `trial_audit.csv`, and `recalculations.csv`

## Reproduce

```bash
python3 research/clinical/vitamin-d/replicate_liu2022.py
python3 research/clinical/vitamin-d/audit_vitd_reviews.py
```
