"""Compare cached broad-only abstracts with one another and the earlier search."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "number-overlap"
sys.path.insert(0, str(PRIOR))
from scan import ADDITIONS, CACHE, ROOT, extend, key, numbers, pages, uncommon, windows


def read(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f, strict=True)


def write(path, fields, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def check_stop(stop):
    if stop and stop.exists():
        raise SystemExit("Stopped")


def digest(values):
    return hashlib.sha256(" ".join(values).encode()).hexdigest()


def text(node):
    return " ".join("".join(node.itertext()).split())


def extract(kind, raw):
    if kind in ("links", "core"):
        records = (json.loads(gzip.decompress(raw)) if kind == "links" else
                   json.loads(raw)["resultList"]["result"])
        for r in records:
            if r.get("abstractText"):
                yield key(r), 1, r["abstractText"]
        return
    assert b"<!ENTITY" not in raw
    root = ET.fromstring(raw)
    if kind == "pubmed":
        for article in root.findall("./PubmedArticle/MedlineCitation"):
            nodes = article.findall("./Article/Abstract/AbstractText")
            yield "MED:" + article.findtext("PMID", ""), 1, " ".join(map(text, nodes))
        return
    assert kind == "jats"
    articles = [root] if root.tag == "article" else root.findall("./article")
    for article in articles:
        meta = article.find("./front/article-meta")
        if meta is None:
            continue
        ids = {"PMC" + text(n).removeprefix("PMC") for n in meta.findall("article-id")
               if n.get("pub-id-type") in ("pmc", "pmcid")}
        if len(ids) != 1:
            continue
        pmcid = ids.pop()
        if re.fullmatch(r"PMC[0-9]+", pmcid):
            for pos, node in enumerate(meta.findall("abstract"), 1):
                yield pmcid, pos, text(node)


def sources(manifest):
    for i in range(12):
        path = CACHE / "links" / f"{i:05d}.json.gz"
        yield "links", path, ""
    expected = Counter((r["kind"], r["sha256"]) for r in read(HERE / "sources.csv"))
    files = list(read(manifest))
    assert Counter((r["kind"], r["sha256"]) for r in files) == expected
    for row in files:
        yield row["kind"], Path(row["file"]), row["sha256"]


def cached(manifest, stop):
    by_id = defaultdict(list)
    counts = Counter()
    for kind, path, expected in sources(manifest):
        check_stop(stop)
        raw = path.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        assert not expected or expected == sha, path
        try:
            entries = list(extract(kind, raw))
        except ET.ParseError:
            counts["invalid XML"] += 1
            continue
        counts[kind] += 1
        for ident, pos, abstract in entries:
            if abstract.strip():
                by_id[ident].append((kind, sha, pos, numbers(abstract)))
    print("Files", dict(counts), flush=True)
    return by_id


def broad(by_id, out):
    old = {r["record"] for r in read(PRIOR / "coverage.csv")}
    priority = {k: i for i, k in enumerate(["links", "core", "pubmed", "jats"])}
    counts = []
    for path in sorted((ROOT / "data/broad").glob("index-*.csv")):
        total = previous = available = eligible = 0
        for r in read(path):
            total += 1
            ident = key(r)
            if ident in old:
                previous += 1
                continue
            candidates = by_id.get(ident, []) + by_id.get(r["pmcid"], [])
            if not candidates:
                continue
            available += 1
            found = False
            seen = set()
            for kind, sha, pos, values in sorted(candidates,
                                                key=lambda t: (priority[t[0]], t[1], t[2])):
                signature = digest(values)
                if signature in seen:
                    continue
                seen.add(signature)
                hits = list(windows(values))
                found |= bool(hits)
                yield ident, r, kind, sha, pos, signature, values, hits
            eligible += int(found)
        counts.append([path.stem, total, previous, total - previous, available, eligible])
    assert sum(c[1] for c in counts) == 733039 and sum(c[3] for c in counts) == 509346
    write(out / "scope.csv", "index total direct broad_only available eligible", counts)


def scan(args):
    check_stop(args.stop)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    by_id = cached(args.manifest, args.stop)
    index = defaultdict(list)
    stored = {}
    variants = []
    matches = {}

    def compare(a, signature, values, hits, group):
        for i, window in hits:
            for b, other, j in index.get(window, ()):
                if a == b:
                    continue
                length, left, right = extend(values, stored[b, other], i, j)
                rank = (-length, left, right, signature, other)
                pair = group, a, b
                if pair not in matches or rank < matches[pair][0]:
                    run = values[left:left + length]
                    assert run == stored[b, other][right:right + length]
                    matches[pair] = (rank, len(set(filter(uncommon, run))), digest(run))

    inputs = sorted(broad(by_id, out), key=lambda t: t[0], reverse=True)
    for a, r, kind, sha, pos, signature, values, hits in inputs:
        variants.append([a, r["pmcid"], kind, sha, pos, signature, len(values), len(hits)])
        if hits:
            compare(a, signature, values, hits, "broad")
            stored[a, signature] = values
            for i, window in hits:
                index[window].append((a, signature, i))
    del by_id, inputs
    write(out / "streams.csv", "record pmcid kind source_sha256 section stream_sha256 numbers windows",
          sorted(variants))
    eligible = {r["record"] for r in read(PRIOR / "coverage.csv") if int(r["windows"])}
    for page, rows in pages(args.direct, args.extra, args.stop):
        check_stop(args.stop)
        for row in rows:
            a = key(row)
            if a in eligible:
                eligible.remove(a)
                values = numbers(row["abstractText"])
                compare(a, digest(values), values, windows(values), "date" if page == "date" else "direct")
    assert not eligible
    results = []
    for (group, a, b), ((negative, i, j, sa, sb), unusual, sha) in sorted(matches.items()):
        results.append([group, a, b, sa, sb, i + 1, j + 1, -negative, unusual, sha])
    write(out / "matches.csv", "scope a b stream_a stream_b start_a start_b length uncommon sha256", results)
    print(len(variants), "streams", len(stored), "eligible", len(matches), "pairs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True, help="Local source paths and digests")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--direct", type=Path, default=CACHE / "direct")
    parser.add_argument("--extra", type=Path, default=ADDITIONS)
    parser.add_argument("--stop", type=Path)
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    scan(parser.parse_args())
