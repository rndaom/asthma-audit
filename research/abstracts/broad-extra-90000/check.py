"""Reconcile the 90-page screen with the published inventories and earlier pairs."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import re

from screen90 import EARLY, FIRST, HERE, PRIOR, digest, membership, numbers, read, windows


def check_scope():
    manifest = HERE / "pages.csv"
    assert hashlib.sha256(manifest.read_bytes()).hexdigest() == (
        "84a534ca19f3fabf323c4d39d6fce5a8c97a7f891c5e0ddf5645400a4548a7ab")
    assert manifest.read_bytes().startswith((EARLY / "pages.csv").read_bytes())
    initial = list(read(EARLY / "coverage.csv"))
    added = list(read(HERE / "added.csv"))
    rows = initial + added
    ids = {r["record"]: r for r in rows}
    assert len(ids) == len(rows) == 89995 and len(added) == 64995
    by_page = Counter(r["page"] for r in rows)
    abstracts = Counter(r["page"] for r in rows if r["abstract"] == "1")
    repeats = list(read(HERE / "repeats.csv"))
    assert len(repeats) == len({r["record"] for r in repeats}) == 5
    for r in repeats:
        first = ids[r["record"]]
        assert not r["changed_fields"] and first["page"] == r["first_page"]
        assert int(r["later_page"]) > int(r["first_page"])
        assert 1 <= int(r["first_row"]) <= 1000 and 1 <= int(r["later_row"]) <= 1000
        by_page[r["later_page"]] += 1
        abstracts[r["later_page"]] += int(first["abstract"])
    assert sum(abstracts.values()) == 82053
    for page in read(manifest):
        assert by_page[page["page"]] == int(page["count"]) == 1000
        assert abstracts[page["page"]] == int(page["abstract_rows"])
    origin = membership(ids.keys())
    assert all(r["origin"] == origin[r["record"]] for r in rows)
    assert Counter(origin.values()) == dict(broad=89983, date=8, additional=4)
    assert {k for k, v in origin.items() if v == "additional"} == {
        "MED:42355741", "MED:43166862", "MED:43208050", "PPR:PPR1388219"}
    earlier = {(r["record"], r["stream_sha256"]): int(r["numbers"])
               for r in read(FIRST / "streams.csv")}
    early_ids = {k for k, _ in earlier}
    assert len(early_ids) == 12112
    assert {r["record"] for r in rows if r["first_stream"]} == early_ids & ids.keys()
    assert Counter(r["first_stream"] for r in rows) == {"": 86971, "same": 2895, "different": 129}
    assert len(early_ids | {k for k, r in ids.items() if r["origin"] == "broad"
                            and r["abstract"] == "1"}) == 91142
    for group, target in [(rows, (82048, 70906, 50140, 17521, 143588)),
                          (added, (60255, 52335, 37146, 12833, 105717))]:
        assert (sum(int(r["abstract"]) for r in group),
                sum(int(r["numbers"]) > 0 for r in group),
                sum(int(r["numbers"]) >= 6 for r in group),
                sum(int(r["windows"]) > 0 for r in group),
                sum(int(r["windows"]) for r in group)) == target
    return ids, earlier


def key(row):
    return tuple(sorted((row["a"], row["b"])))


def check_pairs(ids, earlier):
    records = list(read(HERE / "records.csv"))
    examples = {r["record"]: r for r in records}
    assert len(examples) == len(records) == 281
    for k, r in examples.items():
        assert r["link"] == "https://europepmc.org/article/" + k.replace(":", "/")
    assert sum("Erratum in" in r["indexed_links"] for r in records) == 5
    direct = {r["record"]: int(r["numbers"]) for r in read(PRIOR / "coverage.csv")
              if r["page"] != "date" and int(r["windows"])}
    old = {key(r): r["pair"] for r in read(FIRST / "pairs.csv")}
    original = {key(r) for r in read(EARLY / "pairs.csv")}
    assert len(original) == 29 and len(original & old.keys()) == 4
    pairs = list(read(HERE / "pairs.csv"))
    keys = {key(r) for r in pairs}
    assert len(keys) == len(pairs) == 149 and keys.isdisjoint(original)
    assert set(examples) == {k for pair in keys for k in pair}
    assert keys.isdisjoint(key(r) for r in read(PRIOR / "pairs.csv"))
    dispositions, scopes, cross = Counter(), Counter(), Counter()
    for i, r in enumerate(pairs, 1):
        a, b = key(r)
        assert r["a"] == a < b and int(r["pair"]) == i and r["basis"]
        assert int(r["previous_pair"]) == ((a, b) in old)
        category = r["disposition"]
        assert (category == "prior_broad") == ((a, b) in old)
        sides = r["source_a"], r["source_b"]
        assert "extra" in sides
        if category == "prior_broad":
            assert r["basis"].endswith("pair " + old[a, b] + ".")
        else:
            dispositions[category] += 1
            scopes[sides[1] if sides[0] == "extra" else sides[0]] += 1
            if "direct" in sides:
                cross[category] += 1
        if category == "linked_preprint":
            assert "Preprint of " + a.split(":")[1] in examples[b]["indexed_links"]
        length = int(r["length"])
        assert 4 <= int(r["uncommon"]) <= length
        assert 1 <= int(r["offset"]) <= length - 5
        values = r["six_numbers"].split()
        assert numbers(r["six_numbers"]) == values and list(windows(values)) == [(0, r["six_numbers"])]
        assert re.fullmatch("[0-9a-f]{64}", r["sha256"])
        if length == 6:
            assert digest(values) == r["sha256"]
        for side, source in zip("ab", sides):
            k, sha = r[side], r["stream_" + side]
            assert re.fullmatch("[0-9a-f]{64}", sha)
            if source == "first":
                n = earlier[k, sha]
            elif source == "extra":
                assert ids[k]["origin"] == "broad" and int(ids[k]["windows"])
                n = int(ids[k]["numbers"])
            else:
                assert source == "direct"
                n = direct[k]
            assert 1 <= int(r["start_" + side]) <= n - length + 1
    assert scopes == dict(extra=90, direct=44, first=8)
    assert cross == dict(short_match=42, likely_related=1, linked_preprint=1)
    assert dispositions == dict(short_match=63, linked_preprint=44, likely_related=24,
                                parallel_deposits=4, probable_index_copy=5,
                                shared_comparator=1, related_reviews=1)
    return pairs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    pairs = check_pairs(*check_scope())
    if args.run:
        for name in ("added.csv", "repeats.csv"):
            assert (HERE / name).read_bytes() == (args.run / name).read_bytes()
        fields = list(pairs[0])[1:list(pairs[0]).index("disposition")]
        assert list(read(args.run / "newpairs.csv")) == [{k: r[k] for k in fields} for r in pairs]
    print("89,995 IDs, 82,048 abstracts, 178 pairs including 142 new")
