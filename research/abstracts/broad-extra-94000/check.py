"""Verify public counts and pair locators, optionally against a local replay."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import re

from screen94 import (EARLY, FIRST, HERE, OLD, PRIOR, digest, membership, numbers,
                      read, windows)


def totals(rows):
    return (len(rows), sum(int(r["abstract"]) for r in rows),
            sum(int(r["numbers"]) > 0 for r in rows),
            sum(int(r["numbers"]) >= 6 for r in rows),
            sum(int(r["windows"]) > 0 for r in rows), sum(int(r["windows"]) for r in rows))


def check_scope():
    assert hashlib.sha256((HERE / "pages.csv").read_bytes()).hexdigest() == (
        "f59ce3205a5cbf8e0687db8f9ea0eae81f94a23e413c0de482897a1a2893b6e2")
    rows = list(read(HERE / "coverage.csv"))
    assert totals(rows) == (3998, 3721, 3229, 2364, 827, 6620)
    ids = {r["record"]: r for r in rows}
    assert len(ids) == 3998 and all(r["origin"] == "broad" for r in rows)
    assert set(membership(ids.keys()).values()) == {"broad"}
    first = {r["record"] for r in read(FIRST / "streams.csv")}
    assert {r["record"] for r in rows if r["first_stream"]} == first & ids.keys()
    assert Counter(r["first_stream"] for r in rows) == {"": 3857, "same": 133, "different": 8}
    by_page = Counter(r["page"] for r in rows)
    abstracts = Counter(r["page"] for r in rows if r["abstract"] == "1")
    repeats = list(read(HERE / "repeats.csv"))
    assert len(repeats) == 2
    for r, (pmid, i, j) in zip(repeats, [("40212372", 999, 1), ("41883457", 996, 2)]):
        assert list(r.values()) == ["MED:"+pmid, "91", str(i), "92", str(j), ""]
        assert ids[r["record"]]["page"] == "91"
        by_page["92"] += 1
        abstracts["92"] += int(ids[r["record"]]["abstract"])
    for page in read(HERE / "pages.csv"):
        assert by_page[page["page"]] == int(page["count"]) == 1000
        assert abstracts[page["page"]] == int(page["abstract_rows"])
    full = list(read(EARLY / "coverage.csv")) + list(read(OLD / "added.csv")) + rows
    assert totals(full) == (93993, 85769, 74135, 52504, 18348, 150208)
    all_ids = {r["record"]: r for r in full}
    assert len(all_ids) == len(full)
    texts = {r["record"] for r in full if r["origin"] == "broad" and r["abstract"] == "1"}
    assert len(texts) == 85758 and len(first | texts) == 94723
    return ids, all_ids


def key(r):
    return r["a"], r["b"]


def check_pairs(ids, all_ids):
    direct = {r["record"]: r for r in read(PRIOR / "coverage.csv") if r["page"] != "date"}
    prior = {tuple(sorted(key(r))) for root in (EARLY, OLD, FIRST, PRIOR)
             for r in read(root / "pairs.csv")}
    pairs = list(read(HERE / "pairs.csv"))
    assert len(pairs) == len(set(map(key, pairs))) == 19
    records = list(read(HERE / "records.csv"))
    links = {r["record"]: r["indexed_links"] for r in records}
    assert len(records) == len(links) == 33 and set(links) == {k for r in pairs for k in key(r)}
    for r in records:
        assert r["link"] == "https://europepmc.org/article/" + r["record"].replace(":", "/")
        assert not re.search("erratum|retract|concern", r["indexed_links"], re.I)
    counts, cross = Counter(), Counter()
    for i, r in enumerate(pairs, 1):
        a, b = key(r)
        assert a < b and (a, b) not in prior and r["previous_pair"] == "0"
        assert int(r["pair"]) == i and r["basis"] and (a in ids) != (b in ids)
        cat = r["disposition"]
        counts[cat] += 1
        if cat == "linked_preprint":
            assert "Preprint of " + a[4:] in links[b] and "Preprint in " + b[4:] in links[a]
        n = int(r["length"])
        assert 4 <= int(r["uncommon"]) <= n and 1 <= int(r["offset"]) <= n-5
        values = r["six_numbers"].split()
        assert numbers(r["six_numbers"]) == values and list(windows(values)) == [(0, r["six_numbers"])]
        assert re.fullmatch("[0-9a-f]{64}", r["sha256"])
        if n == 6:
            assert digest(values) == r["sha256"]
        for side in "ab":
            source = r["source_"+side]
            assert source in ("direct", "extra")
            if source == "direct":
                cross[cat] += 1
            row = (direct if source == "direct" else all_ids)[r[side]]
            assert int(row["windows"]) and 1 <= int(r["start_"+side]) <= int(row["numbers"])-n+1
            assert re.fullmatch("[0-9a-f]{64}", r["stream_"+side])
    assert counts == dict(linked_preprint=6, likely_related=3, short_match=9, possible_shared_sample=1)
    assert cross == dict(short_match=4, possible_shared_sample=1)
    return pairs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    pairs = check_pairs(*check_scope())
    if args.run:
        for name in ("coverage.csv", "repeats.csv"):
            assert (HERE / name).read_bytes() == (args.run / name).read_bytes()
        fields = list(pairs[0])[1:list(pairs[0]).index("disposition")]
        assert list(read(args.run / "newpairs.csv")) == [{k: r[k] for k in fields} for r in pairs]
    print("3,998 added IDs, 3,721 abstracts, 19 pairs including 5 with direct records")
