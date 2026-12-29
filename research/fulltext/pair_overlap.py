"""Reconcile the first two table batches with the complete direct version 1 screen."""
import argparse
from collections import Counter
import csv
import math
from pathlib import Path
import re

import collect
from verify_reviews import rows

HERE = Path(__file__).resolve().parent
DIRECT = HERE / "direct"
EARLY = HERE.parents[1] / "data" / "tables"
PAIR_HEADER = "pmcid table row column direction t p normal_lower_bound flag".split()


def unique(records):
    result = {}
    for row in records:
        key = row["pmcid"]
        if key in result:
            raise ValueError(f"Duplicate file {key}")
        if not re.fullmatch(r"PMC[0-9]+", key):
            raise ValueError(f"Invalid identifier {key}")
        status = row.get("result", row.get("status"))
        if status == "HTTP_404":
            if row["sha256"] or int(row["tables"] or 0):
                raise ValueError(f"Unexpected content for absent XML {key}")
        elif status not in ("parsed", "case_report_skipped") or not re.fullmatch("[0-9a-f]{64}", row["sha256"]):
            raise ValueError(f"Unexpected file status or digest for {key}")
        result[key] = row
    return result


def rebuild():
    """Optionally export from completed requests without fetching articles again."""
    import export
    records = collect.records(collect.CACHE / "direct.jsonl")
    cached = []
    for r, f in zip(records, rows(DIRECT / "files.csv"), strict=True):
        export.check(r)
        if (r["pmcid"], r["version"], r.get("sha256", ""), r["status"]) != (
                f["pmcid"], int(f["version"]), f["sha256"], f["status"]):
            raise ValueError(f"Unexpected source for {f['pmcid']}")
        for pair in r.get("pairs", []):
            cached.append([r["pmcid"], *pair])
    with (DIRECT / "pairs.csv").open("w", newline="") as h:
        csv.writer(h, lineterminator="\n").writerows([PAIR_HEADER, *cached])


def checked_pairs(path, files):
    pairs = set()
    locations = set()
    counts = Counter()
    flagged = Counter()
    for r in rows(path):
        k = r["pmcid"]
        if list(r) != PAIR_HEADER or k not in files or r["direction"] not in ("across", "down"):
            raise ValueError(f"Unexpected pair {k}")
        if min(int(r[x]) for x in ("table", "row", "column")) < 1 or int(r["table"]) > int(files[k]["tables"]):
            raise ValueError(f"Invalid position for {k}")
        if not all(re.fullmatch(r"[-+]?\d{0,4}\.\d{1,7}", r[x]) for x in ("t", "p")):
            raise ValueError(f"Invalid statistic for {k}")
        if not 0 < float(r["p"]) <= 1:
            raise ValueError(f"Invalid probability for {k}")
        def rounded_upper(name):
            s = r[name]
            return abs(float(s)) + .5 * 10**(-len(s.partition(".")[2]))
        lower = math.erfc(rounded_upper("t") / math.sqrt(2))
        flag = int(rounded_upper("p") < lower - 1e-12)
        if format(lower, ".10g") != r["normal_lower_bound"] or str(flag) != r["flag"]:
            raise ValueError(f"Decision mismatch for {k}")
        entry = tuple(r.values())
        if entry[:5] in locations:
            raise ValueError(f"Repeated location for {k}")
        locations.add(entry[:5])
        pairs.add(entry)
        counts[k] += 1
        flagged[k] += flag
    return pairs, counts, flagged


def verify():
    early = unique(rows(EARLY / "checks.csv"))
    files = unique(rows(DIRECT / "files.csv"))
    expected = {k for k, r in files.items() if r["shard"] in ("0000", "0025")}
    if early.keys() != expected or any(r["version"] != "1" for r in files.values()):
        raise ValueError("Different file populations")
    a, ac, af = checked_pairs(EARLY / "pairs.csv", early)
    b, bc, bf = checked_pairs(DIRECT / "pairs.csv", files)
    if a != {x for x in b if x[0] in early}:
        raise ValueError("Different observations on the shared files")
    changed = []
    for k, r in early.items():
        f = files[k]
        expected_result = "parsed" if f["status"] == "case_report_skipped" else f["status"]
        if (r["result"], int(r["tables"])) != (expected_result, int(f["tables"] or 0)):
            raise ValueError(f"Status or table count mismatch for {k}")
        if r["sha256"] != f["sha256"]:
            changed.append(k)
        if (int(r["pairs"]), int(r["flags"])) != (ac[k], af[k]):
            raise ValueError(f"Earlier totals differ for {k}")
    for k, r in files.items():
        if (int(r["t_pairs"] or 0), int(r["t_flags"])) != (bc[k], bf[k]):
            raise ValueError(f"Direct totals differ for {k}")
    targets = Counter((r["pmcid"], r["table"], r["row"], r["col"], r["qualifier"], r["numbers"])
                      for r in rows(DIRECT / "candidates.csv") if r["method"] == "t_pairs")
    if Counter((*r[:5], "|".join(r[5:8])) for r in b if r[8] == "1") != targets:
        raise ValueError("Flagged cells differ from the candidate list")
    for name, records, pairs, counts, flags in [
            ("Earlier", early, a, ac, af), ("Direct", files, b, bc, bf)]:
        print(name, "attempts", len(records), "files yielding pairs", len(counts),
              "pairs", len(pairs), "flags", sum(flags.values()))
    print("Different XML digests", sorted(changed), "pairs in those files", sum(bc[k] for k in changed))
    print("Direct case reports among shared IDs", sum(files[k]["status"] == "case_report_skipped" for k in early))
    print("Additional pairs", len(b-a), "additional flags", sum(int(p[-1]) for p in b-a))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild", action="store_true", help="Rebuild direct/pairs.csv from local completed requests")
    if ap.parse_args().rebuild:
        rebuild()
    verify()
