"""Reconcile listed direct IDs and public file counts, optionally against saved XML listings."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
import hashlib
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PMC = ROOT / "research/discovery/pmc"
sys.path.insert(0, str(HERE.parent))
from inventory import classify

PREFIX = "pmcid record supplement notice versions current batch status checked_utc sha256 keys"
VERSION = "pmcid version primary images tables archives other"
OBJECT = "pmcid version type key bytes modified_utc"
TYPES = {"image": "images", "table": "tables", "archive": "archives", "other": "other"}


def read(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream, strict=True)


def scope():
    listed = defaultdict(set)
    for r in read(ROOT / "research/fulltext/listed-direct/files.csv"):
        pid, version = r["pmcid"], int(r["version"])
        assert version not in listed[pid]
        listed[pid].add(version)
    assert len(listed) == 7019 and sum(map(len, listed.values())) == 7050
    existing = {r["pmcid"]: r["status"] for r in read(HERE.parent / "article-status.csv") if r["pmcid"]}
    assert len(existing) == 41432
    overlap = set(listed) & existing.keys()
    assert len(overlap) == 47 and all(existing[k] == "listed" for k in overlap)
    for k in overlap:
        assert len(listed.pop(k)) == 1
    versions = {r["pmcid"]: r["versions"] for r in read(PMC / "versions.csv")
                if r["direct"] == "N" and r["versions"]}
    assert len(versions) == 6972 and listed.keys() == versions.keys()
    for k, entries in listed.items():
        assert versions[k] == "|".join(map(str, sorted(entries)))
    current = {r["pmcid"]: r["current"] for r in read(PMC / "current.csv") if r["pmcid"] in listed}
    records = {}
    for path in sorted((ROOT / "data/direct").glob("index-*.csv")):
        for r in read(path):
            pid = r["pmcid"]
            if pid in listed:
                assert pid not in records and r["open_access"] == "N"
                records[pid] = dict(pmcid=pid, record=r["source"] + ":" + r["id"],
                                    supplement=r["supplement"], notice=r["notice"],
                                    versions=versions[pid], current=current.get(pid, ""))
    assert records.keys() == listed.keys()
    assert Counter((len(listed[k]), r["supplement"]) for k, r in records.items()) == {
        (1, "Y"): 2742, (1, "N"): 4199, (2, "Y"): 16, (2, "N"): 15}
    return records


def parse(pid, raw):
    """Only a complete single-page listing can contribute to the counts."""
    root = ET.fromstring(raw)
    assert root.tag == "{http://s3.amazonaws.com/doc/2006-03-01/}ListBucketResult"
    assert root.findtext("{*}Name") == "pmc-oa-opendata" and root.findtext("{*}Prefix") == pid + "."
    assert root.findtext("{*}IsTruncated") == "false" and not root.findall("{*}CommonPrefixes")
    items = root.findall("{*}Contents")
    assert len(items) == int(root.findtext("{*}KeyCount"))
    seen, counts, primaries, objects = set(), defaultdict(Counter), defaultdict(set), []
    for item in items:
        key = item.findtext("{*}Key")
        assert key not in seen
        seen.add(key)
        kind = classify(key, pid)
        version = int(key.split("/")[0].split(".")[1])
        counts[version][kind] += 1
        if kind == "primary":
            primaries[version].add(key.rsplit(".", 1)[1])
        elif kind != "image":
            objects.append(dict(pmcid=pid, version=str(version), type=kind, key=key,
                                bytes=item.findtext("{*}Size"), modified_utc=item.findtext("{*}LastModified")))
    versions = []
    for v, n in sorted(counts.items()):
        versions.append(dict(pmcid=pid, version=str(v), primary="|".join(sorted(primaries[v])),
                             **{field: str(n[kind]) for kind, field in TYPES.items()}))
    return str(len(items)), versions, objects


def check(raw_dirs):
    expected = scope()
    prefixes = list(read(HERE / "prefixes.csv"))
    assert [r["pmcid"] for r in prefixes] == sorted(expected)
    versions, objects = defaultdict(list), defaultdict(list)
    for r in read(HERE / "versions.csv"):
        assert list(r) == VERSION.split()
        versions[r["pmcid"]].append(r)
    seen = set()
    for r in read(HERE / "objects.csv"):
        assert list(r) == OBJECT.split()
        pid, key = r["pmcid"], r["key"]
        assert key not in seen and key.startswith(pid + "." + r["version"] + "/")
        assert classify(key, pid) == r["type"] and r["type"] in ("table", "archive", "other")
        assert int(r["bytes"]) >= 0 and datetime.fromisoformat(r["modified_utc"].replace("Z", "+00:00")).tzinfo
        objects[pid].append(r)
        seen.add(key)
    assert objects.keys() <= versions.keys() <= expected.keys()
    checks, totals = Counter(), Counter()
    for r in prefixes:
        pid = r["pmcid"]
        assert list(r) == PREFIX.split() and expected[pid].items() <= r.items()
        checks[r["status"]] += 1
        if r["batch"] != "pilot":
            assert r["batch"] == ("multi" if "|" in r["versions"] else "single")
        if r["status"] == "pending":
            assert not any((r["checked_utc"], r["sha256"], r["keys"], versions[pid]))
            continue
        assert date.fromisoformat(r["checked_utc"])
        if r["status"] == "transport_error" or re.fullmatch("http_[45][0-9]{2}", r["status"]):
            assert not any((r["sha256"], r["keys"], versions[pid]))
            continue
        assert r["status"] in ("listed", "empty_prefix")
        assert (r["status"] == "listed") == bool(versions[pid])
        assert re.fullmatch("[0-9a-f]{64}", r["sha256"])
        suffixes = [int(v["version"]) for v in versions[pid]]
        assert suffixes == sorted(set(suffixes))
        counts = Counter()
        n = 0
        for v in versions[pid]:
            prim = v["primary"].split("|") if v["primary"] else []
            assert prim == sorted(set(prim)) and set(prim) <= {"txt", "json", "xml", "pdf"}
            n += len(prim)
            totals["primary"] += len(prim)
            for kind, field in TYPES.items():
                num = int(v[field])
                assert num >= 0
                totals[kind] += num
                n += num
                if kind != "image" and num:
                    counts[v["version"], kind] += num
        assert n == int(r["keys"])
        assert counts == Counter((o["version"], o["type"]) for o in objects[pid])
        if raw_dirs:
            paths = [d / (pid + ".p1.xml") for d in raw_dirs]
            path, = [p for p in paths if p.exists()]
            raw = path.read_bytes()
            assert hashlib.sha256(raw).hexdigest() == r["sha256"]
            assert parse(pid, raw) == (r["keys"], versions[pid], objects[pid])
    pilot = [r for r in prefixes if r["batch"] == "pilot"]
    assert len(pilot) == 25 and sum("|" in r["versions"] for r in pilot) == 6
    assert all(r["status"] == "listed" for r in pilot)
    assert checks == {'listed': 143, 'pending': 6827, 'transport_error': 2}
    assert totals == {'primary': 556, 'image': 101, 'table': 4, 'archive': 1, 'other': 21}
    assert sum(map(bool, objects.values())) == 16
    multi = {pid for pid, r in expected.items() if "|" in r["versions"]}
    assert len(multi) == 31 and all(len(versions[pid]) == 2 for pid in multi)
    assert sum(len(objects[pid]) for pid in multi) == 19
    assert all(o["version"] == expected[pid]["current"] for pid in multi for o in objects[pid])
    assert {r["pmcid"] for r in prefixes if r["status"] == "transport_error"} == {"PMC4900169", "PMC10018700"}
    assert Counter(key.rsplit(".", 1)[1].lower() for key in seen) == {'doc': 1, 'docx': 10, 'pdf': 10, 'xlsx': 4, 'zip': 1}
    assert sum(r["supplement"] == "Y" and "|" not in r["versions"] for r in pilot) == 10
    assert all("|".join(v["version"] for v in rows) == expected[pid]["versions"]
               for pid, rows in versions.items() if rows)
    assert Counter(r["batch"] for r in prefixes) == dict(pilot=25, multi=25, single=6922)
    singles = [r for r in prefixes if r["batch"] == "single"]
    matches = {r["pmcid"] for r in read(PMC / "filters.csv") if r["manuscript"] == "1"}
    assert Counter((r["pmcid"] in matches, r["supplement"]) for r in singles) == {
        (False, "Y"): 33, (False, "N"): 59, (True, "Y"): 2699, (True, "N"): 4131}
    print(len(prefixes), "prefixes", dict(checks), dict(totals))
    print(len(seen), "non-primary, non-image keys from", sum(map(bool, objects.values())), "prefixes")
    return singles, matches


def plan(path, singles, matches):
    """Assign stable blocks across the single-version set, retaining original positions."""
    sizes = Counter()
    with path.open("x", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["block", "pmcid", "supplement", "manuscript_match", "status"])
        for r in sorted(singles, key=lambda x: (x["pmcid"] in matches, x["supplement"] != "Y", x["pmcid"])):
            matched = r["pmcid"] in matches
            group = ("B" if r["supplement"] == "Y" else "C") if matched else "A"
            block = group + str(1 + sizes[group] // 500)
            sizes[group] += 1
            writer.writerow([block, r["pmcid"], r["supplement"], int(matched), r["status"]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, nargs="+", help="Directories containing saved listing responses")
    parser.add_argument("--plan", type=Path, help="Write the single-version block assignments to a new CSV")
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    args = parser.parse_args()
    singles, matches = check(args.raw)
    if args.plan:
        plan(args.plan, singles, matches)
