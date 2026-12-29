"""Reproduce Zhang Figure 7 and conditional exclusions from its printed log ratios."""
import csv
from math import exp, log, sqrt
from pathlib import Path


def interval(y, se):
    return tuple(exp(y + z * se) for z in (0, -1.96, 1.96))


def fixed(values):
    weights = [1 / se**2 for _, se in values]
    total = sum(weights)
    mean = sum(w * y for w, (y, _) in zip(weights, values)) / total
    q = sum(w * (y - mean)**2 for w, (y, _) in zip(weights, values))
    i2 = max(0, 1 - (len(values) - 1) / q) if q else 0
    return (*interval(mean, 1 / sqrt(total)), 100 * i2, q, mean * sqrt(total))


def main():
    with Path(__file__).with_name("rows.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r["pmid"] for r in rows}) == 9
    effects = {r["study"]: (float(r["log_rr"]), float(r["se"])) for r in rows}
    assert len(effects) == 9
    total = sum(1 / s**2 for _, s in effects.values())
    trail = {r["study"] for r in rows if r["population"] == "TRAIL"}
    shared = {r["study"] for r in rows if r["shared_with_jiang"] == "yes"}
    assert trail == {"Ali", "Ulrik"}
    assert shared == {"He", "Lemmetyinen", "Ng", "Strand"}

    matched = {}
    for r in rows:
        name = r["study"]
        y, se = effects[name]
        assert [f"{v:.2f}" for v in interval(y, se)] == [r[k] for k in ("rr", "lower", "upper")]
        assert f"{100 / se**2 / total:.1f}" == r["weight_pct"]
        assert r["article"] == f'https://pubmed.ncbi.nlm.nih.gov/{r["pmid"]}/'
        assert r["comparison"] and r["locator"] and r["evidence"].startswith("https://")
        if r["primary_point"] and float(r["primary_point"]) == float(r["rr"]):
            point, low, high = (float(r["primary_" + k]) for k in ("point", "lower", "upper"))
            assert round(log(point), 4) == y
            assert round(log(point / low) / 1.96, 4) == se
            matched[name] = log(point), log(high / low) / 3.92
    assert set(matched) == {"He", "Lemmetyinen", "Strand", "Vandentorren"}
    assert round(100 * sum(1 / effects[n][1]**2 for n in trail) / total, 1) == 10.8
    all_names = set(effects)

    def show(label, keep, estimates=effects):
        vals = [estimates[k] for k in effects if k in keep]
        result = fixed(vals)
        print(f"{label:32s} {len(vals)}", *(f"{x:.5f}" for x in result))
        return result

    print("Scenario                         k Ratio Lower Upper I2(%) Q Z")
    rr, low, high, i2, q, z = show("All rows", all_names)
    assert [round(x, 2) for x in (rr, low, high, q, z)] == [1.25, 1.14, 1.38, 9.23, 4.59]
    assert round(i2) == 13
    for name in ("Ali", "Ulrik", "Ng"):
        show("Without " + name, all_names - {name})
    show("Without both TRAIL reports", all_names - trail)
    show("Without TRAIL or Ng", all_names - trail - {"Ng"})
    show("Shared with Jiang", shared)
    show("Outside Jiang and TRAIL", all_names - shared - trail)
    show("Four matching points", matched)
    show("Same four using both limits", matched, matched)
    ng = next(r for r in rows if r["study"] == "Ng")
    h, a, b = (float(ng["primary_" + k]) for k in ("point", "lower", "upper"))
    show("Ng abstract substitution", all_names, dict(effects, Ng=(log(h), log(b / a) / 3.92)))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
