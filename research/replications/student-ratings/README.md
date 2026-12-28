# Student Ratings Seed Reproduction Check

Standalone reproduction check comparing the public `StudentPerformanceFactors.csv` educational dataset (`N = 6,607` rows) against a legacy MT19937 (`RandomState`) simulation initialized with seed `42` (with seed `43` as a control), alongside two reported group-comparison statistics from [doi:10.62486/mo202551](https://doi.org/10.62486/mo202551) (p. 3) and the reference note at [paperflags.vercel.app/paper/seed](https://paperflags.vercel.app/paper/seed).

**Scope:** This is a synthetic/educational dataset seed-reproduction check, separate from the clinical asthma literature audit. It records numerical reproducibility only and makes no claim of author intent.

## Public Sources & Checksums

Fetched and verified in full by [replay.py](replay.py) (temporary downloads removed after verification):

- **Kaggle archive (`StudentPerformanceFactors.csv` inside zip):** [lainguyn123/student-performance-factors](https://www.kaggle.com/api/v1/datasets/download/lainguyn123/student-performance-factors) — extracted CSV `641,949` bytes, `SHA-256: e8df8c4148ef83fb295ca1c092f2c6ee15272c0a8e3018b769a788ab50e96e97` (CRLF line endings; matches the dated LF copies after normalizing line endings).
- **Dated copy 1 (`Oct10.csv`):** [Louise726/DS-ML](https://raw.githubusercontent.com/Louise726/DS-ML/6d687f74ad386c1e4d90ea5bcf26ed296854c839/StudentPerformanceFactors.csv) — `635,341` bytes, `SHA-256: 355c3cc1c45c0f9fa1c0cf4d3d6ace13297df96dbbf1155e1b1d329bf1d38afb`.
- **Dated copy 2 (`Oct19.csv`):** [Abdussamed-1/Hi-Kod-Workshops](https://raw.githubusercontent.com/Abdussamed-1/Hi-Kod-Workshops/16be6ede61858e8d13177cd47a41156c3d7bf16b/Data_analys/StudentPerformanceFactors.csv) — `635,341` bytes, `SHA-256: 355c3cc1c45c0f9fa1c0cf4d3d6ace13297df96dbbf1155e1b1d329bf1d38afb`.

## Verified Outputs

Re-running `replay.py` reproduces both committed CSVs byte-for-byte:

- **[inputs.csv](inputs.csv)** (`SHA-256: 7b13dceb692a7cdbe94062336bdf0d20d9c44bd693a493156f1e899b7d0b390f`): across all `19` predictor columns (`125,298` non-empty cells), seed `42` matches **`125,298 / 125,298`** cells while control seed `43` matches `47,941 / 125,298` (e.g., `Motivation_Level`: `6,607 / 6,607` for seed `42` vs `2,529 / 6,607` for seed `43`).
- **[comparisons.csv](comparisons.csv)** (`SHA-256: 91024d1e9a040acdb94e8e045b887d0a70bf66bf142e946689ebc995a2f3b377`):
  - Full dataset (`n = 6,607`): `Internet_Access` `t = 4.188986958317149` (`p = 2.8385046310257942e-05`); `School_Type` `F = 0.5166068872914008` (`p = 0.4723181126215956`).
  - Complete cases (`n = 6,378`): `Internet_Access` **`t = 4.08756319841647`** (`p = 4.412828386106008e-05`); `School_Type` **`F = 0.7531963873423518`** (`p = 0.38549878102383195`).

## Reproduction

```bash
python3 -B research/replications/student-ratings/replay.py
```

Pass `--local <dir>` if `kaggle.zip`, `Oct10.csv`, and `Oct19.csv` are already downloaded locally. Uses Python 3 standard library plus the repository's `research/abstracts/probabilities/distributions.py`.
