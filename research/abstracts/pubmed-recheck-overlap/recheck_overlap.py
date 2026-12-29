"""Check recovered PubMed text and compare eligible sequences to the earlier searches."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
INVENTORY = HERE.parent / "pubmed-recheck"
NONMED = HERE.parent / "nonmed-overlap"
sys.path.insert(0, str(NONMED))
from screen_nonmed import pm, prior, records


def check(out):
    rows = list(pm.read(HERE / "coverage.csv"))
    assert len(rows) == len({r["record"] for r in rows}) == 6192
    requested = "".join(r["record"][4:] + "\n" for r in rows)
    assert pm.sha(requested.encode()) == json.loads((INVENTORY / "summary.json").read_bytes())["queue_sha256"]
    counts = Counter()
    available = set()
    for r in rows:
        assert r["record"].startswith("MED:")
        if r["received"] == "1" and r["abstract"] == "0":
            available.add(r["record"])
        for name in ("received", "abstract", "windows"):
            counts[name] += int(r[name])
        counts["eligible"] += int(int(r["windows"]) > 0)
    assert counts == dict(received=6191, abstract=322, windows=414, eligible=50)
    assert len(available) == 5869
    other = list(pm.read(HERE / "secondary.csv"))
    assert len({r["record"] for r in other}) == 120
    assert all(r["record"] in available for r in other)
    fields = {(r["record"], r["node"]): r["status"] for r in other}
    assert Counter(fields.values()) == dict(prose=109, redirect=14, caption=2)
    assert len({k for (k, _), v in fields.items() if v == "prose"}) == 104
    assert sum(int(r["windows"]) for r in other) == 7
    assert len({r["record"] for r in other if int(r["windows"])}) == 4
    pairs = list(pm.read(HERE / "pairs.csv"))
    assert [(r["a"], r["b"], int(r["length"]), r["disposition"]) for r in pairs] == [
        ("MED:41710587", "MED:43072991", 6, "short_match"),
        ("MED:43148999", "PPR:PPR1255383", 21, "indexed_preprint")]
    assert 428699 + counts["abstract"] + 104 == 429125
    if out:
        for name in ("coverage.csv", "secondary.csv"):
            assert (out / name).read_bytes() == (HERE / name).read_bytes()
        assert list(pm.read(out / "newpairs.csv")) == [
            {k: v for k, v in row.items() if k != "disposition"} for row in pairs]
    print("6,192 requests, 322 main abstracts, 104 with secondary prose, 2 new pairs")


def extract(root, out, stop):
    screen = pm.Screen("gap")
    rows, extra = [], []
    for page, ident, node in pm.batches(root, stop, out, 0, 35):
        assert node is None or node.tag == "PubmedArticle"
        text = pm.article_text(node) if node is not None else ""
        values = pm.numbers(text)
        hits = list(pm.windows(values))
        rows.append([page, ident, int(node is not None), int(bool(text)), len(values), len(hits)])
        if hits:
            screen.add(ident, values, hits)
        if node is None or text:
            continue
        for index, field in enumerate(node.findall(".//OtherAbstract"), 1):
            parts = [" ".join("".join(s.itertext()).split()) for s in field.findall("AbstractText")]
            common = [page, ident, index, field.get("Type"), field.get("Language")]
            if " ".join(parts) in ("[Image: see text]", "[Figure: see text]"):
                extra.append(common + ["redirect", 0, 0, 0])
            elif ident in ("MED:33710748", "MED:41587483"):
                extra.append(common + ["caption", 0, 0, 0])
            else:
                for position, part in enumerate(parts, 1):
                    values = pm.numbers(part.partition(" Zitierweise:")[0])
                    hits = list(pm.windows(values))
                    extra.append(common + ["prose", position, len(values), len(hits)])
                    if hits:
                        assert ident not in screen.streams
                        screen.add(ident, values, hits)
    source = list(pm.read(INVENTORY / "pages.csv"))
    replay = list(pm.read(out / "pages.csv"))
    assert len(source) == len(replay) == 35
    for a, b in zip(source, replay):
        assert all(a[k] == b[k] for k in ("page", "ids_sha256", "xml_sha256", "received"))
    pm.write(out / "coverage.csv", "page record received abstract numbers windows", rows)
    pm.write(out / "secondary.csv", "page record node type language status section numbers windows", extra)
    return screen


def replay(args):
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    screen = extract(args.root, out, args.stop)
    nm = out / "nonmed"
    nm.mkdir(exist_ok=True)
    eligible = {r["record"] for r in pm.read(NONMED / "coverage.csv")
                if r["stream"] == "new" and int(r["windows"])}
    assert len(eligible) == 1614
    for ident, _, _, text in records(args.folder, nm, args.stop):
        if ident in eligible:
            values = pm.numbers(text)
            screen.match(ident, values, pm.windows(values), "nonmed")
            eligible.remove(ident)
    assert not eligible
    other = gzip.decompress((args.other / "eligible.jsonl.gz").read_bytes())
    assert pm.sha(other) == "f54b61ae186c8efa3f5a9a602687febb819828ec35a96d23a65cf2b1a6f3e42d"
    for line in other.splitlines():
        ident, values = json.loads(line)
        screen.match(ident, values, pm.windows(values), "other")
    for ident, values, hits, source in prior(args.core, args.baseline, args.runs, out, args.stop):
        assert ident not in screen.streams
        screen.match(ident, values, hits, source)
    screen.save(out, set())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    required = ("root", "folder", "core", "baseline", "runs", "other")
    for name in (*required, "out", "stop"):
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    if args.out:
        if not all(getattr(args, k) for k in required):
            parser.error("Replay requires all six input paths")
        replay(args)
    check(args.out)
