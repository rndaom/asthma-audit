# A consistency check on the never-smoker analysis in PMID 41330704

The [2025 TyG-BMI study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12683744/) reports 484 people with asthma followed for a year. Two supplementary tables cannot both describe the same groups under the ordinary unadjusted analyses specified below. **At least 171 never-smokers in classes 2 and 3 combined must have had an exacerbation. The fitted model as printed could allocate at most 39.042 of the 260 first events to those groups in its estimating equation.** This is a mathematical check on the printed tables. It is not a new estimate of anyone’s risk.

The first thing to check is which class the software used for comparison. The main table already contains a mismatch in the class labels or counts. A reporting or coding error could explain the result. This check cannot establish intent, identify the correct hazard ratios or invalidate all other analyses.

## Reconstructing the counts

The [article](https://doi.org/10.4168/aair.2025.17.6.726) describes whether exacerbations occurred. This calculation assumes time to the first event per person. Its methods say that participants without an exacerbation were followed to the end of the year. Table 2 reports 359 people with an exacerbation, including 260 of the 362 never-smokers.

[Supplementary Table S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12683744.1/aair-17-726-s002.xls), rows 4–6, labels Model 1 unadjusted. For ordinary unweighted logistic regression with separate indicators for classes 2 and 3, the odds ratios compare the event odds in each class with class 1. If a class has n people and e cases, its odds are e / (n − e).

| Class | Participants | Reported odds ratio | Implied cases | Recalculated odds ratio |
|---|---:|---:|---:|---:|
| 1 | 191 | Reference | 106 | Reference |
| 2 | 223 | 4.03 | 186 | 4.0311 |
| 3 | 70 | 17.91 | 67 | 17.9088 |

Of 6,141 integer allocations totaling 359 with both cases and noncases in each class, just one reproduces both odds ratios to two decimals. Even the class 3 ratio alone selects the same allocation. These are inferred counts, conditional on that specification.

## Why timing alone cannot reconcile the tables

[Supplementary Table S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC12683744.1/aair-17-726-s004.xls), cells D6:E8, reports 151, 160 and 51 never-smokers by class. Its unadjusted model lists class 1 as the reference and hazard ratios of 0.03 and 0.10. An odds ratio and a hazard ratio measure different things. The following test does not equate them.

1. Classes 2 and 3 have at most 223 − 186 = 37 and 70 − 67 = 3 noncases in the entire cohort. They can account for at most 40 of the 102 never-smokers without an event. That leaves at least 62 event-free people in class 1. At least 160 − 37 = 123 people in class 2 and 51 − 3 = 48 in class 3 must have events, or 171 in all.
2. In the ordinary Cox model, each class 1 person still at risk has weight 1. Even allowing for rounding and keeping **all** members of the other two classes at risk, their joint weight cannot exceed 160 × 0.035 + 51 × 0.105 = 10.955.
3. At each event, the maximum fraction of the risk-set weight in those two classes is therefore 10.955 / (62 + 10.955). Across 260 events this gives at most 39.042. At an unpenalized fit the sum of the two class score equations requires the observed and weighted counts to agree. Their difference is greater than 131 events, regardless of event order.

This follows by differentiating the log [Cox partial likelihood](https://support.sas.com/documentation/onlinedoc/stat/131/phreg.pdf#page=83) in the direction that increases both nonreference log hazard ratios equally. Each failure contributes its nonreference indicator minus the corresponding fraction of the risk-set weight. The bound holds without ties and for Breslow or Efron ties. Efron's fractional subtraction affects tied failures only, leaving the 62 event-free participants in the denominator.

## Could a change of reference explain it?

There are 90 ways to allocate the 260 never-smoker cases across the three groups within the reconstructed full-cohort totals. The script checks every allocation under all six permutations of the three printed weights. For each nonempty proper subset of classes, it gives the subset all its starting members at the upper rounding limit, while retaining only noncases in the other classes at the lower limit. This favors compatibility.

With class 1 as reference, **none of the 90** pass these necessary conditions, even if the hazard ratios for classes 2 and 3 are interchanged. Assigning the weights 0.03, 0.10 and 1 to classes 1, 2 and 3 respectively allows all 90 to pass. Both findings hold under either ordering of the first two never-smoker totals. This makes the reference category worth checking. Passing these bounds does not establish a fit, or show which coding the investigators used.

## Alternative explanations and limits

- Table 1 lists 160, 151 and 51 never-smokers. Adding never, former and current smokers gives 223, 191 and 70, reversing the first two column totals relative to the headers. Using Table 1's never-smoker counts alone still gives at least 62 event-free in class 1 and at least 162 cases in the other two classes. The upper bound becomes 38.084. Swapping the actual reference category or refitting the clusters in the subgroup would be a different change and could defeat this check.
- The argument assumes fixed class membership, the same endpoint and participants across the linked analyses, time since enrollment, no delayed entry, noncases at risk through the last failure, and an unweighted, unstratified Cox fit with just the two class indicators. Under S4's ordering at most five reference noncases could remain at risk throughout for the bound to permit a fit. At least 57 of the 62 would need to leave or be absent for some of the event times. That is necessary, not sufficient, if only risk-set membership changes.
- This check does not cover adjusted models, a reversed outcome, a different analysis population, recurrent events or different time scales. The fitted model formula, factor reference, class-by-smoking event counts and aggregate risk sets would clarify which assumption fails.
- Separately, [Supplementary Table S3](https://pmc-oa-opendata.s3.amazonaws.com/PMC12683744.1/aair-17-726-s003.xls) cell D5 prints 1.004 in the age p-value column. A probability cannot exceed 1. The intended entry is unknown.

Run `python3 research/replications/tyg/check.py` from the repository root. The [calculation](check.py) uses exact fractions for the rounding checks and bounds. Sources were checked on 28 December 2026. No participant-level records were used.
