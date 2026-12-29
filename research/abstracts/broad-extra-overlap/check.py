"""Reconcile public coverage and matches. Optionally compare a fresh local run."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import re

from compare import FIRST, HERE, PRIOR, digest, membership, numbers, read, windows


def check_coverage():
    pages = HERE / "pages.csv"
    assert hashlib.sha256(pages.read_bytes()).hexdigest() == (
        "dee83a2112d4a681ce85c05aae909935865a415882210dd2fa7dc309a89840fe")
    rows = list(read(HERE / "coverage.csv"))
    ids = {r["record"] for r in rows}
    assert len(ids) == len(rows) == 25000
    origin = membership(ids)
    assert all(r["origin"] == origin[r["record"]] for r in rows)
    assert {k for k in ids if origin[k] != "broad"} == {
        "PPR:PPR1388219", "MED:43166862", "MED:43208050", "MED:40349022"}
    assert origin["MED:40349022"] == "date"
    assert Counter(origin.values()) == {"broad": 24996, "date": 1, "additional": 3}
    for i, page in enumerate(read(pages)):
        group = rows[i*1000:i*1000 + 1000]
        assert len(group) == int(page["count"]) == 1000
        assert all(int(r["page"]) == i for r in group)
        assert sum(int(r["abstract"]) for r in group) == int(page["abstract_rows"])
    first = {(r["record"], r["stream_sha256"]): int(r["numbers"])
             for r in read(FIRST / "streams.csv")}
    prior_ids = {key for key, _ in first}
    assert len(prior_ids) == 12112
    assert {r["record"] for r in rows if r["first_stream"]} == ids & prior_ids
    assert Counter(r["first_stream"] for r in rows) == {"": 24183, "same": 783, "different": 34}
    new = {r["record"] for r in rows if r["origin"] == "broad" and r["abstract"] == "1"}
    assert len(prior_ids | new) == 33095
    assert sum(int(r["abstract"]) for r in rows) == 21793
    assert sum(int(r["numbers"]) > 0 for r in rows) == 18571
    assert sum(int(r["numbers"]) >= 6 for r in rows) == 12994
    assert sum(int(r["windows"]) for r in rows) == 37871
    eligible = {r["record"]: int(r["numbers"]) for r in rows if int(r["windows"])}
    assert len(eligible) == 4688
    return eligible, first


def check_pairs(eligible, first):
    direct = {r["record"]: int(r["numbers"]) for r in read(PRIOR / "coverage.csv")
              if int(r["windows"]) and r["page"] != "date"}
    old = {tuple(sorted((r["a"], r["b"]))): (folder, int(r["pair"]))
           for folder in (FIRST, PRIOR) for r in read(folder / "pairs.csv")}
    records = list(read(HERE / "records.csv"))
    pairs = list(read(HERE / "pairs.csv"))
    assert len({r["record"] for r in records}) == len(records) == 58
    assert len(pairs) == 29
    previous, types, sources = {}, Counter(), Counter()
    for i, r in enumerate(pairs, 1):
        a, b = r["a"], r["b"]
        assert int(r["pair"]) == i and a < b and "extra" in (r["source_a"], r["source_b"])
        assert int(r["previous_pair"]) == ((a, b) in old)
        if (a, b) in old:
            previous[i] = old[a, b]
        else:
            types[r["disposition"]] += 1
            sources[r["source_b"] if r["source_a"] == "extra" else r["source_a"]] += 1
        length, offset = int(r["length"]), int(r["offset"])
        example = r["six_numbers"].split()
        assert len(example) == 6 and list(windows(example)) == [(0, r["six_numbers"])]
        assert numbers(r["six_numbers"]) == example and 1 <= offset <= length - 5
        assert 4 <= int(r["uncommon"]) <= length and re.fullmatch("[0-9a-f]{64}", r["sha256"])
        if length == 6:
            assert digest(example) == r["sha256"]
        for side, t in zip("ab", records[2*i-2:2*i]):
            key, source, sha = r[side], r["source_" + side], r["stream_" + side]
            assert re.fullmatch("[0-9a-f]{64}", sha)
            assert (t["record"], t["source"], t["pair"], t["side"]) == (key, source, str(i), side)
            assert t["link"] == "https://europepmc.org/article/" + key.replace(":", "/")
            size = first[key, sha] if source == "first" else {"extra": eligible, "direct": direct}[source][key]
            assert 1 <= int(r["start_" + side]) <= size - length + 1
            if r["disposition"] == "linked_preprint":
                assert "Preprint" in t["indexed_links"]
                assert (b if side == "a" else a).split(":")[1] in t["indexed_links"]
    assert previous == {6: (FIRST, 27), 12: (FIRST, 29), 16: (FIRST, 30), 24: (FIRST, 31)}
    assert types == dict(short_match=7, likely_related=8, linked_preprint=7, same_registration=1,
                         doi_versions=1, index_copy=1)
    assert sources == dict(extra=16, direct=7, first=2)
    return pairs


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run", type=Path)
    args = cli.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    pairs = check_pairs(*check_coverage())
    if args.run:
        assert (args.run / "coverage.csv").read_bytes() == (HERE / "coverage.csv").read_bytes()
        matches = list(read(args.run / "matches.csv"))
        fields = list(pairs[0])[1:list(pairs[0]).index("offset")]
        assert matches == [{k: r[k] for k in fields} for r in pairs]
    print("25,000 keys, 21,793 abstracts, 4,688 qualifying, 29 pairs (25 new)")
