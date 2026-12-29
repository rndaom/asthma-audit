"""Check changes in Table 1 of Thangavel et al. using published aggregate values."""
from fractions import Fraction
from hashlib import sha256
from math import ceil, floor, sqrt
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

# Baseline, second visit and change, in Table 1 order.
rows = [
    ("ACT", "18.77±1.58", "23.26±1.313", "4.49±0.27"),
    ("FENO", "41.8±33.26", "20.26±14.57", "−21.54±18.69"),
    ("FEV1", "84.5±14.44", "93.5±11.67", "9±2.77"),
    ("FVC", "91±16.435", "96.8±10.997", "5.804±13.394"),
    ("FEF25-75", "75.82±20.39", "85.05±13.413", "9.232±22.327"),
]


def verify(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != "18e0e5d8e07aadec5463420c222732ba30b69387fcc243ec3c3836ecdfb245a7":
        raise ValueError("Expected PMC12296371 version 1 XML")
    table = ET.fromstring(raw).find(".//table-wrap")
    cells = [tuple("".join(c.itertext()).strip() for c in row)[:4] for row in table.findall(".//tr")]
    for row in rows:
        assert row in cells, row


def correlation(a, b, s):
    return (a*a+b*b-s*s)/(2*a*b)


def half_unit(value):
    return 0.5 * 10**-len(value.partition(".")[2])


def main():
    if len(sys.argv) > 1:
        verify(sys.argv[1])
    for name, first, second, change in rows:
        digits = [x.split("±")[1] for x in (first, second, change)]
        a, b, s = map(float, digits)
        u, v, w = map(half_unit, digits)
        print(name, "implied r", round(correlation(a, b, s), 9))
        if name in ("ACT", "FENO", "FEV1"):
            # Over these rounding intervals r increases with a and decreases with b and s.
            assert (a-u)**2 > (b+v)**2 + (s+w)**2
            print("minimum r", correlation(a-u, b+v, s+w))
            mean = change.split("±")[0].replace("−", "-")
            min_delta = abs(float(mean)) - half_unit(mean)
            print("conservative |t| lower bound, 56 pairs", sqrt(56)*min_delta/(a+u+b+v))
    print("ACT SD lower bound", sqrt(.485*.515))
    common = set(range(2, 57))
    for cents in (1877, 2326, 449):
        possible = set()
        for n in range(2, 57):
            lo = cents*n // 100
            totals = [k for k in (lo, lo+1) if 2*abs(100*k-cents*n) <= n]
            if totals:
                possible.add(n)
            if n == 56:
                print(cents/100, "possible totals for 56", totals)
        common &= possible
    print("Common sample sizes compatible with all three ACT means", sorted(common))
    for n in sorted(common):
        total = round(Fraction(2326*n, 100))
        lower, upper = [Fraction(total**2, n) + (n-1)*Fraction(x, 10000)**2
                        for x in (13125, 13135)]
        print("Visit 2, n", n, "integer sums of squares",
              list(range(ceil(lower), floor(upper)+1)))


if __name__ == "__main__":
    main()
