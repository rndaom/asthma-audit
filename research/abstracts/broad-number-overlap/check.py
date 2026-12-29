"""Reconcile the frozen abstract extension and the wheezing study arithmetic."""
from collections import Counter
import argparse
import gzip
import json
from pathlib import Path
import re

from screen import HERE, PRIOR, ROOT, digest, key, read


def minimum(n, low, high, median):
    # Sorted integer counts. Fix the middle order statistics and both extremes.
    h = n // 2
    if n % 2:
        return h * low + h * median + high
    return min((h - 1) * low + a + (h - 1) * b + high
               for a in range(low, high + 1) for b in range(a, high + 1)
               if a + b == 2 * median)


def wheezing(pair):
    values = ("150 12 60 429 5 3 7 191.01 95 166.37 215.64 0.001 12 207.43 95 "
              "154.3 260.6 415.99 95 313.35 518.63 959.56 95 832.01 1087.1")
    assert pair["a"] == "PPR:PPR823771" and pair["b"] == "MED:40018190"
    assert digest(values.split()) == pair["sha256"]
    assert minimum(150, 2, 11, 5) == 534
    assert minimum(150, 2, 11, 4.5) == 533
    assert minimum(150, 1, 11, 4.5) == 459
    assert minimum(126, 2, 11, 4.5) == 449
    print("Minimum episodes at median 5 and 4.5", minimum(150, 2, 11, 5), minimum(150, 2, 11, 4.5))
    print("At most", max(n for n in range(3, 151) if minimum(n, 2, 11, 5) <= 429),
          "children at median 5 given 429 episodes and range 2 to 11")
    for label, inpatient, outpatient in [
        ("Table 2 single encounter", 473.06, 34.13),
        ("Table 2 all visits", 528.32, 85.92),
        ("Results including nonmedical expenses", 535.55, 92.34),
    ]:
        print(label, round((105 * inpatient + 324 * outpatient) / 429, 4))
    print("Admissions and single encounters", 105 * 473.06, round(105 * 473.06 + 324 * 34.13, 2))
    print("Table 3 age groups", round((177 * 207.43 + 152 * 94.84 + 100 * 96) / 429, 4))
    print("Per affected child if the same costs sum across all 429 episodes", 429 * 191.01 / 150)


def lite(folder):
    ordered = (key(r) for path in sorted((ROOT / "data/broad").glob("index-*.csv")) for r in read(path))
    repeats = Counter((key(r), int(r["repeat_page_zero_based"]))
                      for path in (ROOT / "data/broad").glob("repeats-*.csv") for r in read(path))
    cursor = "*"
    count = 0
    for i in range(735):
        meta = json.loads((folder / f"{i:05d}.json.meta").read_bytes())
        assert meta["cursor"] == cursor
        cursor = meta["next"]
        with gzip.open(folder / f"{i:05d}.json.gz") as f:
            page = json.load(f)
        assert len(page) == meta["n"]
        for r in page:
            assert not r.get("abstractText")
            k = key(r)
            if repeats[k, i]:
                repeats[k, i] -= 1
            else:
                assert next(ordered) == k
            count += 1
    assert count == 733102 and not cursor and not +repeats and next(ordered, None) is None
    print(count, "broad page rows without abstracts")


def verify(run):
    sources = list(read(HERE / "sources.csv"))
    assert Counter(r["kind"] for r in sources) == {"pubmed": 390, "jats": 3738, "core": 61}
    hashes = {r["sha256"]: r["kind"] for r in sources}
    assert len(hashes) == len(sources)
    sizes, pmcids = {}, {}
    for r in read(HERE / "streams.csv"):
        ident = r["record"]
        for field in ("source_sha256", "stream_sha256"):
            assert re.fullmatch("[0-9a-f]{64}", r[field])
        if r["kind"] != "links":
            assert hashes[r["source_sha256"]] == r["kind"]
        s = ident, r["stream_sha256"]
        assert s not in sizes
        n, w = int(r["numbers"]), int(r["windows"])
        assert int(r["section"]) >= 1 and n >= 0 and 0 <= w <= max(0, n - 5)
        sizes[s] = n, w
        assert pmcids.setdefault(ident, r["pmcid"]) == r["pmcid"]
    assert len(sizes) == 12503 and len(pmcids) == 12112
    hits = {k for (k, _), (n, w) in sizes.items() if w}
    assert len(hits) == 2936 and sum(w for n, w in sizes.values()) == 22337
    old = {r["record"] for r in read(PRIOR / "coverage.csv") if r["page"] != "date"}
    assert len(old) == 223698 and old.isdisjoint(pmcids)
    matched = set()
    scope = list(read(HERE / "scope.csv"))
    assert len(scope) == 30
    for start, expected in zip(range(0, 750, 25), scope):
        path = ROOT / f"data/broad/index-{start:04d}.csv"
        assert path.stem == expected["index"]
        total = direct = available = eligible = 0
        for row in read(path):
            k = key(row)
            total += 1
            direct += k in old
            if k in pmcids:
                assert pmcids[k] == row["pmcid"] and k not in matched
                matched.add(k)
                available += 1
                eligible += k in hits
        assert list(map(int, list(expected.values())[1:])) == [
            total, direct, total - direct, available, eligible]
    assert matched == pmcids.keys()
    assert sum(int(r["broad_only"]) for r in scope) == 509346
    print("Broad-only", 509346, "available", len(matched), "eligible", len(hits))
    pairs = list(read(HERE / "pairs.csv"))
    assert Counter(r["scope"] for r in pairs) == {"broad": 33, "direct": 10}
    assert len({(r["a"], r["b"]) for r in pairs}) == len(pairs)
    records = list(read(HERE / "records.csv"))
    assert len(records) == 84
    assert {r["record"] for r in records} == {r[k] for r in pairs for k in "ab"}
    for i, r in enumerate(pairs, 1):
        assert int(r["pair"]) == i and r["basis"] and r["disposition"]
        assert r["b"] in hits
        assert r["a"] in (old if r["scope"] == "direct" else hits)
        assert 4 <= int(r["uncommon"]) <= int(r["length"]) and int(r["length"]) >= 6
        for k in "ab":
            if r[k] in hits:
                n, w = sizes[r[k], r["stream_" + k]]
                assert w and 1 <= int(r["start_" + k]) <= n - int(r["length"]) + 1
    print("Pairs", dict(Counter(r["disposition"] for r in pairs)))
    if run:
        for file in ("scope.csv", "streams.csv"):
            assert (HERE / file).read_bytes() == (run / file).read_bytes()
        skip = {"pair", "registration", "disposition", "basis"}
        assert [{k: v for k, v in r.items() if k not in skip} for r in pairs] == list(read(run / "matches.csv"))
    wheezing(pairs[42])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run", type=Path, help="Output of a fresh scan")
    cli.add_argument("--lite", type=Path, help="Check the original broad inventory cache")
    args = cli.parse_args()
    verify(args.run)
    if args.lite:
        lite(args.lite)
