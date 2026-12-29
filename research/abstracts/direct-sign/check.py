"""Check the direct sign sensitivity against archived results or retained direct pages."""
import argparse
import gzip
import json
from math import acos, sqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "number-overlap"
sys.path.insert(0, str(HERE.parent / "nonmed-respiratory"))
from sensitivity import parse, pm
from scan import evidence, metadata, uncommon
from screen import digest

FIELDS = ("start_a", "start_b", "length", "uncommon", "sha256")


def pairs(path):
    data = list(pm.read(path))
    result = {(r["a"], r["b"]): r for r in data}
    assert len(result) == len(data)
    return result


def pearson_tail(r):
    # For n = 193, substituting r = sin(theta) gives a cos(theta)^190 integral.
    t = acos(r)
    for k in range(2, 191, 2):
        t = ((k - 1) * t - r * sqrt(1 - r*r)**(k - 1)) / k
    return t


def check(changed, results):
    assert pm.sha((OLD / "coverage.csv").read_bytes()) == (
        "e15087af2ff7951603185e098b3d1a7f58609f9a9e3ba9326c67d91015e8b861")
    assert pm.sha((OLD / "pairs.csv").read_bytes()) == (
        "197f980375961685daf3c5b76875f25d13828522a1b345b3148e7f852fc4ba92")
    prior = pairs(OLD / "pairs.csv")
    ids = {k for p in prior.keys() | results.keys() for k in p}
    sizes = {}
    count = texts = eligible = starts = 0
    found = set()
    for r in pm.read(OLD / "coverage.csv"):
        k = r["record"]
        if r["page"] == "date":
            continue
        count += 1
        texts += int(r["abstract"])
        eligible += int(r["windows"]) > 0
        starts += int(r["windows"])
        if k in ids:
            sizes[k] = int(r["numbers"])
        if k in changed:
            found.add(k)
            c = changed[k]
            assert (c["page"], c["numbers"], c["old_windows"]) == (r["page"], r["numbers"], r["windows"])
            assert 0 < int(c["signs"]) <= int(r["numbers"])
    assert (count, texts, eligible, starts) == (223698, 185293, 22292, 170224)
    assert sizes.keys() == ids and found == changed.keys() and len(found) == 227
    for field, expected in (("signs", 447), ("changed_windows", 90),
                            ("old_windows", 857), ("new_windows", 861)):
        assert sum(int(c[field]) for c in changed.values()) == expected
    before, after = [{k for k, c in changed.items() if int(c[t])}
                     for t in ("old_windows", "new_windows")]
    assert after - before == {"MED:41399491"} and not before - after
    affected = {p for p in prior if found.intersection(p)}
    assert len(prior) == 489 and len(affected) == 7 and affected <= results.keys()
    assert results.keys() - prior.keys() == {("MED:36180514", "PPR:PPR502843")}
    longer = set()
    for p, r in results.items():
        original = prior.get(p, {})
        assert r["original_pair"] == original.get("pair", "")
        assert all(r["old_" + f] == original.get(f, "") for f in FIELDS)
        assert found.intersection(p) and 4 <= int(r["uncommon"]) <= int(r["length"])
        for side in ("a", "b"):
            assert 1 <= int(r["start_" + side]) <= sizes[r[side]] - int(r["length"]) + 1
        if original and int(r["length"]) > int(original["length"]):
            longer.add((r["original_pair"], r["length"]))
        elif original:
            assert all(r[f] == original[f] for f in FIELDS)
    assert longer == {("171", "28"), ("178", "16"), ("289", "18")}
    assert [round(pearson_tail(x)/pearson_tail(0), d) for x, d in ((.21, 3), (.15, 2))] == [.003, .04]
    print("Direct records", count, "eligible", eligible, eligible + len(after) - len(before),
          "starts", starts, starts + 861 - 857, "pairs", len(prior), len(prior.keys() | results.keys()))


def replay(folder, stop, changed, results):
    expected = iter(pm.read(OLD / "coverage.csv"))
    old, new = pm.Screen("direct"), pm.Screen("direct")
    cursor = "*"
    same, differences, info = {}, {}, {}
    wanted = {k for p in results for k in p}
    for i in range(225):
        pm.check_stop(stop)
        meta = json.loads((folder / f"{i:05d}.json.meta").read_bytes())
        assert meta["cursor"] == cursor and meta["total"] == 223698
        cursor = meta["next"]
        with gzip.open(folder / f"{i:05d}.json.gz") as f:
            records = json.load(f)
        assert len(records) == meta["n"]
        for record in records:
            r = next(expected)
            key = pm.key(record)
            raw = record.get("abstractText") or ""
            assert (r["record"], r["page"], int(r["abstract"])) == (key, str(i), bool(raw.strip()))
            if key in wanted:
                info[key] = metadata(record)
            x, y = pm.numbers(raw), parse(raw, "sign")
            u = list(pm.windows(x))
            assert len(x) == int(r["numbers"]) and len(u) == int(r["windows"])
            if x != y:
                assert len(x) == len(y) and all(a == b or b == "-" + a for a, b in zip(x, y))
                v = list(pm.windows(y))
                differences[key] = [i, len(x), sum(a != b for a, b in zip(x, y)),
                                    len(u), len(v), int(u != v)]
                old.add(key, x, u)
                new.add(key, y, v)
            elif u:
                same[key] = x
    assert not cursor and not records and next(expected)["page"] == "date"
    assert differences == {k: list(map(int, list(c.values())[1:])) for k, c in changed.items()}
    for key, values in same.items():
        hits = list(pm.windows(values))
        for screen in (old, new):
            screen.match(key, values, hits, "unchanged")
    for screen, prefix in ((old, "old_"), (new, "")):
        assert screen.best.keys() == {p for p, r in results.items() if r[prefix + "length"]}
        for p, ((neg, a, b, *_), run) in screen.best.items():
            actual = [a + 1, b + 1, -neg, len(set(filter(uncommon, run))), digest(run)]
            assert list(map(str, actual)) == [results[p][prefix + f] for f in FIELDS]
    for (a, b), r in results.items():
        assert (info[a][0][3], info[b][0][3]) == (r["doi_a"], r["doi_b"])
        assert not (info[a][0][-1] or info[b][0][-1])
        assert evidence(info[a], info[b])[-1] == r["indexed_relation"]
    print("Replayed all changed streams and their old and new matches")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", type=Path)
    parser.add_argument("--stop", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Use Python with assertions enabled")
    rows = list(pm.read(HERE / "changed.csv"))
    changes = {r["record"]: r for r in rows}
    assert len(changes) == len(rows)
    matches = pairs(HERE / "pairs.csv")
    check(changes, matches)
    if args.direct:
        replay(args.direct, args.stop, changes, matches)
