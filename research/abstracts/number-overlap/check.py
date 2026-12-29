"""Check frozen IDs, offsets, examples and optional local replays."""
import argparse
import csv
import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

from scan import ROOT, date_ids, extend, key, numbers, uncommon, windows

HERE = Path(__file__).resolve().parent


def rows(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f, strict=True)


def tests():
    sample = "<b>2020</b> [3, 17–21] −.5600 +02.20 5-7 1,002.0 FEV1 −0.00 " \
             "https://example.org/1.07 10.2345/foo.29 95% &lt; .001"
    assert numbers(sample) == ["-0.56", "2.2", "5", "7", "1002", "0", "95", "0.001"]
    assert not any(map(uncommon, ["0.05", "-0.01", "0.1", "95"]))
    assert not list(windows(numbers("1.12 95 1.13 1.14 1.14 .005")))
    assert len(list(windows(numbers("1.12 95 1.13 1.14 -1.14 .005")))) == 1
    assert extend("012345678", "x01234567y", 2, 3) == (8, 0, 1)


def coverage(wanted):
    data = iter(rows(HERE / "coverage.csv"))
    counts = defaultdict(Counter)
    sizes = {}

    def consume(record, page, abstract=None):
        r = next(data)
        assert (r["record"], r["page"]) == (record, page)
        assert r["abstract"] in ("0", "1") and abstract in (None, r["abstract"])
        a, n, w = (int(r[k]) for k in ("abstract", "numbers", "windows"))
        assert n >= 0 and (a or not n) and 0 <= w <= max(0, n - 5)
        c = counts["date" if page == "date" else "direct"]
        c.update(records=1, abstracts=a, numeric=int(n > 0), six=int(n >= 6),
                 eligible=int(w > 0), windows=w)
        if record in wanted:
            assert w and page != "date" and record not in sizes
            sizes[record] = n

    i = 0
    for start in range(0, 225, 25):
        for r in rows(ROOT / f"data/direct/index-{start:04d}.csv"):
            consume(key(r), str(i // 1000), r["abstract"])
            i += 1
    for source, ident in date_ids():
        consume(source + ":" + ident, "date")
    assert next(data, None) is None and sizes.keys() == wanted
    assert i == 223698 and counts["date"]["records"] == 53
    for group, total in counts.items():
        print(group, dict(total))
    return sizes


def ledger(run):
    pairs = list(rows(HERE / "pairs.csv"))
    records = list(rows(HERE / "records.csv"))
    ids = {r["record"] for r in records}
    assert len(pairs) == 489 and len(ids) == len(records) == 936
    assert ids == {r[k] for r in pairs for k in ("a", "b")}
    for r in records:
        assert r["url"] == "https://europepmc.org/article/" + r["record"].replace(":", "/")
    sizes = coverage(ids)
    last = ("", "")
    for i, r in enumerate(pairs, 1):
        assert int(r["pair"]) == i and r["basis"] and r["category"]
        assert r["a"] < r["b"] and last < (r["a"], r["b"])
        last = r["a"], r["b"]
        length = int(r["length"])
        assert length >= 6 and 4 <= int(r["uncommon"]) <= length
        assert re.fullmatch("[0-9a-f]{64}", r["sha256"])
        for k in ("a", "b"):
            assert 1 <= int(r["start_" + k]) <= sizes[r[k]] - length + 1
    print(dict(Counter(r["category"] for r in pairs)))
    if run:
        for name in ("records.csv", "coverage.csv"):
            assert (HERE / name).read_bytes() == (run / name).read_bytes()
        assert list(rows(run / "matches.csv")) == [
            {k: v for k, v in r.items() if k not in ("pair", "category", "basis")} for r in pairs]
    return pairs


def wald(a, b, c, d):
    ratio = a * d / (b * c)
    factor = math.exp(1.96 * math.sqrt(sum(1 / x for x in (a, b, c, d))))
    return tuple(round(x, 4) for x in (ratio, ratio / factor, ratio * factor))


# Pair 166, Table 5 in printed order. Each tuple gives cases and controls.
EARLY = [(19, 133), (117, 149), (12, 14), (96, 148), (16, 38), (18, 76),
         (12, 26), (6, 8), (54, 10), (94, 286), (54, 37), (94, 259),
         (31, 12), (117, 284), (38, 26), (110, 270)]
LATE = [(38, 266), (234, 298), (24, 28), (192, 296), (32, 76), (36, 152),
        (24, 52), (12, 16), (108, 20), (188, 572), (117, 74), (179, 259),
        (62, 24), (234, 568), (75, 51), (221, 541)]


def examples(pairs):
    for i, run in {
        46: "3.33 95 1.85 7.65 5.5 95 1.04 29.15 4.03 95 1.17 13.79",
        98: "0.13 95 -3.47 3.72 0.945 -4.93 95 -13.64 3.79 0.267 255 95 -380 891 0.431",
        101: "1.38 95 1.07 1.77 2.01 95 1.73 2.54",
        166: "0.03 95 0.01 0.14 0.19 95 0.07 0.54 5.37 95 1.65 17.43"
    }.items():
        assert hashlib.sha256(run.encode()).hexdigest() == pairs[i - 1]["sha256"]
    print(98, "kJ/day and leptin midpoint", 34.6 * 4.184, (-3.47 + 3.72) / 2)
    print(101, "crude", wald(31, 1468, 20, 878), wald(12, 1487, 7, 891))
    assert sum(2*x == y for a, b in zip(EARLY, LATE) for x, y in zip(a, b)) == 25
    for counts in (EARLY, LATE):
        print(166, "kitchen", wald(*counts[8], *counts[9]),
              "diarrhea", wald(*counts[10], *counts[11]),
              "parental asthma", wald(*counts[14], *counts[15]))
    print(166, "diarrhea Table 4", wald(117, 74, 179, 518))


def table5(path, expected):
    table = ET.parse(path).findall(".//table-wrap")[4]
    counts, results = [], []
    for row in table.findall(".//tr"):
        if len(row) != 5:
            continue
        cells = ["".join(c.itertext()).strip() for c in row]
        counts.append(tuple(int(re.match(r"\d+", s)[0]) for s in cells[1:3]))
        for cell in cells[3:]:
            values = re.findall(r"\d+(?:\.\d+)?", cell)
            if values != ["1.0"]:
                assert len(values) == 3
                results.extend(values)
    assert counts == expected and len(results) == 60
    return results


def sources(folder, pairs):
    for row in rows(HERE / "sources.csv"):
        path = folder / row["file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"], path
    assert table5(folder / "PMC7718693.1.xml", EARLY) == table5(folder / "PMC8152354.1.xml", LATE)
    refresh = json.loads((folder / "updates.json").read_bytes())["resultList"]["result"]
    priority = (46, 98, 101, 103, 120, 121, 129, 166, 185, 204, 391)
    assert {key(r) for r in refresh} == {pairs[i-1][k] for i in priority for k in ("a", "b")}
    print("Source hashes, Table 5 values and refreshed IDs agree")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, help="Compare fresh scan output")
    parser.add_argument("--sources", type=Path, help="Verify files listed in sources.csv")
    args = parser.parse_args()
    tests()
    result = ledger(args.run)
    examples(result)
    if args.sources:
        sources(args.sources, result)
