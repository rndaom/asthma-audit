"""Pool country means and sample SDs from Additional file 1, rows 5 and 7-11."""
from hashlib import sha256
from itertools import combinations
from math import sqrt
from pathlib import Path
import re
import sys

# Germany, Peru, Poland, Ukraine, United States, total.
sizes = [32, 123, 116, 55, 71, 347]
women = [21, 77, 34, 34, 38, 204]
# Row, decimals in means, means, SDs (one more decimal place).
summary = [
    (5, 1, [46.9, 37.8, 47.4, 46.9, 34.8, 41.3], [13.15, 18.98, 13.46, 14.27, 16.37, 17.06]),
    (7, 0, [2248, 2037, 2204, 2077, 2255, 2139], [647.7, 612.3, 667.1, 641.1, 571.0, 626.2]),
    (8, 1, [65.3, 67.4, 66.1, 63.4, 66.4, 66.1], [10.96, 12.42, 13.21, 13.25, 12.01, 12.50]),
    (9, 1, [25.3, 27.7, 25.2, 26.3, 34.0, 28.1], [11.32, 13.89, 13.33, 10.37, 22.79, 15.67]),
    (10, 1, [542.3, 551.7, 537.1, 540.0, 749.5, 587.2], [263.72, 298.05, 293.84, 263.89, 502.73, 350.84]),
    (11, 0, [2423, 2063, 2338, 2141, 2392, 2229], [659.2, 605.6, 670.8, 630.8, 587.6, 637.9]),
]


def verify_workbook(path):
    blob = Path(path).read_bytes()
    if sha256(blob).hexdigest() != "d42f356a5202c8729d6956f4c42e29332fe15f643d6cbb256b76c90d61d8c889":
        raise ValueError("Additional file 1 differs from the checked version")
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "supplements/content"))
    from static_cells import modern
    cells = modern(blob)[1]
    for i, col in enumerate(range(2, 8)):
        assert int(re.search(r'\d+', cells[4, col])[0]) == sizes[i]
        assert int(cells[6, col].split()[0]) == women[i]
        for row, _, means, sds in summary:
            assert list(map(float, re.findall(r'[\d.]+', cells[row, col]))) == [means[i], sds[i]]
    assert cells[6, 4].strip() == "34 (52)"


def pooled_sd(ns, means, sds, shift):
    # Pairwise differences give an outer bound even when the extrema
    # of different pairs cannot all be attained simultaneously.
    total = sum(ns)
    within = sum((n-1)*(s+shift/10)**2 for n, s in zip(ns, sds))
    between = sum(ns[i]*ns[j]*max(0, abs(means[i]-means[j])+2*shift)**2
                  for i, j in combinations(range(len(ns)), 2)) / total
    return sqrt((within+between)/(total-1))


def main():
    if len(sys.argv) == 2:
        verify_workbook(sys.argv[1])
    ns = sizes[:-1]
    implied = sizes[-1] - (sum(ns)-ns[2])
    print("Country sum", sum(ns), "women", sum(women[:-1]), "implied Poland", implied)
    for poland in (sizes[2], implied):
        ns[2] = poland
        print(f"Poland {poland}, female {women[2]/poland:.2%}")
        for row, digits, means, sds in summary:
            half = .5 * 10**(-digits)
            mean = sum(n*m for n, m in zip(ns, means))/sum(ns)
            low, sd, high = [pooled_sd(ns, means, sds, h) for h in (-half, 0, half)]
            overlaps = low <= sds[-1]+half/10 and high >= sds[-1]-half/10
            print(f"Row {row}: mean {mean:.4f}, within rounding {abs(mean-means[-1]) <= 2*half}, "
                  f"SD {sd:.4f}, SD bounds [{low:.4f}, {high:.4f}], overlap {overlaps}")

    # Sensitivity only, with four fewer screening measurements in row 10.
    smaller = [32, 122, 64, 54, 71]
    _, _, means, sds = summary[4]
    mean = sum(n*m for n, m in zip(smaller, means))/sum(smaller)
    print(f"Row 10, hypothetical n={sum(smaller)}: {mean:.5f} ({pooled_sd(smaller, means, sds, 0):.5f})")


if __name__ == "__main__":
    main()
