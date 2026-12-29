# Pooling scale in the childhood pollen review

Checked 29 December 2026. For the [review of airborne pollen and childhood asthma](https://pmc.ncbi.nlm.nih.gov/articles/PMC12229992/), pooling the displayed odds ratios directly reproduces the seven summaries in Figures 2–6. Pooling their logarithms changes some intervals and the estimates of heterogeneity. The clearest example is tree pollen. With just four rows, whether the interval includes one depends on both the scale and the uncertainty calculation.

## What can be reproduced

The [calculation](pollen.py) uses each plot's point estimates and confidence limits in chart order. We checked the XML against the [direct file inventory](../../fulltext/direct/files.csv) and read the original panels in [Figure 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12229992.1/fped-13-1614071-g002.jpg), [Figure 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC12229992.1/fped-13-1614071-g003.jpg), [Figure 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC12229992.1/fped-13-1614071-g004.jpg), [Figure 5](https://pmc-oa-opendata.s3.amazonaws.com/PMC12229992.1/fped-13-1614071-g005.jpg) and [Figure 6](https://pmc-oa-opendata.s3.amazonaws.com/PMC12229992.1/fped-13-1614071-g006.jpg).

For the first calculation we divide each interval width by 3.92 and use the fixed or random effects specified on the plot. All seven pooled values and their endpoints agree with the printed numbers to two decimals. All 32 weights agree to within 0.005 percentage points. This supports a reconstruction of the arithmetic. The original analysis files were unavailable.

The second calculation applies the same width rule after taking logarithms, pools on that scale and exponentiates the results. This allows asymmetric limits on the ratio scale. It uses the Methods rule for choosing random effects, requiring both I² above 50% and a heterogeneity P below 0.1. The last column uses the same log-scale weights with a modified Knapp–Hartung interval.

| Panel | Rows | Reproduced OR (95% CI) | Log-scale pooling, normal limits | Log-scale pooling, modified limits |
|---|---:|---|---|---|
| 2, all | 9 | 1.23 (1.13–1.33) | 1.26 (1.16–1.38) | 1.08–1.49 |
| 3, tree | 4 | 1.56 (0.99–2.12) | 1.55 (1.02–2.36) | 0.78–3.07 |
| 4, grass and weed | 5 | 1.06 (1.01–1.12) | 1.07 (1.01–1.13) | 0.96–1.20 |
| 5A | 5 | 1.35 (1.20–1.50) | 1.37 (1.22–1.55) | 1.16–1.63 |
| 5B | 4 | 1.08 (1.06–1.10) | 1.11 (1.02–1.21) | 0.83–1.48 |
| 6A, preschool | 2 | 1.31 (0.53–2.09) | 1.36 (0.76–2.45) | 0.03–60.62 |
| 6B, school age | 3 | 1.52 (1.32–1.73) | 1.88 (1.23–2.86) | 0.71–4.96 |

* **Tree pollen.** The [P value beside I²](meta.md) describes heterogeneity. With log-scale pooling, the normal interval excludes one narrowly. The modified interval includes one. Figure 3 displays one very narrow interval as 1.00–1.01, so input rounding matters.
* **Preschool children.** Figure 6A labels its weights as random effects despite I² = 50.4% and P = 0.156. Only the first condition in Methods holds. Applying both conditions on the original scale gives a fixed-effect summary of 1.08 (1.06–1.10). With two rows, the narrower interval depends heavily on the very precise second row.
* **Figures 5B and 6B.** Recalculating on the log scale changes I² from 42.6% to 78.7% and from 17.5% to 63.2%, respectively. Both panels now meet the two conditions. The log-scale fixed-effect summaries would be 1.08 (1.06–1.10) and 1.56 (1.37–1.79). This separates the scale change from the change in weighting.

Run `python3 -B research/abstracts/context-recheck/pollen.py`. The script uses inverse variance weights, DerSimonian–Laird between-study variance for random effects, and a two-sided normal multiplier of 1.96. The modified interval multiplies the pooled standard error by the square root of the larger of one and the weighted residual sum of squares divided by the degrees of freedom. It uses a t critical value with one fewer degree of freedom than the number of rows.

These are sensitivities to analysis choices using rounded plot inputs. Panels share studies. This check does not establish the comparability of exposure units, populations or adjustments, or provide a single corrected effect.
