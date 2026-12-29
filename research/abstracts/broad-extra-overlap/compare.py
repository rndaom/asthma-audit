"""Check a frozen set of additional Europe PMC abstracts against earlier screens."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
FIRST = HERE.parent / "broad-number-overlap"
sys.path.insert(0, str(FIRST))
from screen import (ADDITIONS, CACHE, PRIOR, ROOT, cached, check_stop, digest, extend,
                    key, numbers, pages, read, uncommon, windows, write)


def previous(manifest, extra, dest, stop):
    want = {(r["record"], r["stream_sha256"]): int(r["windows"])
            for r in read(FIRST / "streams.csv") if int(r["windows"])}
    data = cached(manifest, stop)
    with gzip.open(dest, "wt") as output:
        for row in read(FIRST / "streams.csv"):
            ident, sha = row["record"], row["stream_sha256"]
            if (ident, sha) not in want:
                continue
            for _, _, _, values in data.get(ident, []) + data.get(row["pmcid"], []):
                if digest(values) == sha:
                    assert len(list(windows(values))) == want.pop((ident, sha))
                    print(json.dumps(["first", ident, values]), file=output)
                    break
        assert not want
        del data
        want = {r["record"]: int(r["windows"]) for r in read(PRIOR / "coverage.csv")
                if int(r["windows"])}
        for page, records in pages(CACHE / "direct", extra, stop):
            for r in records:
                ident = key(r)
                if ident in want:
                    values = numbers(r["abstractText"])
                    assert len(list(windows(values))) == want.pop(ident)
                    print(json.dumps(["date" if page == "date" else "direct", ident, values]),
                          file=output)
        assert not want


def core(folder, stop):
    cursor, seen = "*", set()
    for i, ref in enumerate(read(HERE / "pages.csv")):
        check_stop(stop)
        meta = (folder / f"{i:05d}.json.meta").read_bytes()
        data = (folder / f"{i:05d}.json.gz").read_bytes()
        assert hashlib.sha256(data).hexdigest() == ref["gzip_sha256"]
        assert hashlib.sha256(meta).hexdigest() == ref["meta_sha256"]
        info = json.loads(meta)
        assert int(ref["page"]) == i and info["cursor"] == cursor and info["observed"] == ref["utc"]
        cursor = info["next"]
        rows = json.loads(gzip.decompress(data))
        assert len(rows) == info["n"] == int(ref["count"])
        assert sum(bool(r.get("abstractText")) for r in rows) == int(ref["abstract_rows"])
        for r in rows:
            assert key(r) not in seen
            seen.add(key(r))
            yield i, r
        assert len(seen) == int(ref["cumulative"])
    assert len(seen) == 25000


def membership(ids):
    origin = {}
    for r in read(PRIOR / "coverage.csv"):
        if r["record"] in ids:
            origin[r["record"]] = "date" if r["page"] == "date" else "direct"
    for path in sorted((ROOT / "data/broad").glob("index-*.csv")):
        with path.open(newline="") as stream:
            for row in csv.reader(stream):
                ident = row[0] + ":" + row[1]
                if ident in ids:
                    origin.setdefault(ident, "broad")
    return {ident: origin.get(ident, "additional") for ident in ids}


def compare(folder, baseline, out, stop):
    check_stop(stop)
    out.mkdir(parents=True, exist_ok=True)
    earlier = defaultdict(set)
    for r in read(FIRST / "streams.csv"):
        earlier[r["record"]].add(r["stream_sha256"])
    seen_pairs = {tuple(sorted((r["a"], r["b"]))) for root in (FIRST, PRIOR)
                  for r in read(root / "pairs.csv")}
    index, streams, best, coverage = defaultdict(list), {}, {}, []

    def match(ident, values, hits, source):
        for i, w in hits:
            for other, j in index.get(w, ()):
                if ident == other:
                    continue
                a, b = sorted((ident, other))
                x, y, u, v = values, streams[other], i, j
                if a != ident:
                    x, y, u, v = y, x, v, u
                length, u, v = extend(x, y, u, v)
                rank = (-length, u, v, source, ident, digest(x), digest(y))
                if (a, b) not in best or rank < best[a, b][0]:
                    run = x[u:u + length]
                    assert run == y[v:v + length]
                    best[a, b] = rank, len(set(filter(uncommon, run))), digest(run)

    for page, r in core(folder, stop):
        ident = key(r)
        abstract = r.get("abstractText") or ""
        values = numbers(abstract)
        hits = list(windows(values))
        sha = digest(values)
        prior = earlier.get(ident)
        repeat = ("same" if sha in prior else "different") if prior else ""
        coverage.append([ident, page, int(bool(abstract.strip())), len(values), len(hits), repeat])
        if hits:
            match(ident, values, hits, "extra")
            streams[ident] = values
            for i, w in hits:
                index[w].append((ident, i))
    origin = membership({r[0] for r in coverage})
    write(out / "coverage.csv", "record page abstract numbers windows first_stream origin",
          (r + [origin[r[0]]] for r in coverage))
    counts = Counter()
    fingerprint = hashlib.sha256()
    with gzip.open(baseline, "rb") as f:
        for line in f:
            fingerprint.update(line)
            source, ident, values = json.loads(line)
            counts[source] += 1
            if not counts[source] % 1000:
                check_stop(stop)
            match(ident, values, windows(values), source)
    assert fingerprint.hexdigest() == "62ff4fdc602b20bd7cbe165f54c0ec7e699e3876d81b879bab11790051973abb"
    assert counts == {"first": 2983, "direct": 22292, "date": 11}
    rows = []
    for (a, b), ((negative, i, j, source, ident, sha_a, sha_b), distinct, sha) in sorted(best.items()):
        sa = source if ident == a else "extra"
        sb = source if ident == b else "extra"
        rows.append([a, b, sa, sb, sha_a, sha_b, i + 1, j + 1, -negative, distinct, sha,
                     int((a, b) in seen_pairs)])
    write(out / "matches.csv", "a b source_a source_b stream_a stream_b start_a start_b length uncommon sha256 previous_pair", rows)
    print(dict(Counter(origin.values())), len(streams), "eligible", len(rows), "pairs")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--manifest", type=Path, help="Rebuild the private baseline from prior sources")
    cli.add_argument("--extra", type=Path, default=ADDITIONS, help="Earlier date lookup")
    cli.add_argument("--folder", type=Path, default=CACHE / "broad-extra")
    cli.add_argument("--baseline", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--stop", type=Path)
    args = cli.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    if args.manifest:
        previous(args.manifest, args.extra, args.baseline, args.stop)
    compare(args.folder, args.baseline, args.out, args.stop)
