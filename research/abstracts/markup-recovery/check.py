"""Compare ratio extraction with the archived direct screen, preserving duplicate occurrences."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(HERE.parent)]
from inventory import text
from screen import screen, interval
from significance.check import clean

DIRECT = ROOT / "data" / "direct"
VALUES = ("measure", "estimate", "lower", "upper", "check")
EXTRA = ("page", "source", "id", "position") + VALUES
META = ("page", "records", "abstracts", "changed_text", "old_ratios", "added_ratios",
        "records_with_additions", "raw_page_sha256")
OK = "in_range_or_rounding"


def verify(condition, note):
    if not condition:
        raise ValueError(note)


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, strict=True):
            verify(None not in row and None not in row.values(), path)
            yield row


def baseline():
    result = defaultdict(list)
    for path in sorted(DIRECT.glob("ratios-*.csv")):
        for row in read(path):
            block = result[row["source"], row["id"]]
            verify(int(row["position"]) == len(block) + 1, row)
            block.append(tuple(row[k] for k in VALUES))
    return result


def index():
    for path in sorted(DIRECT.glob("index-*.csv")):
        yield from read(path)


def extra(original, new):
    remaining = Counter(original)
    for position, item in enumerate(new, 1):
        if remaining[item]:
            remaining[item] -= 1
        else:
            yield position, item
    verify(not any(remaining.values()), "An original occurrence was lost")


def encode(header, records):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(header)
    w.writerows(records)
    return f.getvalue().encode("utf-8")


def regenerate(cache, old, stop):
    info = json.loads((DIRECT / "summary.json").read_text())
    verify(info["cursor_exhausted"] and not info["repeated_rows"], "Direct snapshot required")
    cursor = "*"
    expected = iter(index())
    added, pages = [], []
    seen = 0
    for page, path in enumerate(sorted(cache.glob("*.json.gz"))):
        if stop and stop.exists():
            raise SystemExit("Stopped at page boundary")
        meta = json.loads(path.with_suffix(".meta").read_text())
        verify(path.name == f"{page:05}.json.gz" and meta["query"] == info["query"]
               and meta["cursor"] == cursor and cursor is not None, path)
        cursor = meta["next"]
        with gzip.open(path) as f:
            raw = f.read()
        entries = json.loads(raw)
        verify(len(entries) == meta["n"], path)
        abstracts = changed = before = gained = 0
        start = len(added)
        for r in entries:
            ref = next(expected)
            key = r["source"], r["id"]
            verify(key == (ref["source"], ref["id"]), key)
            abstract = r.get("abstractText")
            prior, current = text(abstract), clean(abstract)
            verify(int(bool(prior)) == int(ref["abstract"]), key)
            abstracts += bool(current)
            changed += prior != current
            original = old.get(key, [])
            verify(list(screen(prior)) == original, key)
            before += len(original)
            if current != prior:
                more = list(extra(original, screen(current)))
                gained += bool(more)
                added.extend((page, *key, pos, *v) for pos, v in more)
            seen += 1
        pages.append((page, len(entries), abstracts, changed, before, len(added) - start,
                      gained, hashlib.sha256(raw).hexdigest()))
    verify(seen == info["unique_records"] and cursor is None and next(expected, None) is None,
           "Direct snapshot is incomplete")
    return {"added.csv": encode(EXTRA, added), "pages.csv": encode(META, pages)}


def match_reviews(rows, reviews):
    keys = [(r["source"], r["id"], r["position"]) for r in rows if r["check"] != OK]
    seen = set()
    levels = Counter()
    scopes = Counter()
    for r in reviews:
        key = (r["source"], r["id"], r["position"])
        verify(key not in seen and all(v.strip() for v in r.values()), r)
        verify(r["level"] in {"full_text", "abstract", "linked_version", "indexed_excerpt"}
               and r["scope"] in {"direct_asthma", "adjacent", "incidental"}
               and all(r[k].startswith("https://") for k in ("record_url", "evidence_url")), r)
        seen.add(key)
        levels[r["level"]] += 1
        scopes[r["scope"]] += 1
    verify(len(seen) == len(keys) and seen == set(keys), "Review keys do not match added flags")
    return dict(scopes), dict(levels)


def verify_public(folder, old):
    pages = list(read(folder / "pages.csv"))
    rows = list(read(folder / "added.csv"))
    group = defaultdict(list)
    for row in rows:
        group[int(row["page"])].append(row)
    flag_ids = {k for k, values in old.items() if any(r[-1] != OK for r in values)}
    link = set()
    outcomes = Counter()
    first = set()
    expected = iter(index())
    for page, meta in enumerate(pages):
        verify(int(meta["page"]) == page and len(meta["raw_page_sha256"]) == 64
               and all(c in "0123456789abcdef" for c in meta["raw_page_sha256"]), meta)
        ids = {}
        abstracts = total = 0
        for _ in range(int(meta["records"])):
            ref = next(expected)
            k = ref["source"], ref["id"]
            ids[k] = len(ids)
            abstracts += int(ref["abstract"])
            total += int(ref["ratios"])
            verify(len(old.get(k, ())) == int(ref["ratios"]), k)
        verify(abstracts == int(meta["abstracts"]) and total == int(meta["old_ratios"])
               and int(meta["added_ratios"]) == len(group[page])
               and 0 <= int(meta["changed_text"]) <= abstracts, meta)
        new = defaultdict(list)
        previous = (-1, 0)
        for row in group.pop(page):
            k = row["source"], row["id"]
            pos = int(row["position"])
            verify(pos > 0 and (ids[k], pos) > previous, row)
            previous = ids[k], pos
            new[k].append(pos)
            measure, est, lo, hi, check = (row[c] for c in VALUES)
            # Upper limits with thousands separators are stored without punctuation.
            e, low, high = map(interval, (est, lo, hi))
            expected_flag = ("reversed" if low[0] > high[1] else
                             "below" if e[1] < low[0] else
                             "above" if e[0] > high[1] else OK)
            verify(measure and check == expected_flag, row)
            outcomes[check] += 1
            if check != OK:
                link.add(k)
            if k not in old:
                first.add(k)
        verify(len(new) == int(meta["records_with_additions"]), meta)
        for k, pos in new.items():
            verify(max(pos) <= len(pos) + len(old.get(k, ())), k)
    verify(not group and next(expected, None) is None, "Unmatched page or index row")
    scopes, levels = match_reviews(rows, read(HERE / "review.csv"))
    print("Review scope and access", scopes, levels)
    print("Old and revised ratios", sum(map(len, old.values())), sum(map(len, old.values())) + len(rows))
    print("Old and revised records with ratios", len(old), len(old) + len(first))
    print("Added ratios by classification", dict(outcomes))
    print("Records with additions", sum(int(p["records_with_additions"]) for p in pages))
    print("Added flags on records, of which previously flagged", len(link), len(link & flag_ids))
    flags = sum(r[-1] != OK for values in old.values() for r in values)
    print("Old and revised flags", flags, flags + len(rows) - outcomes[OK])
    print("Old and revised records with flags", len(flag_ids), len(flag_ids | link))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Direct snapshot with the original compressed JSON pages")
    parser.add_argument("--out", type=Path, help="Write a new extraction to a separate folder")
    parser.add_argument("--stop", type=Path, help="Check for a stop file before reading each page")
    args = parser.parse_args()
    if args.out and not args.cache:
        parser.error("--out requires --cache")
    old = baseline()
    if args.cache:
        files = regenerate(args.cache, old, args.stop)
        if args.out:
            args.out.mkdir(parents=True, exist_ok=False)
        for name, contents in files.items():
            if args.out:
                (args.out / name).write_bytes(contents)
            else:
                verify(contents == (HERE / name).read_bytes(), name)
    verify_public(args.out or HERE, old)


if __name__ == "__main__":
    main()
