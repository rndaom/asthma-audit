"""Compare secondary abstracts and books, preserving section boundaries."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
PM = HERE.parent / "pubmed-overlap"
INVENTORY = HERE.parent / "pubmed-coverage"
sys.path.insert(0, str(PM))
import screen_pm as pm

TITLES = {"34928269", "35612513", "26674189", "36908035"}
# Last retained character in whitespace-normalized text, counting one space between sections.
ENDS = {"35440855": 490, "33967401": 2317, "34393385": 1550, "33785991": 2118,
        "32395019": 632, "31829276": 1379, "28673258": 2236, "18358169": 2055,
        "16336915": 7163}
START = re.compile(rb"<Pubmed(Article|BookArticle)(?=[\s>])")


def records(xml, received):
    count = previous = nodes = 0
    for match in START.finditer(xml):
        book = match[1] == b"BookArticle"
        start = match.start()
        end = b"</Pubmed" + match[1] + b">"
        last = xml.index(end, start) + len(end)
        assert previous <= start
        previous = last
        count += 1
        if not book and xml.find(b"<OtherAbstract", start, last) < 0:
            continue
        root = ET.fromstring(xml[start:last])
        citation = root.find("BookDocument" if book else "MedlineCitation")
        other = citation.findall(".//OtherAbstract")
        nodes += len(other)
        assert not (book and other)
        yield citation, other, book, bool(pm.article_text(root))
    assert count == received and nodes == xml.count(b"<OtherAbstract")


def fields(root, stop):
    pages = INVENTORY / "pages.csv"
    assert pm.sha(pages.read_bytes()) == "c159c4cdc69c01b4a575368abf96640d31fe58f8e1cbab035566f7faddfcf0c9"
    skipped = Counter()
    for page, row in enumerate(pm.read(pages)):
        pm.check_stop(stop)
        xml = gzip.decompress((root / "xml" / f"{page:05}.xml.gz").read_bytes())
        assert page == int(row["page"]) and pm.sha(xml) == row["xml_sha256"]
        for citation, other, book, main in records(xml, int(row["received"])):
            if main:
                skipped.update(records=1, fields=len(other))
                continue
            ident = citation.findtext("PMID")
            if book:
                node = citation.find("Abstract")
                sections = [] if node is None else node.findall("AbstractText")
                yield page, ident, 1, "book", citation.findtext("Language"), sections
            else:
                for pos, node in enumerate(other, 1):
                    yield page, ident, pos, node.get("Type"), node.get("Language"), node.findall("AbstractText")
    assert skipped == {"records": 4660, "fields": 5320}


def classify(ident, text):
    if not text:
        return "missing"
    if text in ("[Image: see text]", "[Figure: see text]"):
        return "redirect"
    if ident in TITLES:
        return "title"
    if ident == "35710895":
        return "interview_label"
    if ident == "30165988":
        return "illustration_legend"
    return "prose"


def sections(ident, parts):
    limit = ENDS.get(ident)
    for pos, part in enumerate(parts, 1):
        if limit is not None:
            if limit <= 0:
                break
            limit, part = limit - len(part) - 1, part[:limit]
        text = re.sub(r"\[(Figure|Image): see text\]", " ", part)
        if text.strip():
            yield pos, " ".join(text.split())


def collect(root, out, stop):
    rows, eligible, seen = [], {}, set()
    for page, ident, index, kind, lang, nodes in fields(root, stop):
        parts = [" ".join("".join(n.itertext()).split()) for n in nodes]
        text = " ".join(parts).strip()
        status = classify(ident, text)
        if status == "prose" and (ident, text) in seen:
            status = "repeat"
        seen.add((ident, text))
        kept = list(sections(ident, parts)) if status == "prose" else []
        spans = [(pos, pm.numbers(section)) for pos, section in kept]
        hits = [(pos, v, list(pm.windows(v))) for pos, v in spans]
        active = [(pos, v, h) for pos, v, h in hits if h]
        joint = len(list(pm.windows(pm.numbers(" ".join(t for _, t in kept)))))
        record = "MED:" + ident
        if active:
            assert len(active) == 1 and record not in eligible
            eligible[record] = active[0][1]
        rows.append([record, page, index, kind, lang, status, len(parts), len(kept),
                     max((len(v) for _, v in spans), default=0), active[0][0] if active else "",
                     sum(len(h) for _, _, h in hits), joint])
    pm.write(out / "fields.csv", "record page node type language status sections kept "
             "max_numbers eligible_section starts joined_starts", rows)
    with gzip.open(out / "eligible.jsonl.gz", "wt") as f:
        for key, values in eligible.items():
            print(json.dumps([key, values], separators=(",", ":")), file=f)
    return eligible


def prior(folder, baseline, runs, out, stop):
    assert pm.sha((PM / "batches.csv").read_bytes()) == "b0f733379d0ce16e1257a551b61b4820ed4be81e29433ffd058fa9c212b5c14a"
    for cutoff in pm.cutoffs(2072):
        pm.check_stop(stop)
        checksum = hashlib.sha256()
        with gzip.open(pm.stream_file(runs, cutoff), "rb") as f:
            for line in f:
                checksum.update(line)
                ident, values = json.loads(line)
                yield ident, values, pm.windows(values), "pubmed"
        assert checksum.hexdigest() == pm.summary(cutoff)["stream_sha256"]
    old = {r["record"]: int(r["windows"]) for path in (pm.EARLY / "coverage.csv", pm.OLD / "added.csv")
           for r in pm.read(path)}
    tail = {r["record"]: int(r["windows"]) for r in pm.read(pm.LAST / "coverage.csv")}
    for _, row in pm.additional(folder, stop, out, old):
        ident = pm.key(row)
        values = pm.numbers(row.get("abstractText") or "")
        hits = list(pm.windows(values))
        assert len(hits) == tail.pop(ident)
        if hits:
            yield ident, values, hits, "extra"
    assert not tail
    yield from pm.baseline_streams(folder, baseline, out, stop, old)


def compare(eligible, folder, baseline, runs, out, stop):
    screen = pm.Screen("other")
    for ident, values in eligible.items():
        screen.add(ident, values, list(pm.windows(values)))
    counts = Counter()
    for ident, values, hits, source in prior(folder, baseline, runs, out, stop):
        assert ident not in eligible
        counts[source] += 1
        screen.match(ident, values, hits, source)
    screen.save(out, set())
    print(dict(counts), len(eligible), "new streams,", len(screen.best), "pairs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("root", "folder", "baseline", "runs", "out", "stop"):
        parser.add_argument("--" + arg, type=Path, required=arg != "stop")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    args.out.mkdir(exist_ok=True, parents=True)
    data = collect(args.root, args.out, args.stop)
    compare(data, args.folder, args.baseline, args.runs, args.out, args.stop)
