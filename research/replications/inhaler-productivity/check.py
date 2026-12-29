"""Reconcile the productive-day rows of Tables 5 and 6 with Additional file 1."""
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys

# Country, workbook column, Table 5 days, Table 6 thousands and millions,
# Table 6 days attributed to poor technique (thousands), daily euros.
rows = [
    ("Spain", 2, 9895128, "9714.9", "602.7", "1499.4", "62.037515770999995"),
    ("Sweden", 3, 5736196, "5736.2", "1178.8", "945.4", "205.49924607097819"),
    ("UK", 4, 14712035, "14712.0", "2489.6", "2302.2", "169.21772155322202"),
]


# First sheet rows 6–12, 60, 62, 65, 66 and 72 in order.
inputs = [
    (37860506, .035164, .334, .02754, .337, .346, .373, 12, 24, .435, .345, .47),
    (7772932, .08, .5, .07, .397, .7465, .1512, 4, 24, .435, .345, .47),
    (50909098, .061, .355, .018, .355, .311, .252, 17, 24, .435, .345, .47),
]


def verify_workbook(path):
    blob = Path(path).read_bytes()
    if sha256(blob).hexdigest() != "e50881dd9e06785acfb87dac43118cfd0186a78064039b4ca751655dd8ed5f53":
        raise ValueError("Additional file 1 differs from the checked version")
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "supplements/content"))
    from static_cells import modern
    cells = modern(blob)[1]
    for country, col, *_, rate in rows:
        assert cells[4, col].strip() == country
        assert tuple(cells[r, col] for r in (*range(6, 13), 60, 62, 65, 66, 72)) == inputs[col-2]
        assert cells[61, col] == cells[63, col] == float(rate)


def reconstruct(country, values):
    adults, pa, fa, pc, fc, bf, fs, da, dc, pb, ps, risk = values
    weight = (bf*pb + fs*ps)/(bf+fs)
    factor = (1 + weight*risk)/(1 + pb*risk)
    eligible = adults*(bf+fs)
    base = eligible*(pa*fa*da + pc*fc*dc)
    print(f"  Base {base:.2f}, factor {factor:.8f}, scaled {base*factor:.2f}")
    if country == "Spain":
        a, c = eligible*.0352*fa, eligible*.0275*fc
        rounded = round(a)*da + round(c)*dc
        print(f"  Alternative: {a:.2f} and {c:.2f} people, {rounded} days with rounded groups, "
              f"{rounded*factor:.2f} scaled, {(a*da+c*dc)*factor:.2f} scaled before rounding")


def main():
    if len(sys.argv) == 2:
        verify_workbook(sys.argv[1])
    million = D(10)**6
    for country, col, days, thousands, cost, attributed, rate in rows:
        total = D(thousands) * 1000
        gap = days - total
        price = D(rate)
        t5 = days * price / million
        t6 = total * price / million
        # Half a unit in the last displayed place for each input.
        same_days = abs(gap) <= D("50.5")
        same_cost = abs(t6 - D(cost)) <= D(".05") + 50 * price / million
        print(f"{country}: gap {gap:.0f} days, compatible {same_days}, "
              f"costs (million euros) {t5:.6f} vs {t6:.6f}, Table 6 cost compatible {same_cost}")
        if not same_days:
            fraction = D(attributed) / D(thousands)
            print(f"Change at fixed share {fraction:.6%}: {(t5-t6)*fraction:.6f} million euros")
        if not same_cost:
            print(f"Table 5 days at cent precision: {days * price.quantize(D('.01'))/million:.6f} million euros")
        reconstruct(country, inputs[col-2])


if __name__ == "__main__":
    main()
