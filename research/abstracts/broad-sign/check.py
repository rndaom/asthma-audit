"""Reconcile sign changes and matched pairs against the public aggregate ledgers."""
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
FIRST = "broad-number-overlap"
EXTRA = ("broad-extra-overlap", "broad-extra-90000", "broad-extra-94000")
RECHECK = "pubmed-recheck-overlap"


def read(folder, name="coverage"):
    with (BASE / folder / (name + ".csv")).open(newline="") as f:
        yield from csv.DictReader(f, strict=True)


def inputs(batches):
    for row in read(FIRST, "streams"):
        yield "first", row, row["source_sha256"] + "." + row["section"]
    for folder in EXTRA:
        for row in read(folder, "added" if folder == EXTRA[1] else "coverage"):
            if row["abstract"] == "1" and row["origin"] == "broad":
                yield "extra", row, row["page"]
    for folder in batches:
        for row in read(folder):
            if row["abstract"] == "1":
                yield "pubmed", row, row["page"]
    for row in read("pubmed-other", "fields"):
        if row["status"] == "prose":
            yield ("book" if row["type"] == "book" else "other"), row, ""
    for row in read("nonmed-overlap"):
        if row["origin"] == "broad_only" and row["stream"] == "new":
            yield "nonmed", row, row["page"]
    for row in read(RECHECK):
        if row["abstract"] == "1":
            yield "gap", row, row["page"]
    for row in read(RECHECK, "secondary"):
        if row["status"] == "prose":
            yield "gap_other", row, ""


def coverage(batches):
    changes = list(read(HERE, "changed"))
    pending = {(r["record"], r["layer"], r["locator"]): r for r in changes}
    assert len(pending) == len(changes) == 1023
    ids, eligible = set(), set()
    records, streams, totals = Counter(), Counter(), Counter()
    for layer, r, locator in inputs(batches):
        k = r["record"]
        records[layer] += k not in ids
        ids.add(k)
        streams[layer] += int(r.get("kept", 1))
        n = int(r.get("windows", r.get("starts")))
        if n:
            eligible.add(k)
            # Each retained book or secondary field has at most one eligible section.
            assert r.get("eligible_section", "1")
            totals["eligible"] += 1
        totals["starts"] += n
        c = pending.pop((k, layer, locator), None)
        if c:
            assert c["numbers"] == r["numbers"] and 0 < int(c["signs"]) <= int(c["numbers"])
            gain, loss = int(c["gained_starts"]), int(c["lost_starts"])
            assert gain >= 0 and 0 <= loss <= n == int(c["old_windows"])
            assert n + gain - loss == int(c["new_windows"]) and bool(n) == bool(n + gain - loss)
            assert c["changed_windows"] in ("0", "1")
            assert not (gain or loss) or c["changed_windows"] == "1"
            totals.update(signs=int(c["signs"]), changed=int(c["changed_windows"]), gain=gain, loss=loss)
    assert not pending and len(ids) == 429125 and len(eligible) == 71175
    assert hashlib.sha256("".join(k+"\n" for k in sorted(ids)).encode()).hexdigest() == (
        "fd3d4783a23a052d3ecbdb22470291bf97fc45eb1878e6d528ac111eccff752e")
    assert sum(streams.values()) == 432991
    assert totals == dict(eligible=72100, starts=570513, signs=2279, changed=552, gain=28, loss=3)
    changed = {r["record"] for r in changes}
    assert len(changed) == 990
    assert len({r["record"] for r in changes if r["changed_windows"] == "1"}) == 531
    print("Layer, additional IDs, separate inputs, changed inputs")
    by_layer = Counter(r["layer"] for r in changes)
    for layer in records:
        print(layer, records[layer], streams[layer], by_layer[layer])
    print("Eligible IDs", len(eligible), "starts", totals["starts"],
          "to", totals["starts"] + totals["gain"] - totals["loss"])
    return ids, changed


def run(r, prefix=""):
    n, a, b, u = [int(r[prefix + k]) for k in ("length", "start_a", "start_b", "uncommon")]
    h = r[prefix + "sha256"]
    assert n >= 6 and min(a, b) > 0 and 4 <= u <= n and re.fullmatch("[0-9a-f]{64}", h)
    return (n, a, b, u, h) if r["a"] < r["b"] else (n, b, a, u, h)


def check():
    batches = ["pubmed-overlap/" + r["through"] for r in read("pubmed-overlap", "batches")]
    ids, changed = coverage(batches)
    changed.update(r["record"] for r in read("direct-sign", "changed"))
    prior = defaultdict(dict)
    for folder in (FIRST, *EXTRA, *batches, "pubmed-other", "nonmed-overlap", RECHECK):
        for i, row in enumerate(read(folder, "pairs"), 1):
            p = tuple(sorted((row["a"], row["b"])))
            prior[p][f"{folder}#{i}"] = run(row)
    assert len(prior) == 1429 and sum(map(len, prior.values())) == 1440
    outside = {k for p in prior for k in p if k not in ids}
    for r in read("number-overlap"):
        if r["page"] != "date":
            outside.discard(r["record"])
    assert not outside and all(a < b and (a in ids or b in ids) for a, b in prior)
    cross = {p for p in prior if not set(p) <= ids}
    assert len(cross) == 216
    revised = {}
    for r in read(HERE, "pairs"):
        p = r["a"], r["b"]
        assert p[0] < p[1] and p not in revised and changed.intersection(p)
        assert r["group"] == ("direct" if p in cross else "broad")
        current = run(r, "new_")
        if p in prior:
            old = run(r, "old_")
            assert old in prior[p].values() and r["earlier_rows"] == "|".join(prior[p])
            status = "longer" if current[0] > old[0] else "shorter" if current[0] < old[0] else (
                "same" if current == old else "signs")
            if status == "signs":
                assert current[1:3] == old[1:3] and current[-1] != old[-1]
        else:
            assert set(p) <= ids and not r["earlier_rows"]
            assert not any(v for k, v in r.items() if k.startswith("old_"))
            status = "new"
        assert status == r["change"] and (p not in cross or status == "same")
        revised[p] = status
    assert {p for p in prior if changed.intersection(p)} == prior.keys() & revised.keys()
    assert Counter(revised.values()) == dict(new=3, same=8, longer=6, shorter=1, signs=4)
    print("Distinct pairs", len(prior), "to", len(prior.keys() | revised.keys()), "cross-search", len(cross))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions enabled")
    check()
