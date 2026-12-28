# Broad full-text triage

`triage_broad.py` assigns every flagged candidate row from broad full-text exports to one of three mutually exclusive tiers with exact set closure.

## Inputs

- Export directory (`--in-dir`, default `research/fulltext/broad`): `files.csv` (provides `shard` and `mentions`) and `candidates.csv` (flagged table checks).
- Broad index directory (`--broad-index-dir`, default `data/broad`): `index-*.csv` (`match` field: `title` or `other`).
- Version catalog (`--versions`, default `research/discovery/pmc/versions.csv`): `versions` list per `pmcid`.

## Tier definitions

Rules are evaluated in order. Each candidate row receives exactly one tier:

1. `tier1_title_or_explicit_asthma` — Broad index `match` equals `title`, or `mentions` in `files.csv` is non-empty (explicit asthma term in the parsed XML). Intended for full 25-column XML adjudication.
2. `tier2_broad_high_signal_flags` — Remaining `match == "other"` rows whose `method` is `intervals`, `regression`, or `t_pairs`. Intended for targeted relevance and XML verification.
3. `tier3_broad_incidental_or_low_signal` — All remaining rows. Intended for structured relevance and scope screening.

## Closure guarantee

The script verifies that the number of output rows equals the number of input candidate rows and that the sum of per-tier counts matches the total. Rows are sorted deterministically by tier, shard, `pmcid`, `version`, table, row, and column. It runs safely on partial exports as well as complete runs.

## Usage

```sh
python3 -W error -B research/fulltext/triage_broad.py --self-test
python3 -W error -B research/fulltext/triage_broad.py \
  --in-dir research/fulltext/broad \
  --out research/fulltext/broad/triage.csv
```
