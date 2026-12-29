"""Conditional checks on published group counts. No individual data are required."""
import argparse
import csv
import io
import math
from itertools import permutations
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent
Z = NormalDist().inv_cdf(.975)
DALCIN = "24626265"
AUTONOMY = "39525398"
FOLLOW = "34339438"

# PMID, group vs reference, events and other observations in each,
# adjusted odds ratio and lower and upper limits, as printed.
ROWS = [
    (DALCIN, "metered vs other", 59, 61, 22, 126, 1.58, 1.35, 1.85),
    (DALCIN, "income below three minimum wages", 66, 120, 15, 67, 2.67, 1.35, 1.85),
    (DALCIN, "widowed", 16, 10, 65, 177, 5.01, 1.74, 14.41),
    (DALCIN, "male", 18, 51, 63, 136, .58, .28, 1.20),
    (DALCIN, "schooling under nine years", 56, 105, 25, 82, 1.51, .79, 2.90),
    (DALCIN, "at least two comorbidities", 8, 6, 73, 181, 3.80, 1.03, 14.02),
    (AUTONOMY, "diagnosis under five years vs at least five", 17, 50, 56, 52, .44, 1.04, 1.26),
    (AUTONOMY, "regular exercise", 27, 12, 46, 90, 4.79, 1.69, 13.64),
    (AUTONOMY, "urban vs rural", 58, 43, 15, 59, 3.24, 1.40, 7.49),
    (AUTONOMY, "insurance", 55, 57, 18, 45, 4.30, 1.76, 10.51),
    (AUTONOMY, "family history", 14, 3, 58, 99, 7.47, 1.61, 34.60),
]


def pvalue(z):
    return math.erfc(abs(z) / math.sqrt(2))


def se_ceiling(lower, upper):
    return math.log((upper + .005) / (lower - .005)) / (2 * Z)


def contrasts():
    yield ("pmid contrast events exposed_other ref_events ref_other crude_or crude_low crude_high "
           "crude_wald_p adjusted_or adjusted_low adjusted_high log_se_floor log_se_ceiling "
           "max_wald_or_lr_stat min_p width_fails").split()
    for pmid, label, a, b, c, d, point, lower, upper in ROWS:
        odds = (a * d) / (b * c)
        se = math.sqrt(sum(1 / i for i in (a, b, c, d)))
        floor = 2 * math.sqrt(1 / (a + b) + 1 / (c + d))
        ceiling = se_ceiling(lower, upper)
        max_z = max(abs(math.log(point + delta)) for delta in (-.005, .005)) / floor
        yield [pmid, label, a, b, c, d, odds, odds * math.exp(-Z * se), odds * math.exp(Z * se),
               pvalue(math.log(odds) / se), point, lower, upper, floor, ceiling, max_z**2,
               pvalue(max_z), int(floor > ceiling)]


# Table 3, in device order. "Event" means at least two technique errors.
GROUP_SIZES = (120, 107, 21, 18, 2)
EVENTS = (59, 18, 1, 3, 0)
N = sum(GROUP_SIZES)
E = sum(EVENTS)


def event_upper(yx):
    # Maximize over printed rounding intervals, even allowing positive widow coefficient.
    return (-4.135 * E + .0035 * 52.75 * E - .535 * 18 + 1.615 * 16
            + .455 * yx + .415 * 56 + .985 * 66 + 1.345 * 8)


def score_test(scores):
    total = sum(n * x for n, x in zip(GROUP_SIZES, scores))
    yx = sum(e * x for e, x in zip(EVENTS, scores))
    xbar = total / N
    s = sum(n * (x - xbar)**2 for x, n in zip(scores, GROUP_SIZES))
    lower = E * math.log(E / (N - E)) + 27 / 8 * (yx - E * xbar)**2 / s
    upper = event_upper(yx)
    max_wald = .455**2 * s / 4
    return [total, yx, s, max_wald, lower, upper, upper - lower, int(max_wald >= 31.745),
            int(upper >= lower)]


def alternatives():
    yield ("metered aerolizer turbuhaler diskus pulvinal sum_x sum_event_x centered_ss max_wald "
           "score_lower score_upper slack precision_possible score_possible").split()
    for code in permutations(range(1, 6)):
        yield [*code, *score_test(code)]


def interval_at(b, wald):
    se = abs(b) / math.sqrt(wald)
    return math.exp(b), math.exp(b - Z * se), math.exp(b + Z * se), pvalue(math.sqrt(wald))


def extra_checks():
    yield ["pmid", "calculation", "value"]
    for key, b, w in (("metered", .45494, 31.75), ("widow_reverse", 1.6112, 8.93)):
        for name, value in zip(("or", "low", "high", "p"), interval_at(b, w)):
            yield [DALCIN, key + "_example_" + name, value]
    yield [DALCIN, "widow_exp_printed_b", math.exp(-1.61)]
    b_lo = max(.975, math.log(2.665))
    b_hi = min(.985, math.log(2.675))
    bounds = [interval_at(b, w) for b in (b_lo, b_hi) for w in (7.025, 7.035)]
    for col, side in ((1, "low"), (2, "high")):
        for f in (min, max):
            yield [DALCIN, "income_wald_" + side + "_" + f.__name__, f(x[col] for x in bounds)]
    yield [DALCIN, "binary_score_lower", 59 * math.log(59/61) + 22 * math.log(22/126)]
    for start, step in ((0, 1), (0, 4), (1, 4)):
        yield [DALCIN, f"binary_{start}_{start+step}_score_upper", event_upper(E*start + 59*step)]
    yield [DALCIN, "centered_ss_required", 4 * 31.745 / .455**2]
    for start in (0, 1, 2):
        v = [score_test(code) for code in permutations(range(start, start+5))]
        yield [DALCIN, f"start_{start}_both_possible", sum(x[-1] * x[-2] for x in v)]
    p = 73 / 175
    # Two-sided 95% t interval for a binary sample mean with 174 df.
    half = 1.97369144 * math.sqrt(p * (1-p) / 174)
    yield [AUTONOMY, "overall_percent", 100*p]
    yield [AUTONOMY, "t174_low_percent", 100*(p-half)]
    yield [AUTONOMY, "t174_high_percent", 100*(p+half)]
    yield [AUTONOMY, "duration_inverse_crude", 50*56/(17*52)]
    yield [AUTONOMY, "exercise_inverse_crude", 12*46/(27*90)]
    ceiling = se_ceiling(.82, 1.45)
    yield [FOLLOW, "log_se_ceiling", ceiling]
    yield [FOLLOW, "min_events_from_width", math.ceil(4 / ceiling**2)]
    yield [FOLLOW, "log_se_floor_25", 2 / math.sqrt(25)]
    yield [FOLLOW, "log_se_floor_184", 2 / math.sqrt(184)]
    for d in (24, 25):
        yield [FOLLOW, f"min_wald_p_{d}", pvalue(math.log(1.935) * math.sqrt(d) / 2)]
    for q in (.095, .10, .105):
        z = NormalDist().inv_cdf(1 - q/2)
        for ratio in (1.925, 1.93, 1.935):
            radius = Z * math.log(ratio) / z
            for sign, side in ((-1, "low"), (1, "high")):
                yield [FOLLOW, f"hr_{ratio}_p_{q}_{side}", ratio * math.exp(sign * radius)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write results to a new directory instead of checking")
    out = parser.parse_args().out
    if out:
        out.mkdir(parents=True, exist_ok=False)
    for name, generate in (("contrasts", contrasts), ("device_scores", alternatives),
                           ("checks", extra_checks)):
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator="\n")
        for row in generate():
            writer.writerow([f"{x:.8f}" if isinstance(x, float) else x for x in row])
        payload = buf.getvalue().encode("utf-8")
        path = (out or ROOT) / (name + ".csv")
        if out:
            path.write_bytes(payload)
        elif path.read_bytes() != payload:
            raise ValueError(f"Mismatch in {path.name}")
        print(path.name, len(buf.getvalue().splitlines()) - 1)


if __name__ == "__main__":
    main()
