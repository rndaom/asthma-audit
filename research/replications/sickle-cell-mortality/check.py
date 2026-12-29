"""Necessary precision bounds for the mortality contrasts in PMID 23149803."""

from math import ceil, erfc, exp, log, sqrt
from statistics import NormalDist

Z = NormalDist().inv_cdf(0.975)
DEATHS = 11


def rounding_box(printed):
    half_step = 0.5 * 10 ** -len(printed.split(".")[1])
    return float(printed) - half_step, float(printed) + half_step


def bounds(hr, lower, upper):
    h_min, h_max = rounding_box(hr)
    l_min, l_max = rounding_box(lower)
    u_min, u_max = rounding_box(upper)
    # Before requiring log symmetry, take the widest possible interval.
    width = log(u_max / l_min)
    required = (4 * Z / width) ** 2
    # For U/L = (U/H)^2 = (H/L)^2, both ratios constrain the width.
    assert h_min * h_min <= l_max * u_max and h_max * h_max >= l_min * u_min
    centered_width = min(width, 2 * log(u_max / h_min), 2 * log(h_max / l_min))
    max_z = max(abs(log(h_min)), abs(log(h_max))) * sqrt(DEATHS) / 2
    return required, (4 * Z / centered_width) ** 2, erfc(max_z / sqrt(2))


def main():
    print("Contrast | minimum 4I from width | with center | minimum two-sided P")
    rows = [
        ("Smoking, adjusted", "2.7", "1.3", "5.5"),
        ("Current asthma, adjusted", "11.2", "2.5", "50.6"),
        ("Smokers, Table 2", "5.47", "1.59", "18.82"),
        ("Current asthma, Table 2", "5.72", "1.5", "21.4"),
    ]
    for label, hr, lower, upper in rows:
        width, centered, p = bounds(hr, lower, upper)
        print(f"{label} | {width:.4f} | {centered:.4f} | {p:.8f}")
    width, centered, p = bounds(*rows[0][1:])
    print("Minimum deaths for adjusted smoking", ceil(width), ceil(centered))
    print("Minimum SE with 11 deaths", 2 / sqrt(DEATHS))
    print("Maximum SE from smoking limits", 2 / sqrt(width))
    assert ceil(width) == 28 and ceil(centered) == 29 and p > 0.093
    assert all(bounds(*row[1:])[1] < DEATHS for row in rows[1:])

    # Table 2, assuming the same binary status throughout follow-up.
    for row, exposed_deaths in zip(rows[2:], (4, 3)):
        se_min = sqrt(1 / exposed_deaths + 1 / (DEATHS - exposed_deaths))
        min_upper = rounding_box(row[1])[0] * exp(Z * se_min)
        print(f"{row[0]} | SE at least {se_min:.6f} | upper limit at least {min_upper:.5f}")
        assert (min_upper > rounding_box(row[3])[1]) == (exposed_deaths == 3)


if __name__ == "__main__":
    main()
