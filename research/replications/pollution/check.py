"""Bounds based on Tables 1, 2 and 4 of PMID 40145001, using aggregate summaries."""
from math import exp, log, sqrt
from statistics import NormalDist

EXPOSURE = (338, 611, 351)
N = sum(EXPOSURE)
# Event count, then each nonreference category's OR, CI limits, beta and SE.
DATA = {
    "Asthma": (208, (1.85, 1.30, 2.63, .62, .14), (2.40, 1.70, 3.45, .88, .16)),
    "COPD": (78, (2.10, 1.45, 3.04, .74, .17), (3.20, 2.10, 4.85, 1.16, .22)),
    "Chronic bronchitis": (169, (1.75, 1.20, 2.55, .65, .15), (2.60, 1.80, 3.85, .95, .18))
}
H = .005
Z = NormalDist().inv_cdf(.975)


def information_cap(cases, size):
    # Maximum when fitted risks are equal. Allow any subset of the reported cases.
    count = min(cases, size / 2)
    return count * (1 - count / size)


def odds_checks():
    outside = []
    for outcome, (cases, moderate, high) in DATA.items():
        joint_floor = (1 + sqrt(2)) / sqrt(information_cap(cases, N))
        ci_high = []
        print(outcome)
        for j, (point, low, up, beta, se) in enumerate((moderate, high), 1):
            size = EXPOSURE[0] + EXPOSURE[j]
            floor = 2 / sqrt(information_cap(cases, size))
            small = log((up - H) / (low + H)) / (2 * Z)
            large = log((up + H) / (low - H)) / (2 * Z)
            ci_high.append(large)
            print(f"  {j}: SE {se:.2f}, pair floor {floor:.6f}, Wald interval needs {small:.6f}–{large:.6f}")
            if se + H < floor:
                outside.append((outcome, j))
            assert small > se + H or large < se - H
            if exp(beta - H) > point + H or exp(beta + H) < point - H:
                print(f"  {j}: exp(beta) {exp(beta-H):.4f}–{exp(beta+H):.4f}, OR {point}")
        print(f"  pair maximum must reach {joint_floor:.6f}")
        assert max(moderate[-1], high[-1]) + H < joint_floor
        assert max(ci_high) < joint_floor
    assert len(outside) == 5 and ("Chronic bronchitis", 2) not in outside


def lung_checks():
    # Column maxima by exposure among the three smoking strata in Table 4.
    smoking = ((2.55, 2.38, 2.08), (2.62, 2.42, 2.12), (2.65, 2.50, 2.18))
    maxima = [max(column) + H for column in zip(*smoking)]
    total = sum(n * value for n, value in zip(EXPOSURE, maxima))
    mu_min, sd_max = 2.90 - H, .68 + H
    print(f"FEV1 upper bound {total/N:.4f} L. Table 1 lower bound {mu_min:.3f} L.")
    assert 2.10 - H > max(2.05, 2.00) + H
    # Omitting first from high exposure maximizes the retained mean bound.
    # Stop before any other category would be needed. Use larger population SS.
    for missing in range(1, EXPOSURE[2] + 1):
        kept = N - missing
        max_kept = (total - missing * min(maxima)) / kept
        gap = max(0, mu_min - max_kept)
        between = kept * N / missing * gap**2
        if between <= N * sd_max**2:
            print(f"First omission count not excluded by the between-group bound: {missing}")
            return missing
    raise AssertionError("Extend the search to the next category")


if __name__ == '__main__':
    odds_checks()
    assert lung_checks() == 284
