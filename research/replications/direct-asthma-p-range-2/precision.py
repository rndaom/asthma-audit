"""Necessary precision checks for a conventional binary-exposure Cox model."""

import argparse
import csv
import math
from pathlib import Path
from statistics import NormalDist

Z = NormalDist().inv_cdf(.975)


# PMC13646851, Table 2 incident cases by year and total, Table 5 at-risk
# group, percentage of cohort, crude and adjusted hazard ratio and limits.
ROWS = [
    ("Asthma", (16, 7, 6, 3, 2), 34, 541, 78.3, (3.80, 1.30, 11.09), (3.76, 1.15, 11.51)),
    ("Allergic asthma", (6, 9, 2, 0, 2), 19, 620, 89.7, (1.31, .33, 5.31), (2.14, .55, 8.31)),
    ("Atopic dermatitis", (16, 3, 3, 0, 0), 22, 547, 79.1, (.41, .14, 1.23), (.17, .03, 1.10)),
    ("Aeroallergen sensitization", (6, 9, 7, 6, 6), 34, 658, 95.9, (1.08, .50, 2.32), (1.28, .55, 3.00)),
    ("Food allergy", (2, 3, 2, 3, 0), 10, 652, 94.4, (.66, .18, 2.47), (.65, .14, 3.09)),
    ("Atopy", (20, 10, 8, 7, 4), 49, 508, 73.5, (1.21, .76, 1.91), (1.16, .71, 1.90)),
]


def bounds(d, hr, lo, hi, half_hr=.005, half_lo=.005, half_hi=.005):
    """Allow rounding in whichever direction makes each comparison easiest."""
    if not (d > 0 and 0 < lo - half_lo < hr - half_hr < hr + half_hr < hi + half_hi):
        raise ValueError("Require positive events and ordered positive hazard ratio limits")
    low = lo - half_lo
    high = hi + half_hi
    maximum_se = math.log(high/low)/(2*Z)
    minimum_se = 2/math.sqrt(d)
    left = math.log((hr+half_hr)/low)
    right = math.log(high/(hr-half_hr))
    center_low = math.sqrt(low*(hi-half_hi))
    center_high = math.sqrt((lo+half_lo)*high)
    return dict(min_log_se=minimum_se, max_log_se_from_width=maximum_se,
                min_events_by_width=math.ceil(4/maximum_se**2),
                below_width_bound=maximum_se < minimum_se,
                required_log_distance=Z*minimum_se,
                max_log_distance_left=left, max_log_distance_right=right,
                twice_loglik_drop_ceiling_left=d*left**2/4,
                twice_loglik_drop_ceiling_right=d*right**2/4,
                too_close_left=left < Z*minimum_se, too_close_right=right < Z*minimum_se,
                center_low=center_low, center_high=center_high,
                log_symmetric_center_possible=(hr-half_hr <= center_high and hr+half_hr >= center_low))


def checks():
    for row, (label, years, d, risk, percent, crude, adjusted) in enumerate(ROWS, 4):
        assert sum(years) == d
        for kind, (hr, lo, hi) in (("crude", crude), ("adjusted", adjusted)):
            yield dict(outcome=label, xml_row_in_both_tables=row, cohort=691, at_risk=risk,
                       printed_pct=percent, calculated_pct=100*risk/691,
                       annual_counts="|".join(map(str, years)), events=d, comparison=kind,
                       hazard_ratio=hr, lower=lo, upper=hi, **bounds(d, hr, lo, hi))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    rows = list(checks())
    with (out / "precision.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: format(v, ".10g") if isinstance(v, float) else v for k, v in row.items()})


if __name__ == "__main__":
    main()
