"""Compare Appendix S1 with Figure 2 and the loss strata of Tables 3 and 5."""
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import median
import sys

# Sheet1 rows 7–19, columns N, R, S. Last column is Figure 2 risk in percent,
# matched by study name (the figure orders the pathogen groups differently).
studies = [
    (122, 0, 122, 4),
    (351, .45014245, 193, 7),
    (19, .42105263, 10, 10),
    (44, .22727273, 34, 26),
    (190, .56315789, 68, 13),
    (62, .43548387, 62, 19),
    (60, .26666667, 36, 3),
    (44, .59090909, 18, 0),
    (87, .42528736, 50, 0),
    (108, .54629630, 49, 6),
    (55, .30909091, 38, 3),
    (20, 0, 20, 50),
    (27, .18518519, 22, 59),
]


# Column P in the same row order, in months.
ages = [12, 12, 12, 10, 30, 17, 30, 2, 48, 96, 77, 38, 25]


def verify_workbook(path):
    blob = Path(path).read_bytes()
    if sha256(blob).hexdigest() != "b2324ddd837a1e628b867e436bc557a4b42c6c0419b500da52f422a555e70af5":
        raise ValueError("Appendix S1 differs from the checked version")
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "supplements/content"))
    from static_cells import modern
    cells = modern(blob)[1]
    for row, (cases, loss, examined, _) in enumerate(studies, 7):
        assert cells[row, 16] == ages[row-7]
        assert (cases, loss, examined) == tuple(cells[row, col] for col in (14, 18, 19))


def event_counts():
    # Inclusive half-unit rounding limits for proportions shown to .01.
    possible = [[k for k in range(n+1) if abs(200*k - 2*p*n) <= n] for _, _, n, p in studies]
    events, = [v for v in product(*possible) if sum(v) == 77]
    return events


def main():
    if len(sys.argv) == 2:
        verify_workbook(sys.argv[1])
    print(f"Median loss: {median(s[1] for s in studies):.4%}")
    for row, (cases, loss, n, percent) in enumerate(studies, 7):
        lost = round(cases * loss)
        assert abs(lost / cases - loss) <= 5e-9
        if cases - lost != n:
            print(f"Row {row}: {cases} cases less {lost} lost less {n} examined = {cases-lost-n}")
    examined = [s[2] for s in studies]
    low = [i for i, s in enumerate(studies) if s[1] < .25]
    assert sum(examined) == 722
    groups = [g for g in combinations(range(13), 5) if sum(examined[i] for i in g) == 234]
    print(f"Five-study groups with 234 examined: {len(groups)}")
    events = event_counts()
    print("Figure 2 counts in appendix order:", events)
    print("Appendix below 25%:", [i+7 for i in low], sum(examined[i] for i in low),
          "examined,", sum(events[i] for i in low), "events")
    for group in groups:
        if sum(events[i] for i in group) == 38:
            print("Table 5 match (5 studies, 234 examined, 38 events):", [i+7 for i in group])


if __name__ == "__main__":
    main()
