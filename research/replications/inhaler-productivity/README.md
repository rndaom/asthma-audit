# Two annual totals for productive days lost in Spain

[Lewis et al. (2016)](https://doi.org/10.1186/s12913-016-1482-7) report **9,895,128 days** in Table 5 and **9,714,900 days** in Table 6 for the same two inhalers in Spain. The difference is 180,228 days. The cost in Table 6 agrees with its own smaller count. The totals combine asthma and COPD, so the difference cannot be assigned to asthma alone.

## Comparing the two tables

In the [article PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC4942909.1/PMC4942909.1.pdf), compare Table 5, p. 5, lost productivity, with Table 6, p. 7, total productive days lost. Table 6 splits the total according to attribution to poor technique. Its two Spanish components sum to 8,215.5 + 1,499.4 = 9,714.9 thousand. Using the total avoids comparing a subset with the full population. Rounding to whole days and to tenths of a thousand permits a difference of up to 50.5 days.

| Country | Table 5 days | Table 6 days | Table 5 minus Table 6 | Cost from Table 5 days (€m) | Cost from Table 6 days (€m) | Table 6 printed (€m) |
|---|---:|---:|---:|---:|---:|---:|
| Spain | 9,895,128 | 9,714,900 | +180,228 | 613.869 | 602.688 | 602.7 |
| Sweden | 5,736,196 | 5,736,200 | −4 | 1,178.784 | 1,178.785 | 1,178.8 |
| UK | 14,712,035 | 14,712,000 | +35 | 2,489.537 | 2,489.531 | 2,489.6 |

Each calculation uses the daily price stored in [Additional file 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC4942909.1/12913_2016_1482_MOESM1_ESM.xlsx), first sheet, rows 61 and 63, columns B–D. Both conditions use the same price within a country. For the UK, allowing 50 days of rounding still puts the calculated cost below €2,489.55 million at the stored rate. Multiplying the Table 5 days by the €169.22 price printed in Table 3 gives €2,489.571 million, which rounds to the reported €2,489.6 million. Rounding the price before multiplication can therefore explain this small residual.

## One way to reproduce the day totals

Multiply the adult population by each condition's prevalence, its share receiving the combination therapy and the sum of the two device shares. Multiply those two population estimates by days lost per person and add them. These inputs come from rows 6–12, 60 and 62 of the first sheet.

For a sensitivity check, let w be the average of 0.435 and 0.345 weighted by the two device shares (rows 11–12 and 65–66). Use the 0.47 relative increase in row 72 to scale days by (1 + 0.47w)/(1 + 0.47 × 0.435). This tests whether moving from the first device's assumed poor-technique rate to the two-device mix reproduces the totals. The paper does not specify this denominator.

| Country | Days before scaling | Factor | Days after scaling |
|---|---:|---:|---:|
| Spain | 9,900,011.89 | 0.98178071 | 9,719,640.67 |
| Sweden | 5,770,329.28 | 0.99408476 | 5,736,196.42 |
| UK | 14,946,996.95 | 0.98428032 | 14,712,034.93 |

Sweden and the UK reproduce Table 5 to the nearest day. Spain needs additional assumptions. Rounding the Spanish prevalences from 3.5164% and 2.754% to 3.52% and 2.75% gives 320,040.13 and 252,277.14 people. Rounding those groups to whole people and using 12 and 24 days gives exactly 9,895,128 days before scaling. Scaling with **unrounded** groups gives 9,714,850.56 days, just enough to round to 9,714.9 thousand. Scaling the printed Table 5 value instead gives 9,714,845.76, which rounds to 9,714.8 thousand. This fit depends on both input precision and the order of operations. It cannot identify the original formulas.

## What depends on the choice?

Using the larger Spanish count adds €11.18 million to total estimated productivity costs at the same daily price. Holding the Table 6 share attributed to poor technique fixed at 1,499.4 / 9,714.9 would add about €1.73 million to that component. This is a sensitivity calculation. The article's €782 million three-country estimate includes direct costs too. The Spanish difference alone does not establish a revised total.

A transcription change, an earlier set of inputs or a difference in which days were counted could explain the two totals. Additional file 1 supplies inputs. It lacks the calculations linking the two outputs. The underlying annual event calculations and population definitions for each table would distinguish these possibilities.

Checked the PDF, [XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC4942909.1/PMC4942909.1.xml) and workbook on 29 December 2026 UTC. The PDF and XML agree on both totals. [Europe PMC](https://europepmc.org/article/MED/27406133) and the [Crossref update query](https://api.crossref.org/works?filter=updates:10.1186/s12913-016-1482-7) returned no linked correction in the records checked.

Run `python -B check.py` from this directory. To verify the source digest and literal inputs too, append the path to the original XLSX. The script reads the workbook with the repository's static cell reader.
