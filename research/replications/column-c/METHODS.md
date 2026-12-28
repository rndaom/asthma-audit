# Reproducing the Column C follow-up

The accompanying report contains the findings and links to the originals. All tables and derived CSVs here contain published summaries or public spreadsheet values. No individual patient records were used. Run the scripts from an extracted copy in a new working directory. Scripts replace their output files. Use Python 3.10 or newer. Only bars.py also requires ImageMagick with the magick command.

## Clinical checks

The input values are embedded in the scripts. Verify against [Cao et al., Tables 1–8](https://www.wjgnet.com/2307-8960/full/v11/i31/7610.htm), [He et al., Tables I–V](https://pjms.org.pk/index.php/pjms/article/download/12488/3194) and [Jin et al., Table III](https://pjms.org.pk/index.php/pjms/article/download/5749/1351). The clinical scripts below work offline.

```
python3 between.py
python3 bounds.py
python3 he-outcomes.py
python3 consistency.py
```

Read pairs.csv first. It pairs each printed t with its published p. True under Overlap means this particular check could not rule out agreement. The p ranges come from the Student distribution over a continuous interval of degrees of freedom. The independent-group and within-group tests in child-asthma-check.csv and paired-bounds.csv address a separate question, whether summary measurements can yield the reported statistics. No multiple-testing adjustment has been applied to the recalculations. These are internal reproducibility diagnostics.

The reassignment check is a maximum bipartite matching. A printed t and printed p share an edge if their rounding intervals permit agreement somewhere in the allowed range. Each entry is available once. This is deliberately permissive. The six compatible pairs under arbitrary reassignment do not establish an alternative allocation.

The optional command below reads a saved HTML copy of [the NIH archive article](https://pmc.ncbi.nlm.nih.gov/articles/PMC10698450/). It checks all 46 pairs directly in the HTML and numerically integrates the t density after an angular substitution. Changes to the archive markup could require adjustments to the HTML parser.

```
python3 verify.py cao.html
```

The file flow.csv uses the spirometry assumptions in the report. The last column is a conservative lower bound on the largest required individual discrepancy in litres. For subset.csv, a positive bound is the minimum percentage-point gap required by one narrower CD8 definition. A zero means the calculation cannot exclude equal definitions. Neither column reports a measured discrepancy in a specific patient. The He t and p comparison in control.csv allows 58–118 degrees of freedom, rounding the lower end down from 59 for a conservative calculation.

## Mouse figures

Use the [2025 preprint workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12148055.1/media-2.xlsx) saved as early.xlsx, the [2026 archived workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13652110.1/NIHMS2212242-supplement-2.xlsx) saved as later.xlsx, and the [publisher image](https://ars.els-cdn.com/content/image/1-s2.0-S2211124726009691-gr2_lrg.jpg) saved as figure.jpg. The scripts check the file versions where exact content matters.

```
python3 versions.py early.xlsx later.xlsx
python3 sequences.py later.xlsx
python3 misses.py later.xlsx
python3 check_deeper.py later.xlsx
python3 figure2h.py later.xlsx > all.csv
python3 bars.py figure.jpg all.csv > bars.csv
python3 verify6.py later.xlsx > fig6b.csv
python3 partition.py
```

The six seed fits use an offset, a scale, clipping at a repeated extreme and rounding to two decimals. The first draw is excluded from estimating each affine line but included in scoring. Coefficients were fitted retrospectively. The sum-preserving witness in the output of misses.py also uses observed totals. It is a feasibility illustration only.

The 32,160 stopping-row search is in check_deeper.py. The 3,072 runs in all.csv are a separate overlapping search varying inclusion, the last row in column L and mean versus median. Bits 0 through 5 of Mask retain the ranges for C−, F−, I−, C+, F+, I+ respectively. Both searches use the [archived image](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/5b2a/13652110/fc23ecb9117f/nihms-2212242-f0003.webp) for dot coordinates. Pixel discrepancies in bars.csv instead refer to the much larger publisher JPEG. They measure a separate feature of the same plot.

The [allergen experiment figure](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/5b2a/13652110/2362dfdcd01b/nihms-2212242-f0007.webp) has no public animal key. The initial calculation treats blank lines as group boundaries. The alternative grouping exercise enumerates all 18,150 ordered nonempty partitions of nine fields into three groups. Results depend on the interpretation of labels, which fields were included and whether each symbol represents a mouse.
