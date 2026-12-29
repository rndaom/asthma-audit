"""Check subgroup sums of squares in Lai et al., Tables 1, 2, S2 and S4."""
from hashlib import sha256
from math import exp, sqrt
from pathlib import Path
import sys

# S4 B, C, E and F, rows 4–6. Counts and age mean and SD in years.
groups = [
    (655, 213, 39.7, 12.9, 37.7, 11.5),
    (151, 39, 46.1, 4.0, 44.3, 14.4),
    (77, 18, 39.2, 11.2, 39.3, 11.3),
]


def verify_workbooks(paths):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "supplements/content"))
    from static_cells import legacy
    hashes = ["a83a971409b74e04e537ec1f774a6faafed52af05168558ccb2efd5391a7a034",
              "fe8c82c3c558fde729059528192fb8e317736cf0378a916fd1065aa2ceb32b48"]
    sheets = []
    for path, digest in zip(paths, hashes, strict=True):
        raw = Path(path).read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError("Expected the checked S2 and S4 files in that order")
        sheets.append(legacy(raw)[1])
    s2, s4 = sheets
    assert s2[3, 4] == 68 and s2[4, 4].strip() == "32 (49.2)"
    for row, values in enumerate(groups, 4):
        counts = [int(s4[row, c].split()[0]) for c in (2, 3)]
        ages = [float(x) for c in (5, 6) for x in s4[row, c].split("±")]
        assert tuple(counts + ages) == values


def compare(rows):
    totals = [sum(col) for col in zip(*rows)]
    grand = sum(totals)
    chi2 = 0
    for row in rows:
        for value, total in zip(row, totals):
            expected = sum(row)*total/grand
            chi2 += (value-expected)**2/expected
    return exp(-chi2/2)  # Both tables have two degrees of freedom.


def main():
    if len(sys.argv) > 1:
        verify_workbooks(sys.argv[1:])
    assert [522+133, 91+60, 62+15] == [r[0] for r in groups]
    total = sum(r[0] for r in groups)
    assert total == 883 and sum(r[1] for r in groups) == 270
    print(f"S2: {32/68:.2%} female vs 49.2%; {29/(68-32):.2%} of males aged 20–49")
    for rows in ([[939, 883], [269, 270], [32, 36]], [[r[0] for r in groups], [r[1] for r in groups]]):
        others = [a-b for a, b in zip(rows[0], rows[1])]
        print(f"Pearson P with overlap {compare(rows):.6f}, disjoint {compare([others]+rows[1:]):.6f}")
    n, k, _, sd, _, sub_sd = groups[1]
    lower = (k-1)*(sub_sd-.05)**2
    upper = (n-1)*(sd+.05)**2
    print(f"Former smokers: subset SS >= {lower:.3f}, full SS <= {upper:.3f}, "
          f"minimum full SD {sqrt(lower/(n-1)):.3f}")
    mean = sum(r[0]*r[2] for r in groups)/total
    for candidate in [sd, 14.0]:
        pooled = sum((count-1)*(candidate if i == 1 else spread)**2 + count*(age-mean)**2
                     for i, (count, _, age, spread, _, _) in enumerate(groups))
        print(f"Former SD {candidate}: male mean {mean:.4f}, SD {sqrt(pooled/(total-1)):.4f}")


if __name__ == "__main__":
    main()
