"""Extend the earlier comparison to 90 frozen pages, retaining the first row per ID."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
EARLY = HERE.parent / "broad-extra-overlap"
sys.path.insert(0, str(EARLY))
from compare import (CACHE, FIRST, PRIOR, check_stop, digest, extend, key, membership,
                     numbers, read, uncommon, windows, write)


def core(folder, stop, out):
    assert hashlib.sha256((HERE / "pages.csv").read_bytes()).hexdigest() == (
        "84a534ca19f3fabf323c4d39d6fce5a8c97a7f891c5e0ddf5645400a4548a7ab")
    cursor, seen, repeats = "*", {}, []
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
        for position, r in enumerate(rows, 1):
            ident = key(r)
            if ident in seen:
                page, pos = seen[ident]
                with gzip.open(folder / f"{page:05d}.json.gz") as f:
                    old = json.load(f)[pos - 1]
                assert key(old) == ident
                changed = sorted(k for k in old.keys() | r.keys()
                                 if k not in old or k not in r or old[k] != r[k])
                repeats.append([ident, page, pos, i, position, "|".join(changed)])
                continue
            seen[ident] = i, position
            yield i, r
        assert len(seen) == int(ref["cumulative"])
    assert len(seen) == 89995 and len(repeats) == 5
    write(out / "repeats.csv", "record first_page first_row later_page later_row changed_fields", repeats)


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

    for page, r in core(folder, stop, out):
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
    for row in coverage:
        row.append(origin[row[0]])
    assert [list(map(str, row)) for row in coverage[:25000]] == [
        list(r.values()) for r in read(EARLY / "coverage.csv")]
    write(out / "added.csv", "record page abstract numbers windows first_stream origin", coverage[25000:])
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
    earlier_pairs = {(r["a"], r["b"]): r for r in read(EARLY / "pairs.csv")}
    rows, tied = [], []
    columns = ("a b source_a source_b stream_a stream_b start_a start_b length uncommon "
               "sha256 previous_pair offset six_numbers")
    for (a, b), ((negative, i, j, source, ident, sha_a, sha_b), distinct, sha) in sorted(best.items()):
        sa = source if ident == a else "extra"
        sb = source if ident == b else "extra"
        fields = [a, b, sa, sb, sha_a, sha_b, i + 1, j + 1, -negative, distinct, sha,
                  int((a, b) in seen_pairs)]
        run = streams[a][i:i - negative] if sa == "extra" else streams[b][j:j - negative]
        assert digest(run) == sha
        pos, example = next(windows(run))
        fields.extend((pos + 1, example))
        old = earlier_pairs.pop((a, b), None)
        if old:
            assert all(old[name] == str(value) for name, value in zip(columns.split()[4:], fields[4:]))
            if (sa, sb) != (old["source_a"], old["source_b"]):
                tied.append(int(old["pair"]))
            continue
        rows.append(fields)
    assert not earlier_pairs and sorted(tied) == [6, 12, 15, 24]
    write(out / "newpairs.csv", columns, rows)
    print(dict(Counter(origin.values())), len(streams), "eligible", len(best), "pairs",
          len(rows), "outside the first 25 pages")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--folder", type=Path, default=CACHE / "broad-extra")
    cli.add_argument("--baseline", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--stop", type=Path)
    args = cli.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    compare(args.folder, args.baseline, args.out, args.stop)
