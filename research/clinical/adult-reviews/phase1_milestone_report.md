# Phase 1 Summary

Consolidated into [`report.md`](report.md). Phase 1 scripts and CSV outputs remain directly runnable via:

```bash
python3 meta_calc.py
python3 audit_phase1_flagged.py
```

For `Guven 2014` (`PMID 25003729`, `74.5%` — **not** the largest row in Table 1 / Fig 2; `Dixit 2020` at `84.21%` is largest), the verbatim retraction notice (`PMID 26708400`) cites missing informed consent in one patient and explicitly states *"this error does not affect the validity of the study"*; leaving it out in [`phase1_recalc_pmc11999425.csv`](phase1_recalc_pmc11999425.csv) (36 rows, including equal-weight arithmetic means: `35.2467%` overall vs `31.6782%` excluding `Guven 2014`) is strictly an ethics/retraction-status sensitivity.
