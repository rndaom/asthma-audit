"""Check numerical overlap in frozen PubMed batches using retained XML."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
LAST = HERE.parent / "broad-extra-94000"
sys.path.insert(0, str(LAST))
from screen94 import (CACHE, EARLY, FIRST, OLD, Screen, additional, baseline_streams,
                      check_stop, key, membership, numbers, read, windows, write)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def article_text(article):
    sections = article.findall("MedlineCitation/Article/Abstract/AbstractText")
    return " ".join(" ".join("".join(s.itertext()) for s in sections).split())


def batches(root, stop, out, start, end):
    requested = (root / "requested.txt").read_text().splitlines()[180*start:180*end]
    assert len(requested) == len(set(requested)) <= 180*(end-start)
    assert requested and all(x.isdigit() for x in requested)
    pages = []
    for i in range(start, end):
        check_stop(stop)
        path = root / "xml" / f"{i:05d}.xml.gz"
        meta = json.loads(path.with_suffix(".meta").read_bytes())
        data = path.read_bytes()
        xml = gzip.decompress(data)
        assert sha(data) == meta["sha256"] and sha(xml) == meta["xml_sha256"]
        offset = (i-start)*180
        wanted = requested[offset:offset+180]
        assert meta["start"] == i*180 and meta["count"] == len(wanted)
        assert meta["ids_sha256"] == sha(("\n".join(wanted)+"\n").encode())
        tree = ET.fromstring(xml)
        assert tree.tag == "PubmedArticleSet"
        records = {}
        for a in tree:
            assert a.tag in ("PubmedArticle", "PubmedBookArticle")
            pmid = a.findtext("MedlineCitation/PMID") or a.findtext("BookDocument/PMID")
            assert pmid in wanted and pmid not in records
            records[pmid] = a
        assert len(records) == meta["received"]
        pages.append([i, meta["utc"], len(wanted), len(records), meta["ids_sha256"],
                      sha(data), sha(xml)])
        for pmid in wanted:
            yield i, "MED:"+pmid, records.get(pmid)
    write(out / "pages.csv", "page utc requested received ids_sha256 gzip_sha256 xml_sha256", pages)


def stream_file(out, end):
    return out / str(end) / "eligible.jsonl.gz"


def compare(root, folder, baseline, output, stop, start, end):
    out = output / str(end)
    check_stop(stop)
    out.mkdir(parents=True, exist_ok=True)
    screen = Screen("pubmed")
    coverage = []
    for page, ident, article in batches(root, stop, out, start, end):
        abstract = article_text(article) if article is not None else ""
        values = numbers(abstract)
        hits = list(windows(values))
        coverage.append([ident, page, int(article is not None), int(bool(abstract)),
                         len(values), len(hits)])
        if hits:
            screen.add(ident, values, hits)
    write(out / "coverage.csv", "record page received abstract numbers windows", coverage)
    ids = {r[0] for r in coverage}
    assert len(ids) == len(coverage)
    fingerprint = hashlib.sha256()
    with gzip.open(stream_file(output, end), "wb") as f:
        for ident, values in screen.streams.items():
            line = (json.dumps([ident, values], separators=(",", ":"))+"\n").encode()
            fingerprint.update(line)
            f.write(line)
    for cutoff in cutoffs(end)[:-1]:
        check_stop(stop)
        earlier = HERE / str(cutoff)
        assert ids.isdisjoint(r["record"] for r in read(earlier / "coverage.csv"))
        checksum = hashlib.sha256()
        with gzip.open(stream_file(output, cutoff), "rb") as f:
            for line in f:
                checksum.update(line)
                ident, values = json.loads(line)
                screen.match(ident, values, windows(values), "pubmed")
        assert checksum.hexdigest() == summary(cutoff)["stream_sha256"]
    assert set(membership(ids).values()) == {"broad"}
    assert ids.isdisjoint(r["record"] for r in read(FIRST / "streams.csv"))
    old = {r["record"]: int(r["windows"]) for path in (EARLY / "coverage.csv", OLD / "added.csv")
           for r in read(path)}
    assert len(old) == 89995 and ids.isdisjoint(old)
    tail = {r["record"]: int(r["windows"]) for r in read(LAST / "coverage.csv")}
    assert len(tail) == 3998 and ids.isdisjoint(tail)
    previous = out / "tail"
    previous.mkdir(exist_ok=True)
    for _, row in additional(folder, stop, previous, old):
        ident = key(row)
        values = numbers(row.get("abstractText") or "")
        hits = list(windows(values))
        assert len(hits) == tail.pop(ident)
        screen.match(ident, values, hits, "extra")
    assert not tail
    assert (previous / "repeats.csv").read_bytes() == (LAST / "repeats.csv").read_bytes()
    for entry in baseline_streams(folder, baseline, out, stop, old):
        screen.match(*entry)
    screen.save(out, set())
    for name in ("pages", "coverage"):
        assert sha((out / (name + ".csv")).read_bytes()) == summary(end)[name + "_sha256"]
    assert fingerprint.hexdigest() == summary(end)["stream_sha256"]
    print(len(coverage), "requests", sum(r[2] for r in coverage), "returned",
          sum(r[3] for r in coverage), "abstracts", len(screen.streams), "eligible",
          len(screen.best), "pairs")


def summary(end):
    return next(r for r in read(HERE / "batches.csv") if int(r["through"]) == end)


def cutoffs(end):
    return [int(r["through"]) for r in read(HERE / "batches.csv") if int(r["through"]) <= end]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, required=True)
    cli.add_argument("--folder", type=Path, default=CACHE / "broad-extra")
    cli.add_argument("--baseline", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--through", type=int, required=True)
    cli.add_argument("--resume", action="store_true", help="Use prior verified streams in the output folder")
    cli.add_argument("--stop", type=Path)
    args = cli.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    limits = cutoffs(args.through)
    assert limits and limits[-1] == args.through
    for start, end in zip([0]+limits, limits):
        if args.resume and end < args.through:
            continue
        compare(args.root, args.folder, args.baseline, args.out, args.stop, start, end)
