"""Compare pages 90–93 to one another and the earlier frozen searches."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "broad-extra-90000"
sys.path.insert(0, str(OLD))
from screen90 import (CACHE, EARLY, FIRST, PRIOR, check_stop, core, digest, extend,
                      key, membership, numbers, read, uncommon, windows, write)


def additional(folder, stop, out, old):
    assert hashlib.sha256((HERE / "pages.csv").read_bytes()).hexdigest() == (
        "f59ce3205a5cbf8e0687db8f9ea0eae81f94a23e413c0de482897a1a2893b6e2")
    cursor = json.loads((folder / "00089.json.meta").read_bytes())["next"]
    seen, repeats = {}, []
    for i, ref in enumerate(read(HERE / "pages.csv"), 90):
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
        for position, row in enumerate(rows, 1):
            ident = key(row)
            assert ident not in old
            if ident in seen:
                page, pos = seen[ident]
                with gzip.open(folder / f"{page:05d}.json.gz") as f:
                    assert json.load(f)[pos - 1] == row
                repeats.append([ident, page, pos, i, position, ""])
                continue
            seen[ident] = i, position
            yield i, row
        assert len(old) + len(seen) == int(ref["cumulative"])
    assert len(seen) == 3998 and len(repeats) == 2
    write(out / "repeats.csv", "record first_page first_row later_page later_row changed_fields", repeats)


class Screen:
    def __init__(self, label):
        self.label = label
        self.index = defaultdict(list)
        self.streams = {}
        self.best = {}

    def add(self, ident, values, hits):
        self.match(ident, values, hits, self.label)
        self.streams[ident] = values
        for i, w in hits:
            self.index[w].append((ident, i))

    def match(self, ident, values, hits, source):
        for i, w in hits:
            for other, j in self.index.get(w, ()):
                if ident == other:
                    continue
                a, b = sorted((ident, other))
                x, y, u, v = values, self.streams[other], i, j
                if a != ident:
                    x, y, u, v = y, x, v, u
                length, u, v = extend(x, y, u, v)
                rank = (-length, u, v, source, ident, digest(x), digest(y))
                if (a, b) not in self.best or rank < self.best[a, b][0]:
                    run = x[u:u + length]
                    assert run == y[v:v + length]
                    self.best[a, b] = rank, run

    def save(self, out, known):
        rows = []
        for (a, b), ((negative, i, j, source, ident, sha_a, sha_b), run) in sorted(self.best.items()):
            sa = source if ident == a else self.label
            sb = source if ident == b else self.label
            pos, example = next(windows(run))
            rows.append([a, b, sa, sb, sha_a, sha_b, i + 1, j + 1, -negative,
                         len(set(filter(uncommon, run))), digest(run), int((a, b) in known),
                         pos + 1, example])
        write(out / "newpairs.csv", "a b source_a source_b stream_a stream_b start_a start_b "
              "length uncommon sha256 previous_pair offset six_numbers", rows)


def baseline_streams(folder, baseline, out, stop, old):
    previous = out / "previous"
    previous.mkdir(exist_ok=True)
    for _, r in core(folder, stop, previous):
        ident = key(r)
        expected = old.pop(ident)
        if expected:
            values = numbers(r["abstractText"])
            hits = list(windows(values))
            assert len(hits) == expected
            yield ident, values, hits, "extra"
    assert not old
    assert (previous / "repeats.csv").read_bytes() == (OLD / "repeats.csv").read_bytes()
    counts = Counter()
    fingerprint = hashlib.sha256()
    with gzip.open(baseline, "rb") as f:
        for line in f:
            fingerprint.update(line)
            source, ident, values = json.loads(line)
            counts[source] += 1
            if not counts[source] % 1000:
                check_stop(stop)
            yield ident, values, windows(values), source
    assert fingerprint.hexdigest() == "62ff4fdc602b20bd7cbe165f54c0ec7e699e3876d81b879bab11790051973abb"
    assert counts == {"first": 2983, "direct": 22292, "date": 11}

def compare(folder, baseline, out, stop):
    check_stop(stop)
    out.mkdir(parents=True, exist_ok=True)
    old = {r["record"]: int(r["windows"]) for path in (EARLY / "coverage.csv", OLD / "added.csv")
           for r in read(path)}
    assert len(old) == 89995
    earlier = defaultdict(set)
    for r in read(FIRST / "streams.csv"):
        earlier[r["record"]].add(r["stream_sha256"])
    known = {tuple(sorted((r["a"], r["b"]))) for root in (FIRST, PRIOR, EARLY, OLD)
             for r in read(root / "pairs.csv")}
    screen = Screen("extra")
    coverage = []
    for page, r in additional(folder, stop, out, old):
        ident = key(r)
        abstract = r.get("abstractText") or ""
        values = numbers(abstract)
        hits = list(windows(values))
        prior = earlier.get(ident)
        repeat = ("same" if digest(values) in prior else "different") if prior else ""
        coverage.append([ident, page, int(bool(abstract.strip())), len(values), len(hits), repeat])
        if hits:
            screen.add(ident, values, hits)
    origin = membership({r[0] for r in coverage})
    for row in coverage:
        row.append(origin[row[0]])
    write(out / "coverage.csv", "record page abstract numbers windows first_stream origin", coverage)
    for entry in baseline_streams(folder, baseline, out, stop, old):
        screen.match(*entry)
    screen.save(out, known)
    print(dict(Counter(origin.values())), len(screen.streams), "eligible", len(screen.best), "pairs")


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
