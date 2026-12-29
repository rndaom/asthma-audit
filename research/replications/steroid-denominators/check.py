"""Compare printed medication fractions against the denominators in two Table 1s."""
from hashlib import sha256
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

# XML row, visit n, displayed fraction and percent in tenths.
somosa = [
    (4, 121, 41, 41, 331), (5, 121, 41, 41, 322), (6, 113, 31, 39, 306),
    (8, 70, 34, 34, 486), (9, 70, 34, 34, 471), (10, 60, 25, 29, 400),
    (13, 120, 38, 38, 317), (14, 120, 38, 38, 300), (15, 120, 29, 38, 300),
    (17, 49, 26, 26, 531), (18, 49, 26, 26, 510), (19, 49, 24, 26, 510),
]
ubiopred = [
    (20, 28, "32.9"), (22, 24, "28.2"), (23, 12, "15"), (25, 40, "50"),
    (26, 16, "20"), (27, 64, "80"), (28, 10, "12.5"), (29, 26, "32.5"),
    (30, 23, "28.8"), (31, 51, "63.8"), (32, 28, "35"), (33, 48, "60"),
]


def table(path, digest):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Check the version and order of the XML files")
    rows = ET.fromstring(raw).find(".//table-wrap").findall(".//tr")
    return {i: ["".join(c.itertext()).strip() for c in row] for i, row in enumerate(rows, 1)}


def verify(first, second):
    a = table(first, "c77c1bcf41a07d882c34521a4360765b59989344a9326479b2ca4ac27ac90ee4")
    b = table(second, "9d77b2cebd7ffe54a7962a40a4c6cd392bad52cfe9f99b0720c35a5ebc8e221a")
    for i, n, x, y, p in somosa:
        assert int(a[i][1]) == n and a[i][6] == f"{x}/{y} ({p/10:.1f}%)"
    assert b[3][-2:] == ["225", "80"] and b[20][-2] == "85/225 (37.8%)"
    for i, x, p in ubiopred:
        assert b[i][-1] == f"{x}/80 ({p}%)"


def fits(x, n, p, scale=10):
    # Include exact half-unit ties at either edge.
    return 2*abs(100*scale*x - p*n) <= n


def main():
    if len(sys.argv) > 1:
        verify(*sys.argv[1:])
    for i, n, x, y, p in somosa:
        counts = [k for k in range(n+1) if fits(k, n, p)]
        smaller = [d for d in range(x, n+1) if fits(x, d, p)]
        print("SoMOSA", i, "printed", p/10, "fraction %", round(100*x/y, 2),
              "first count / n %", round(100*x/n, 2), "counts at n", counts,
              "denominators up to n", smaller, "second count / n fits", fits(y, n, p))
    for index in (2, 5):
        n = somosa[index-2][1]
        p = somosa[index][-1]
        print("Early week 52 using baseline n", n, "possible counts",
              [k for k in range(n+1) if fits(k, n, p)])
    for visit in range(3):
        for start in (0, 6):
            pair = somosa[start+visit:start+visit+4:3]
            print("Visit", visit+1, "rows", [r[0] for r in pair],
                  "totals (n, first, second)", [sum(r[c] for r in pair) for c in (1, 2, 3)])
    early = [somosa[2], somosa[5]]
    late = [somosa[8], somosa[11]]
    ceiling = sum((2*p+1)*n // 2000 for _, n, _, _, p in early)
    implied = [k for _, n, _, _, p in late for k in range(n+1) if fits(k, n, p)]
    print("Week 52 early upper bound", ceiling, "AcEx implied counts", implied, sum(implied))
    for i, x, text in ubiopred:
        scale = 10 if "." in text else 1
        p = int(text.replace(".", ""))
        denoms = [d for d in range(x, 306) if fits(x, d, p, scale)]
        print("U-BIOPRED", i, x, "/ 80 =", 100*x/80, "printed", text, "possible n", denoms)


if __name__ == "__main__":
    main()
