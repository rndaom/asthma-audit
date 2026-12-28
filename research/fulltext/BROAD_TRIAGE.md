# Broad full-text triage

`triage_broad.py` assigns every flagged candidate row from broad full-text exports to one of three mutually exclusive tiers with exact set closure.

## Inputs

- Export directory (`--in-dir`, default `research/fulltext/broad`): `files.csv` (provides `shard` and pipe-separated `mentions`) and `candidates.csv` (flagged table checks).
- Broad index directory (`--broad-index-dir`, default `data/broad`): `index-*.csv` (`match` field: `title` or `other`).
- Version catalog (`--versions`, default `research/discovery/pmc/versions.csv`): `versions` list per `pmcid`.

## Tier definitions

Because most broad-corpus articles mention asthma only in the body text or reference list, rules are evaluated in order and each candidate row receives exactly one tier:

1. `tier1_title_abstract_keyword_table` — Broad index `match` equals `title`, or pipe-separated `mentions` tokens intersect `{"title", "abstract", "keyword", "table"}`. Substantive asthma candidate intended for full table adjudication.
2. `tier2_body_high_signal` — Remaining rows with `"body"` in `mentions` tokens and `method` in `{"intervals", "regression", "t_pairs"}`. Intended for targeted XML relevance and flag verification.
3. `tier3_incidental_or_reference_only` — All remaining flagged broad records (`reference`-only mentions, empty `mentions`, or `body`-only `aggregate_counts`/`scales`). Intended for structured relevance and scope screening.

## Closure guarantee

The script verifies that the number of output rows equals the number of input candidate rows and that the sum of per-tier counts matches the total. Rows are sorted deterministically by tier, shard, `pmcid`, `version`, table, row, and column. It runs safely on partial exports as well as complete runs.

## Usage

```sh
python3 -W error -B research/fulltext/triage_broad.py --self-test
python3 -W error -B research/fulltext/triage_broad.py \
  --in-dir research/fulltext/broad \
  --out research/fulltext/broad/triage.csv
```
