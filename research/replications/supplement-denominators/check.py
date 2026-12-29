"""Recompute aggregate fractions in three clinical supplements."""
from hashlib import sha256
from math import erfc, hypot, sqrt
from pathlib import Path
import re
import sys

# Shim S1, Kim S3, S5 and S6, Shin Supplementary Table 3.
digests = [
    "c1d2d36f8b327f7439fd2edde1f369449b72c2d55a217a14e540c46f63102117",
    "214feb6244873550fc7b1522e96befb584a702d2fe4bfc455daebac5ee6de1dd",
    "a47f147956f5a3dbd1ef4cc3ee266cab12e8b4dbb8e4748e91c6e2a21f75adac",
    "d0ffc8b77d577617270043cc60e7cf2f632484179b62f9a018d38936664c5b1b",
    "31392f801a8b737a95fdda2953898385d1448f68fde985bffe4cf49af7cc1de8",
]
tests = [
    ("Participants", 1656, [(269, 16.2), (1155, 70.0), (232, 13.8)]),
    ("Tests", 3402, [(700, 21.0), (1924, 56.6), (778, 22.4)]),
]
matched = [(276, 69), (328, 82), (97, 24), (140, 35)]
age3 = [49, 103, 36, 66, 162, 39, 131, 148, 43]
other3 = [22, 96, 14, 39, 69, 23, 61, 61, 106]
other1 = [22, 96, 14, 39, 69, 23, 61, 106, 25]
counts = {4: (8161.7, 2558.2, 6111.7, 12225.6), 9: (8845.2, 3497.8, 7392.6, 12086.3)}


def yates(a, b, c, d):
    n = a+b+c+d
    delta = max(abs(a*d-b*c) - n/2, 0)
    return erfc(delta*sqrt(n/(2*(a+b)*(c+d)*(a+c)*(b+d))))


def verify(paths):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "supplements/content"))
    from static_cells import legacy
    sheets = []
    for path, digest in zip(paths, digests, strict=True):
        raw = Path(path).read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError("Check workbook order and version")
        sheets.append(legacy(raw)[1])
    shim, kim, visits, diagnoses, shin = sheets
    assert "44" in shim[2, 3] and shim[10, 3].strip().startswith("29 ")
    assert shim[11, 3].strip() == "15 (34.19%)"
    assert shim[23, 4] == "66.3 ± 81.0" and shim[23, 9] == "74.9 ± 79.0"
    assert "mean ± standard deviation" in shim[50, 1]
    for col, values in counts.items():
        assert tuple(float(x) for row in (20, 24)
                     for x in shim[row, col].replace(",", "").split("±")) == values
    assert all(f"n = {n}" in shim[2, c] for c, n in zip((3, 4, 6, 7), (44, 104, 95, 79)))
    assert [int(shim[13, c].split()[0]) for c in (3, 4, 6, 7)] == [3, 26, 11, 25]
    assert [float(shim[13, c]) for c in (5, 8)] == [.02, .002]
    assert [visits[5, c] for c in range(2, 11)] == age3
    assert [diagnoses[7, c] for c in range(2, 11)] == other1
    assert kim[4, 4].strip() == "2,242 (66.0)"
    for col, (_, total, pairs) in enumerate(tests, 3):
        assert f"{total:,}" in kim[2, col]
        for row, pair in enumerate(pairs, 6):
            assert tuple(map(float, re.findall(r"[\d.]+", kim[row, col].replace(",", "")))) == pair
    for row, pair in enumerate(matched, 4):
        assert (shin[row, 2], shin[row, 5]) == pair and (shin[row, 4], shin[row, 7]) == (512, 128)
    assert shin[6, 3] == shin[6, 6] == 18.75


def main():
    if len(sys.argv) > 1:
        verify(sys.argv[1:])
    print(f"Shim current smokers: {15/(29+15):.2%} vs 34.19%")
    print("Shim maximum sample SD on [0,100]", 50*sqrt(2), "vs 81.0 and 79.0")
    for col, (w, sw, m, s) in counts.items():
        print("Shim column", col, "WBC RMS upper", hypot(w+.05, sw+.05),
              "neutrophil RMS lower", hypot(m-.05, (s-.05)/sqrt(2)))
    print("Shim rhinitis P, IgE and atopy", yates(3, 41, 26, 78), yates(11, 84, 25, 54))
    print("Kim Other counts above column size",
          [(i, k, n) for i, (k, n) in enumerate(zip(other3, age3), 1) if k > n])
    print("Kim age groups 1 and 3, Other", other1, other3)
    print(f"Kim male, tests: {2242/3402:.3%} vs 66.0%")
    for label, total, pairs in tests:
        assert sum(k for k, _ in pairs) == total
        for k, pct in pairs:
            print(f"Kim {label}: {k}/{total} = {100*k/total:.3f}% vs {pct:.1f}%")
        digits = (1, 0) if label == "Participants" else (0, 1)
        a, b = [round(100*k/total, d) for (k, _), d in zip(pairs[:2], digits)]
        print("Mixed precision and remainder", a, b, round(100-a-b, 1))
    for controls, cases in matched:
        print(f"Shin: {controls}/512 = {controls/512:.4%} vs {cases}/128 = {cases/128:.4%}, "
              f"difference from four times cases {controls-4*cases}")


if __name__ == "__main__":
    main()
