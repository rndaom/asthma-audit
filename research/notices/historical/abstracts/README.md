# Two trial abstracts differ from later Thorax corrections

29 December 2026 · [Historical notice audit](../HISTORICAL_REPORT.md) · [Offline check](check.py)

Two asthma trial abstracts in the saved Europe PMC records still contain figures that the journal corrected. These are [previously documented notices](../historical_recovery.csv). The comparison adds the corresponding abstract evidence and does not establish what a live database currently displays.

| Trial and endpoint | Saved abstract | Journal correction |
|---|---|---|
| [PMID 8346490](https://europepmc.org/article/MED/8346490) · median duration of bronchodilatation with salbutamol | 9 hours 16 minutes | [6 hours 16 minutes](https://pmc.ncbi.nlm.nih.gov/articles/PMC464931/) |
| [PMID 6344309](https://europepmc.org/article/MED/6344309) · fall in peak expiratory flow rate after propranolol | 87.4% ± 13.2% | [12.6% ± 1.6%](https://pmc.ncbi.nlm.nih.gov/articles/PMC459574/) |

**1993, [HIST-S2-08](../historical_recovery.csv#L19).** The [study](https://pmc.ncbi.nlm.nih.gov/articles/PMC464582/) compared treatments in random order within 15 participants. The duration was the median time at or above 20% of the maximum achieved increase in FEV₁. The first correction in column 3 of page 1188 identifies the abstract Results on page 611, line 8. It concerns the salbutamol comparator in a formoterol study. The difference is three hours. The saved record separately links a [comment](https://pubmed.ncbi.nlm.nih.gov/7908764/).

**1983, [HIST-S4-09](../historical_recovery.csv#L41).** The [study](https://pmc.ncbi.nlm.nih.gov/articles/PMC459498/) compared airway responses in 11 participants. The final correction in column 2 of page 400 explicitly identifies the abstract and Table 2. It refers to the decrease in peak expiratory flow rate, the first of two large-airway measures listed after propranolol. The reported mean fall changes by 74.8 percentage points. The two means add to 100%, but taking the complement alone does not explain the different ± terms. The notice does not explain how the discrepancy arose.

The PMC headers identify the corrected articles, and the printed locations and titles agree. Neither saved abstract record includes an “Erratum in” link. This check compares the saved wording with the notices. It does not reconstruct trial data or independently verify the contents of the original Table 2.

Run `python3 check.py` here to check the public records. Add `--direct DIR --notices DIR` for the saved Europe PMC pages and the notice archive rooted at `research/notices`. The script checks the text, target links and scan hashes. The correction wording was read visually.
