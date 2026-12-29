"""Check Tables 3 and 5 and S5 Table in Bloom et al. (2020)."""
from hashlib import sha256
from math import erfc, log, sqrt
from pathlib import Path
from statistics import NormalDist
import sys

# Table 3 group sizes and Table 5 interval limits
reference = 85460
intervals = [
    ("ICS inhaler dose", 6182, .98, 1.00),
    ("ICS mean daily", 26603, .76, .79),
    ("LABA", 4078, .82, .85),
    ("Other add-on", 3018, .85, .87),
]
# S5 rows 3-9, columns C and D
escalation = [
    ("None", 85460, 14272, 16.7),
    ("ICS mean daily", 26603, 4326, 16.3),
    ("ICS inhaler dose", 6182, 1760, 29.5),
    ("LABA", 4078, 464, 11.0),
    ("LTRA", 1751, 375, 20.5),
    ("Theophylline", 605, 375, 59.8),
    ("LAMA", 663, 157, 23.2),
]


def verify_workbook(path):
    blob = Path(path).read_bytes()
    if sha256(blob).hexdigest() != "444422742c8858af7ccb15eae7e18728f62be9b7b57121ee9e68b1828c4f0b42":
        raise ValueError("S5 Table differs from the checked version")
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "supplements/content"))
    from static_cells import modern
    cells = modern(blob)[1]
    for row, (_, n, events, pct) in enumerate(escalation, 3):
        assert cells[row, 3] == n
        assert cells[row, 4].strip() == f"{events:,} ({pct:.1f}%)"


def main():
    if len(sys.argv) == 2:
        verify_workbook(sys.argv[1])
    z = NormalDist().inv_cdf(.975)
    assert reference + sum(r[1] for r in intervals) == 125341
    for group, n, lo, hi in intervals:
        floor = 2 * sqrt(1/n + 1/reference)
        ceiling = log((hi+.005)/(lo-.005))/(2*z)
        print(f"{group}: minimum SE {floor:.6f}, maximum from CI {ceiling:.6f}, "
              f"compatible with bound {floor <= ceiling}")
        if group == "ICS inhaler dose":
            p_max = erfc(abs(log(.995))/(ceiling*sqrt(2)))
            print(f"Two-sided Wald P at most {p_max:.6f} vs 0.594")
    print(f"Table 5 other add-on: {832/3018:.2%}")
    for group, n, events, printed in escalation:
        raw = 100*events/n
        print(f"S5 {group}: {raw:.3f}% vs {printed:.1f}%, "
              f"compatible with rounding {abs(raw-printed) <= .05}")


if __name__ == "__main__":
    main()
