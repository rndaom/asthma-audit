"""Reconcile the complementary MED inventory and optionally replay retained sources."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
FIRST = BASE / "broad-number-overlap"
QUEUES = ("pubmed-coverage", "pubmed-recheck")
COLUMNS = ("extra", "trial", "core", "pubmed")
EP = set(COLUMNS[:3])


def read(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f, strict=True)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def scope():
    skip = {r["record"][4:] for r in read(BASE / "number-overlap/coverage.csv")
            if r["record"].startswith("MED:") and r["page"] != "date"}
    assert len(skip) == 203394
    for i, folder in enumerate(QUEUES):
        files = [BASE / "pubmed-recheck-overlap/coverage.csv"]
        if not i:
            pm = BASE / "pubmed-overlap"
            files = [pm / r["through"] / "coverage.csv" for r in read(pm / "batches.csv")]
        h = hashlib.sha256()
        for path in files:
            for r in read(path):
                k = r["record"][4:]
                assert k.isdigit() and k not in skip
                skip.add(k)
                h.update((k + "\n").encode())
        assert h.hexdigest() == json.loads((BASE / folder / "summary.json").read_bytes())["queue_sha256"]
    keys = []
    for path in sorted((BASE.parents[1] / "data/broad").glob("index-*.csv")):
        for r in read(path):
            if r["source"] == "MED" and r["id"] not in skip:
                keys.append(r["id"])
    assert len(keys) == len(set(keys)) == 92320
    assert digest("".join(k+"\n" for k in sorted(keys)).encode()) == (
        "9326162cace3c84572245caf56201ad82936293ab39cf400f26d2e0dd1ca5fa4")
    return keys


def table(name, keys):
    out = {}
    for r in read(HERE / (name + ".csv")):
        k = tuple(r[field] for field in keys)
        assert k not in out and all(r[c] in {"0", "1"} for c in COLUMNS)
        out[k] = {c for c in COLUMNS if r[c] == "1"}
    return out


def check():
    ids = scope()
    sources = {k: v for (k,), v in table("coverage", ["pmid"]).items()}
    assert list(sources) == ids
    assert [sum(c in v for v in sources.values()) for c in COLUMNS] == [83700, 8351, 38, 2832]
    assert Counter((bool(v & EP), "pubmed" in v) for v in sources.values()) == {
        (True, False): 89056, (True, True): 1230, (False, True): 1602, (False, False): 432}
    links = table("links", ["pmid", "relation", "other_pmid"])
    refs = table("unkeyed", ["pmid", "relation", "reference"])
    missing = defaultdict(set)
    for (k, t, ref), src in refs.items():
        assert ref and src
        missing[k, t, ""].update(src)
    assert len(refs) == 59 and len(missing) == 56
    assert missing == {p: v for p, v in links.items() if not p[2]}
    assert all(src and src <= sources[k] and (not x or x.isdigit()) for (k, t, x), src in links.items())
    ep = {p for p, v in links.items() if v & EP}
    pm = {p for p, v in links.items() if "pubmed" in v}
    assert (len(ep), len(pm), len(ep & pm), len(links)) == (1506, 1505, 306, 2705)
    assert len({k for k, _, _ in links}) == 2516
    assert {p for p in pm - ep if sources[p[0]] & EP} == {
        ("40861015", "ErratumFor", ""), ("42703602", "ErratumFor", "")}
    totals = Counter(t for _, t, _ in links)
    assert totals == dict(ErratumIn=1594, ErratumFor=367, RetractionIn=688, RetractionOf=18,
                          ExpressionOfConcernIn=36, RetractedandRepublishedFrom=2)
    print("Relation, Europe PMC, PubMed, both, union")
    for t in sorted(totals):
        print(t, *(sum(p[1] == t for p in group) for group in (ep, pm, ep & pm)), totals[t])
    print(len(ids), "records,", len(links), "links,", len(missing), "blank partner IDs")
    return sources, links, refs


def replay(args, expected):
    def stop():
        if args.stop and args.stop.exists():
            raise SystemExit("Stopped")

    types = {s.lower(): s for s in ("ErratumIn ErratumFor ExpressionOfConcernIn ExpressionOfConcernFor "
                                   "RetractionIn RetractionOf RetractedandRepublishedIn "
                                   "RetractedandRepublishedFrom PartialRetractionIn PartialRetractionOf").split()}
    sources = {k: set() for k in expected[0]}
    links, refs = defaultdict(set), defaultdict(set)

    def add(k, source, label, other, ref):
        t = types.get(label.lower().replace(" ", ""))
        if t:
            links[k, t, other].add(source)
            if not other:
                refs[k, t, ref].add(source)

    def europe(rows, source):
        for r in rows:
            k = r["id"]
            if r["source"] != "MED" or k not in sources:
                continue
            sources[k].add(source)
            for x in r.get("commentCorrectionList", {}).get("commentCorrection", []):
                if x["type"].lower().replace(" ", "") in types:
                    assert x["source"] == "MED"
                    add(k, source, x["type"], x.get("id", ""), x.get("reference", ""))

    for r in read(BASE / "broad-coverage/pages.csv"):
        stop()
        data = (args.extra / f"{int(r['page']):05d}.json.gz").read_bytes()
        assert digest(data) == r["gzip_sha256"]
        europe(json.loads(gzip.decompress(data)), "extra")
    h = hashlib.sha256()
    for i in range(12):
        stop()
        raw = gzip.decompress((args.trial / f"{i:05d}.json.gz").read_bytes())
        h.update(raw)
        europe(json.loads(raw), "trial")
    assert h.hexdigest() == "a64fa0e90fd7351e0d9d70e74959f7efef4e7a7a5c3f72f1bb328269dfd03ba3"
    wanted = Counter((r["kind"], r["sha256"]) for r in read(FIRST / "sources.csv")
                     if r["kind"] in ("pubmed", "core"))
    for r in read(args.manifest):
        if r["kind"] == "jats":
            continue
        stop()
        key = r["kind"], r["sha256"]
        assert wanted[key] > 0
        wanted[key] -= 1
        data = Path(r["file"]).read_bytes()
        assert digest(data) == key[1]
        if key[0] == "core":
            europe(json.loads(data)["resultList"]["result"], "core")
            continue
        assert b"<!ENTITY" not in data
        for node in ET.fromstring(data).findall("./PubmedArticle/MedlineCitation"):
            k = node.findtext("PMID")
            if k not in sources:
                continue
            sources[k].add("pubmed")
            for x in node.findall("CommentsCorrectionsList/CommentsCorrections"):
                add(k, "pubmed", x.get("RefType"), x.findtext("PMID") or "", x.findtext("RefSource") or "")
    assert not any(wanted.values()) and expected == (sources, links, refs)
    print("Verified retained sources, directed links and references")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("extra", "trial", "manifest", "stop"):
        parser.add_argument("--" + field, type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Use Python with assertions enabled")
    data = check()
    paths = (args.extra, args.trial, args.manifest)
    if any(paths):
        if not all(paths):
            parser.error("Replay requires --extra, --trial and --manifest")
        replay(args, data)
