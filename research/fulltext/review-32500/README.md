# Full-Text Numerical Audit Review (Rows `32501..35000`: `17` Articles, `26` Items)

Check date: `2026-12-28`
Input: 1-based data rows `32501..35000` of [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv), yielding **17** unique flagged documents and **26** exact candidates (**25** `flags` + **1** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**26** rows, `REV32500-001`..`REV32500-026`, exact **25** columns matching `review-2500`–`review-30000`; `17/17` S3 OA `.1` XMLs `sha256_verified = true`; exact `26/26` closure; zero patient-identifying data).

## 1. Verdict Summary (`26` Items across `17` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **20** | `13` `direct_asthma`, `5` `adjacent_respiratory_or_allergy`, `2` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **6** | `4` `direct_asthma`, `2` `non_asthma_broad` |
| `parser_false_positive_column_or_unit_mismatch` | **0** | `0` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **26** | Exact `26 / 26` closure (`25` `flags` + `1` `pairs`) |

**Document, version, notice, and overlap status (`17 / 17` articles):**
- Unique documents by relevance: `10` `direct_asthma`, `4` `adjacent_respiratory_or_allergy`, `3` `non_asthma_broad`. **16 / 17** documents carry at least one `confirmed_numerical_or_table_error` (`10` `direct_asthma`, `4` `adjacent_respiratory_or_allergy`, `2` `non_asthma_broad`). `affects_conclusion` is `unclear` (`2`, both in `PMC4341338.1`: `REV32500-025` and `REV32500-026`) and `no` or qualified `no_*` (`24`).
- **PMC version inventory (`17 / 17`):** All **17 / 17** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and **0 / 17** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed notices & overlaps:** **0 / 17** carry an erratum, expression of concern, or retraction in PubMed records for the target article itself, and **0 / 17** overlap prior review or notice inventories.

## 2. Reporting Conflicts vs Reevaluation-Supported Conclusions

Where adjacent cells conflict, reevaluation flags the discordant entry without attributing intent; absent raw data or software output, specific error mechanisms remain conditional hypotheses:

- **`PMC4341338.1`** (`REV32500-024..026`, `direct_asthma`, 3/3 confirmed): Table 2 prints `223/33488 (6.66%)` (consistent with `223/3348 = 6.661%`, trailing `8`) and `89/680 (13.92%)` vs exact `13.09%`; Table 5 (`TLR4` `rs1927911` `CT+TT`) prints `aOR = 0.20 (0.27–0.94)` (`0.20` lies outside the CI, whose geometric midpoint is `0.504`). Two rows (`REV32500-025`, `REV32500-026`) are marked `affects_conclusion = unclear` without original model output.
- **`PMC4324031.1`** (`REV32500-008..011`, `direct_asthma`, 2 confirmed, 2 benign): Table 4 `Atopy` Outdoor NO2 prints `beta = 7.52 (-0.39; 2.56)` whereas the three adjacent columns print `1.09` (CI midpoint `1.085`; `7.52` matches the `Atopy` row in Table 3 directly above); Table 6 Non-asthmatic O3 prints `beta = -0.14 (-0.76; -0.48)` (missing sign flip on `+0.48`). Both Table 6 PM10 rows (`-1.13 [0.16; -2.42]`, `-1.28 [-0.36; -2.20]`) are benign upper-before-lower bound order matching `beta` exactly.
- **`PMC4611361.1`** (`REV32500-022..023`, `non_asthma_broad`, 1 confirmed, 1 benign): Table 5 `Don't know` (`REV32500-023`) prints `51/964 (3.2%)` and row total `113/3111 (3.6%)` (`3.2%` and `113/3111` match the `Other` row immediately above, while row counts `41+83+30+51 = 205` exceed `113`; likely `31/964 = 3.22%`, conditional without raw data).
- **`PMC4257759.1`** (`REV32500-006`, `direct_asthma`, `t_pairs`): Table 2 (`n = 58`) prints `t = 0.863`, `p = 0.3119`, whereas two-sided `t(df = 56)` gives `p = 0.392`.
- **`PMC4620607.1`** (`REV32500-016..017`, `adjacent_respiratory_or_allergy`): Tables 2 and 4 duplicate the reversed crude OR `1.46 (1.88–1.81)` (`p = 0.000`), while the adjusted OR `1.60 (1.24–2.02)` is internally consistent.
- **`PMC4209798.1`** (`REV32500-004`, `direct_asthma`): Table 2 ICS-adjusted prints `OR = 7.68 (0.89–6.17)`, `p = 0.06` (adjacent INCS-adjusted row prints `7.13 [0.83–61.17]`).

## 3. Additional Confirmed Errors (`10`) and Benign Explanations (`6`)

- **Other confirmed errors (`10`):** `PMC4080510.1` (`1.56 [1.27–1.1]`, truncated upper CI), `PMC4102462.1` (`0.80 [53–1.22]`, dropped `0.` prefix), `PMC4189933.1` (`32/129 [26.4%]` vs `24.8%`), `PMC4245732.1` (`6/29 [31.0%]` vs `20.7%`), `PMC4281071.1` (`346/588 [59.1%]` vs `58.8%`), `PMC4425915.1` (`129/209 [14%]`; `129/907 = 14.2%`), `PMC4442148.1` (`19/24 [68%]` vs `79.2%`), `PMC4618939.1` (`3/700 [64.2%]` vs `0.43%`), `PMC4657282.1` (`1.9 [0.93–.9]`, omitted leading digit), and `PMC4773719.1` (`100/100 [50.0%]`; control genotypes `66+100+34 = 200`).
- **Benign (`6`):** `PMC4324031.1` (`2`: Table 6 PM10 upper-before-lower CIs noted above), `PMC4618939.1` (`2`: `198/684` rounded to `29.0%`, `6/1091 = 0.550%` rounded to `0.6%`), `PMC4490321.1` (`REV32500-021`: `85/185` rounded to `46.0%` vs `45.95%`), and `PMC4611361.1` (`REV32500-022`: Vancouver oil heating `7/632` printed `1.0%` vs `1.11%`).
