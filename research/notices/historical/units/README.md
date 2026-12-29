# Two historical unit corrections and the saved abstracts

29 December 2026 · [Historical notice audit](../HISTORICAL_REPORT.md) · [Offline checks](check.py)

The earlier audit recorded both corrections. In the saved Europe PMC abstracts, the corresponding entries still use the original units. Neither saved MED record includes an “Erratum in” link. The PMC notice headers link directly to the articles, and their titles, volumes and starting pages agree.

| Earlier entry | Saved abstract | Printed correction |
|---|---|---|
| [HIST-003](../historical_recovery.csv#L4) | [PMID 2910398](https://europepmc.org/article/MED/2910398) uses L/min three times for forced expiratory volume in one second (FEV₁). | [CMAJ 1989, volume 140, page 792](https://pmc.ncbi.nlm.nih.gov/articles/PMC1268803/), bottom of column 3. The editor specifies litres for FEV₁. |
| [HIST-S3-06](../historical_recovery.csv#L27) | [PMID 6812818](https://europepmc.org/article/MED/6812818) uses ×10⁹/L six times for eosinophil counts, including three standard deviations. | [BMJ 1982, volume 285, page 1526](https://pmc.ncbi.nlm.nih.gov/articles/PMC1500475/), bottom of column 2. The notice specifies ×10⁶/L and states that the change does not affect statistical significance. |

The first correction changes the unit label from a flow rate to a volume. The second changes the printed multiplier by a factor of 1,000. The notice’s statement about significance concerns the analysis. It does not imply that the unit was unchanged.

This comparison adds no notices and makes no claim about current database displays. It checks the wording of the saved records against the scans. It does not reinterpret the studies or verify the underlying measurements.

Run `python3 check.py` here for the historical entries and [abstract inventory](../../../abstracts/number-overlap/coverage.csv). With the retained files, add `--direct DIR --notices DIR` for the numbered Europe PMC pages and the archive rooted at `research/notices`. The script checks the saved units, PMC links and scan hashes. The printed corrections were read visually.
