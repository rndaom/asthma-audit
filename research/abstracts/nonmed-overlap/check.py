"""Verify source membership, coverage, link classifications and replay results."""
import argparse
from collections import Counter
from pathlib import Path
from screen_nonmed import HERE, pm

def check(run):
    manifest = list(pm.read(HERE.parent / "nonmed-coverage/records.csv"))
    coverage = list(pm.read(HERE / "coverage.csv"))
    assert pm.sha((HERE / "coverage.csv").read_bytes()) == "3b7b9a5ea516bfc65c060f15687bb026fc11d6f8687191e8c234ae6def14b82f"
    assert len(coverage) == len(manifest) == 12255
    for row, other in zip(coverage, manifest):
        assert (row["record"], row["page"], row["row"], row["origin"], row["stream"] == "repeat") == (
            other["record"], other["page"], other["position"], other["membership"], other["earlier_text"] == "1")
    new = {r["record"] for r in coverage if r["stream"] == "new" and int(r["windows"])}
    assert len(new) == 1614
    pairs = list(pm.read(HERE / "pairs.csv"))
    ids = list(pm.read(HERE / "records.csv"))
    records = {r["record"]: r for r in ids}
    assert len(pairs) == len({(r["a"], r["b"]) for r in pairs}) == 658
    assert len(records) == len(ids) == 1233 and set(records) == {r[k] for r in pairs for k in "ab"}
    assert sum(bool(r["erratum_in"]) for r in ids) == 13
    assert Counter(r["disposition"] for r in pairs) == dict(
        indexed_preprint=435, related_lead=145, related_preprints=36, same_target=16,
        short_match=13, related_abstract=7, parallel_index=2, parallel_reports=2, shared_method=1, unresolved=1)
    assert [r["pair"] for r in pairs if "direct" in (r["source_a"], r["source_b"])] == ["7", "280"]
    for i, r in enumerate(pairs, 1):
        assert r["a"] < r["b"] and r["pair"] == str(i) and r["basis"]
        for k in "ab":
            assert (r[k] in new) == (r["source_" + k] == "nonmed")
        assert {r["a"], r["b"]} & new
        a, b = records[r["a"]], records[r["b"]]
        assert (r["disposition"] == "indexed_preprint") == (b["preprint_of"] == r["a"])
        assert (r["disposition"] == "same_target") == bool(a["preprint_of"] and a["preprint_of"] == b["preprint_of"])
        assert int(r["same_doi"]) == bool(a["doi"] and a["doi"].lower() == b["doi"].lower())
    if run:
        assert (HERE / "coverage.csv").read_bytes() == (run / "coverage.csv").read_bytes()
        matches = list(pm.read(run / "newpairs.csv"))
        assert len(matches) == len(pairs)
        for r, candidate in zip(pairs, matches):
            assert all(r[k] == v for k, v in candidate.items() if k not in {"previous_pair", "offset", "six_numbers"})
    print("12,255 records, 1,614 eligible additions, 658 new pairs")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run", type=Path)
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    check(cli.parse_args().run)
