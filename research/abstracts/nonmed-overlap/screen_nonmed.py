"""Compare new non-MED texts to one another and the frozen numerical sequences."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pubmed-other"))
from screen_other import pm, prior
from scan import ROOT, date_ids
from screen import digest


def records(folder, out, stop):
    cursor, pages, seen = "*", [], set()
    for i in range(14):
        pm.check_stop(stop)
        raw = (folder / f"{i:05}.json.gz").read_bytes()
        meta = (folder / f"{i:05}.json.meta").read_bytes()
        info = json.loads(meta)
        data = json.loads(gzip.decompress(raw))
        assert info["total"] == 12255 and info["cursor"] == cursor
        cursor = info["next"]
        assert len(data) == info["n"] and bool(data) == (i < 13)
        pages.append([i, info["observed"], len(data), len(data), pm.sha(raw), pm.sha(meta)])
        for pos, row in enumerate(data, 1):
            ident = pm.key(row)
            assert ident not in seen and row["source"] != "MED" and row["abstractText"].strip()
            seen.add(ident)
            yield ident, i, pos, row["abstractText"]
    assert len(seen) == 12255 and cursor is None
    pm.write(out / "pages.csv", "page utc n abstracts gzip meta", pages)
    assert pm.sha((out / "pages.csv").read_bytes()) == "02c376846298f3b134ba118411081abb8be01b60d228814aa79e79e8adbf719d"


def universe():
    broad = {pm.key(r) for path in sorted((ROOT / "data/broad").glob("index-*.csv"))
             for r in pm.read(path) if r["source"] != "MED"}
    dates = {a + ":" + b for a, b in date_ids()}
    direct = set()
    observed = set()
    for r in pm.read(pm.FIRST.parent / "number-overlap/coverage.csv"):
        if r["page"] == "date":
            observed.add(r["record"])
        elif not r["record"].startswith("MED:"):
            direct.add(r["record"])
    assert observed == dates and len(dates) == 53 and broad.isdisjoint(dates)
    assert len(broad) == 58339 and len(broad - direct) == 38036
    return broad - direct, direct | dates


def earlier(core, stop):
    signatures = defaultdict(set)
    for r in pm.read(pm.FIRST / "streams.csv"):
        if not r["record"].startswith("MED:"):
            signatures[r["record"]].add(r["stream_sha256"])
    positions = defaultdict(dict)
    for path in (pm.EARLY / "coverage.csv", pm.OLD / "added.csv", pm.LAST / "coverage.csv"):
        for r in pm.read(path):
            if not r["record"].startswith("MED:") and r["abstract"] == "1":
                positions[int(r["page"])][r["record"]] = int(r["windows"])
    for i, wanted in positions.items():
        pm.check_stop(stop)
        for r in json.loads(gzip.decompress((core / f"{i:05}.json.gz").read_bytes())):
            ident = pm.key(r)
            if ident in wanted:
                values = pm.numbers(r["abstractText"])
                assert len(list(pm.windows(values))) == wanted.pop(ident)
                signatures[ident].add(digest(values))
        assert not wanted
    return signatures


def compare(args):
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    broad, skip = universe()
    covered = earlier(args.core, args.stop)
    assert len(broad.intersection(covered)) == 2403
    screen = pm.Screen("nonmed")
    rows = []
    for ident, page, pos, text in records(args.folder, out, args.stop):
        assert ident not in skip
        origin = "broad_only" if ident in broad else "outside"
        values = pm.numbers(text)
        hits = list(pm.windows(values))
        status = "repeat" if ident in covered else "new"
        if status == "repeat":
            assert digest(values) in covered[ident]
        elif hits:
            screen.add(ident, values, hits)
        rows.append([ident, page, pos, origin, status, len(values), len(hits)])
    pm.write(out / "coverage.csv", "record page row origin stream numbers windows", rows)
    other = gzip.decompress((args.other / "eligible.jsonl.gz").read_bytes())
    assert pm.sha(other) == "f54b61ae186c8efa3f5a9a602687febb819828ec35a96d23a65cf2b1a6f3e42d"
    for line in other.splitlines():
        ident, values = json.loads(line)
        screen.match(ident, values, pm.windows(values), "other")
    for ident, values, hits, source in prior(args.core, args.baseline, args.runs, out, args.stop):
        assert ident not in screen.streams
        screen.match(ident, values, hits, source)
    screen.save(out, set())
    print(dict(Counter((r[3], r[4]) for r in rows)), len(screen.streams), "eligible,", len(screen.best), "pairs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("folder", "core", "baseline", "runs", "other", "out", "stop"):
        parser.add_argument("--" + arg, type=Path, required=arg != "stop")
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    compare(parser.parse_args())
