"""Check the field ledger against PubMed coverage and optionally compare replay results."""
import argparse
from collections import Counter
import gzip
from pathlib import Path

from screen_other import HERE, PM, pm


def check(run):
    ledger = HERE / "fields.csv"
    assert pm.sha(ledger.read_bytes()) == "53806044dbb5bdfb7f1aa769806479a37865e989bc64989e53980531f5ad3c52"
    rows = list(pm.read(ledger))
    seen = Counter()
    ids = {r["record"]: r["page"] for r in rows}
    assert len(ids) == 274
    received = main = 0
    for cutoff in pm.cutoffs(2072):
        for r in pm.read(PM / str(cutoff) / "coverage.csv"):
            received += int(r["received"])
            main += int(r["abstract"])
            if r["record"] in ids:
                assert r["received"] == "1" and r["abstract"] == "0"
                assert ids.pop(r["record"]) == r["page"]
    assert not ids and (received, main) == (372793, 323863)
    for row in rows:
        seen[row["record"]] += 1
        assert seen[row["record"]] == int(row["node"])
        assert 0 <= int(row["kept"]) <= int(row["sections"])
        assert (row["status"] == "prose") == (int(row["kept"]) > 0)
        assert bool(row["eligible_section"]) == bool(int(row["starts"]))
    assert Counter(seen.values()) == {1: 259, 2: 15}
    assert Counter(r["status"] for r in rows) == dict(prose=252, repeat=1, redirect=29, title=4,
                                                    missing=1, interview_label=1, illustration_legend=1)
    for book, expected in [(False, [201, 186, 152, 105, 47, 7, 45, 47]),
                           (True, [88, 88, 87, 64, 31, 11, 109, 109])]:
        part = [r for r in rows if (r["type"] == "book") == book]

        def count(field, minimum):
            return len({r["record"] for r in part if int(r[field]) >= minimum})

        assert [len(part), count("kept", 0), count("kept", 1), count("max_numbers", 1),
                count("max_numbers", 6), count("starts", 1), sum(int(r["starts"]) for r in part),
                sum(int(r["joined_starts"]) for r in part)] == expected
    pair, = pm.read(HERE / "pairs.csv")
    assert (pair.pop("disposition"), pair["a"], pair["b"]) == (
        "shared_trial", "MED:31418811", "MED:42184315")
    assert (pair["start_a"], pair["start_b"], pair["length"]) == ("24", "24", "10")
    assert any(r["record"] == pair["a"] and r["stream_sha256"] == pair["stream_a"]
               for r in pm.read(pm.FIRST / "streams.csv"))
    assert any(r["record"] == pair["b"] and r["eligible_section"] == "4" for r in rows)
    if run:
        assert (run / "fields.csv").read_bytes() == ledger.read_bytes()
        assert list(pm.read(run / "newpairs.csv")) == [pair]
        assert pm.sha(gzip.decompress((run / "eligible.jsonl.gz").read_bytes())) == (
            "f54b61ae186c8efa3f5a9a602687febb819828ec35a96d23a65cf2b1a6f3e42d")
    print("152 records with secondary prose, 87 book abstracts, one shared trial pair")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path)
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    check(parser.parse_args().run)
