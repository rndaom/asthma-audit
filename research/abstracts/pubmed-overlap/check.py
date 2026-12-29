"""Verify the frozen PubMed comparison tables, optionally against retained runs."""
import argparse
from collections import Counter
from pathlib import Path
import re

from screen_pm import EARLY, FIRST, HERE, LAST, OLD, read, sha, numbers, windows
from screen94 import PRIOR, digest


def counts(rows):
    return (len(rows), sum(int(r["received"]) for r in rows), sum(int(r["abstract"]) for r in rows),
            sum(int(r["numbers"]) > 0 for r in rows), sum(int(r["numbers"]) >= 6 for r in rows),
            sum(int(r["windows"]) > 0 for r in rows), sum(int(r["windows"]) for r in rows))


def check_coverage(folder, start, end, summary, archive):
    path = folder / "coverage.csv"
    assert sha(path.read_bytes()) == summary["coverage_sha256"]
    rows = list(read(path))
    fields = "requests returned abstracts numeric six eligible starts".split()
    assert counts(rows) == tuple(int(summary[k]) for k in fields)
    ids = {}
    for i, r in enumerate(rows):
        assert re.fullmatch(r"MED:[0-9]+", r["record"])
        assert int(r["page"]) == start + i//180 < end
        n, w = int(r["numbers"]), int(r["windows"])
        assert 0 <= w <= max(n-5, 0)
        assert bool(n) <= int(r["abstract"]) <= int(r["received"]) <= 1
        ids[r["record"]] = n, w
    assert len(ids) == len(rows)
    if end == 120:
        assert counts(rows) == (21600, 21599, 20264, 17433, 12153, 4081, 33186)
        assert [r["record"] for r in rows if r["received"] == "0"] == ["MED:34665448"]
        assert ids["MED:35901227"] == (0, 0)
    if end == 360:
        assert counts(rows) == (43200, 43198, 40378, 34693, 24333, 7568, 62147)
        assert [r["record"] for r in rows if r["received"] == "0"] == ["MED:34701423", "MED:31648663"]
    if archive:
        assert path.read_bytes() == (archive / "coverage.csv").read_bytes()
        assert sha((archive / "pages.csv").read_bytes()) == summary["pages_sha256"]
    return ids


def check_pairs(folder, summary, ids, pools, earlier, seen, archive):
    records = list(read(folder / "records.csv"))
    links = {r["record"]: r["indexed_links"] for r in records}
    assert len(links) == len(records)
    for r in records:
        k = r["record"]
        expected = ("https://pubmed.ncbi.nlm.nih.gov/" + k[4:] + "/" if k.startswith("MED:")
                    else "https://europepmc.org/article/" + k.replace(":", "/"))
        assert r["link"] == expected
    pairs = list(read(folder / "pairs.csv"))
    assert set(links) == {r[k] for r in pairs for k in "ab"}
    counts, cross, sources = Counter(), Counter(), Counter()
    assert len(pairs) == int(summary["pairs"])
    for i, r in enumerate(pairs, 1):
        a, b = r["a"], r["b"]
        assert a < b and (a, b) not in seen and r["previous_pair"] == "0"
        seen.add((a, b))
        assert int(r["pair"]) == i and r["basis"] and (a in ids or b in ids)
        cat = r["disposition"]
        counts[cat] += 1
        if cat == "linked_preprint":
            assert "Preprint of " + a[4:] in links[b] or "Preprint of " + b[4:] in links[a]
        sources.update([r["source_a"], r["source_b"]])
        if "direct" in (r["source_a"], r["source_b"]):
            cross[cat] += 1
        n = int(r["length"])
        assert 4 <= int(r["uncommon"]) <= n and 1 <= int(r["offset"]) <= n-5
        assert re.fullmatch("[0-9a-f]{64}", r["sha256"])
        omit = {"same_doi", "probable_index_copy", "parallel_records", "indexed_update",
                "retracted_record", "pending_review", "unresolved", "indexed_comment",
                "shared_codes", "shared_cutoffs", "withdrawn_update"}
        if folder.name == "1080" and i == 10:
            assert cat == "likely_related" and not r["six_numbers"]
        elif cat == "companion_case" or (folder.name != "120" and cat in omit):
            assert not r["six_numbers"]
        else:
            values = r["six_numbers"].split()
            assert numbers(r["six_numbers"]) == values
            assert list(windows(values)) == [(0, r["six_numbers"])]
            if n == 6:
                assert digest(values) == r["sha256"]
        for k in "ab":
            source, h = r["source_"+k], r["stream_"+k]
            assert re.fullmatch("[0-9a-f]{64}", h)
            length, w = earlier[r[k], h] if source == "first" else pools[source][r[k]]
            assert w and 1 <= int(r["start_"+k]) <= length - n + 1
    assert sum(cross.values()) == int(summary["direct"])
    if folder.name == "120":
        assert counts == dict(short_match=25, linked_preprint=7, likely_related=2,
                              shared_cohort=1, companion_case=1, probable_index_copy=1)
        assert cross == dict(short_match=13, shared_cohort=1)
        assert sources == dict(pubmed=39, extra=20, first=1, direct=14)
    if folder.name == "360":
        assert counts == dict(short_match=63, linked_preprint=7, likely_related=7, parallel_records=3,
                              probable_index_copy=2, same_doi=1)
        assert cross == dict(short_match=25, linked_preprint=2, likely_related=3)
        assert sources == dict(pubmed=98, extra=35, first=3, direct=30)
        assert sum(r["a"] in ids and r["b"] in ids for r in pairs) == 6
    if folder.name == "720":
        assert counts == dict(short_match=71, linked_preprint=13, probable_index_copy=7,
                              likely_related=4, shared_project=3, pending_review=2, unresolved=1,
                              same_doi=1, parallel_records=1, indexed_update=1, retracted_record=1)
        assert cross == dict(short_match=33, shared_project=2, likely_related=2, linked_preprint=1)
        assert sources == dict(pubmed=124, direct=38, extra=44, first=4)
        assert sum(r["a"] in ids and r["b"] in ids for r in pairs) == 5
        assert "RetractionIn 38701325" in links["MED:38457536"]
    if folder.name == "1080":
        assert counts == dict(short_match=80, parallel_records=4, linked_preprint=3,
                              indexed_update=2, unresolved=2, indexed_comment=1, likely_related=1,
                              probable_index_copy=1, shared_project=1)
        assert cross == dict(short_match=24, indexed_comment=1)
        assert sources == dict(pubmed=141, direct=25, extra=18, first=6)
        assert sum(r["a"] in ids and r["b"] in ids for r in pairs) == 10
        assert "CommentOn 24718923" in links["MED:25055075"]
    if folder.name == "1440":
        assert counts == dict(short_match=84, indexed_update=11, parallel_records=5,
                              likely_related=1, shared_project=1, shared_codes=1,
                              attributed_result=1, same_doi=1, linked_preprint=1)
        assert cross == dict(short_match=18, likely_related=1)
        assert sources == dict(pubmed=176, direct=19, extra=16, first=1)
        assert sum(r["a"] in ids and r["b"] in ids for r in pairs) == 10
    if folder.name == "1800":
        assert counts == dict(short_match=58, indexed_update=16, likely_related=6, shared_cutoffs=3,
                              shared_cohort=1, parallel_records=1, same_doi=1, attributed_result=1)
        assert cross == dict(short_match=16)
        assert sources == dict(pubmed=135, extra=20, direct=16, first=3)
        assert sum(r["a"] in ids and r["b"] in ids for r in pairs) == 15
    if folder.name == "2072":
        assert counts == dict(short_match=15, indexed_update=4, likely_related=2, shared_project=2,
                              parallel_records=1, indexed_comment=1, withdrawn_update=1)
        assert cross == dict(short_match=6)
        assert sources == dict(pubmed=43, direct=6, extra=2, first=1)
        assert sum(r["a"] in ids and r["b"] in ids for r in pairs) == 0
    if archive:
        results = list(read(archive / "newpairs.csv"))
        assert len(pairs) == len(results)
        for actual, expected in zip(pairs, results):
            if not actual["six_numbers"]:
                expected["six_numbers"] = ""
            assert all(actual[k] == v for k, v in expected.items())
    print(folder.name, len(ids), "requests,", len(pairs), "pairs,", sum(cross.values()), "direct")


def verify(run):
    pools = {"direct": {}, "date": {}, "extra": {}, "pubmed": {}}
    for r in read(PRIOR / "coverage.csv"):
        if int(r["windows"]):
            group = "date" if r["page"] == "date" else "direct"
            pools[group][r["record"]] = int(r["numbers"]), int(r["windows"])
    for path in (EARLY / "coverage.csv", OLD / "added.csv", LAST / "coverage.csv"):
        for r in read(path):
            pools["extra"][r["record"]] = int(r["numbers"]), int(r["windows"])
    earlier = {(r["record"], r["stream_sha256"]): (int(r["numbers"]), int(r["windows"]))
               for r in read(FIRST / "streams.csv")}
    seen, start = set(), 0
    for summary in read(HERE / "batches.csv"):
        end = int(summary["through"])
        assert end > start
        folder = HERE / str(end)
        archive = run / str(end) if run else None
        ids = check_coverage(folder, start, end, summary, archive)
        assert all(ids.keys().isdisjoint(pool) for pool in pools.values())
        assert ids.keys().isdisjoint(k for k, _ in earlier)
        pools["pubmed"].update(ids)
        check_pairs(folder, summary, ids, pools, earlier, seen, archive)
        start = end
    if start == 2072:
        assert len(seen) == 539 and len({key for pair in seen for key in pair}) == 935
        assert len(pools["pubmed"]) == 372798
        request_bytes = "".join(key[4:] + "\n" for key in pools["pubmed"]).encode()
        assert sha(request_bytes) == "6ec6dcf576b738f58cbac34c4353e7b565bbd207a3a18e387dedc7c2350b8bdc"
    assert start >= 120


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    verify(args.run)
