# Repeated numbers across published tables

In the first [interim comparison](first-coverage.json), six sets of numbers recurred across five pairs of articles. [All six](review.csv) had a documented explanation. Two correction or republication pairs account for three matches. A reply reproduces a trial table, two journals co-published the same work, and a later paper attributes a table to a previous analysis. The comparison alone cannot distinguish these cases from an unexplained repetition.

The input was the first 25,000 direct file attempts. At this point 17,512 documents were checked, 523 were marked as case reports, 63 paths were missing and 6,901 files awaited a second retrieval. One file, PMC13658142.1, had different content hashes on the two retrievals and was left out. Among the 41,175 tables examined, 13,887 had enough numbers to compare. The [match rows](first-matches.csv) give one-based XML table positions, which can differ from printed table numbers. The checks do not cover figures or tables supplied only as images.

## Method

The [collector](../collect.py) applies [table checks](../patterns.py) to article XML in memory. It omits tables with cues for individual records, tables with fewer than four or more than 500 body rows and cells with complex notation. At least three row labels must contain words. Numeric extraction skips the first column and requires at least four rows yielding numbers, 24 numbers, 16 distinct values and six distinct non-integer values. Signs and repetitions count. A plus sign and redundant zeros are removed. Range punctuation, footnotes, thousands separators, symbols and labels can affect extraction.

The first digest covers sorted numeric tokens including repeats. A second covers their original order and row breaks. A match on either digest refers only to extracted numbers. Equal hashes cannot establish that all source cells or their meanings are identical. Changed subsets or rounding may hide reuse. Multiple versions of the same PMC record alone never count as a cross-article match. The same pass records counts of editorial links and possible supplement types to help locate follow-up material. These counts do not establish a correction or authorize opening a supplement.

## Reproduction

After collecting and exporting the direct inventory, run `python -B research/fulltext/find_patterns.py direct`. The default output directory is `research/fulltext/patterns/`. The collector now calculates these digests on the first retrieval. For older local retrievals only, `python -B research/fulltext/recheck_patterns.py` fills previously missing comparisons when the original article hash and numerical checks agree. Running on a later or larger inventory can add matches. Compare the full digest and article pair to [the reviewed records](review.csv).
