"""Check trial correction page overlaps and deposited references offline."""
import argparse
import csv
import gzip
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {int(r["source_row"]): r for r in csv.DictReader(f)}


def norm(title):
    return re.sub("[^a-z0-9]", "", re.sub("<[^>]*>", "", title.lower()))


def bounds(pages):
    first, *last = pages.split("-")
    return int(first), int(last[0] if last else first)


def replay(entry, folder, original):
    raw = (folder / entry["file"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == entry["sha256"]
    msg = json.loads(raw)["message"]
    items = msg["items"]
    assert len(items) == msg["total-results"] == int(entry["records"])
    assert len({x["DOI"] for x in items}) == len(items)
    lo, hi = bounds(entry["cited_pages"])
    overlaps, candidates, cites = [], [], {}
    nrefs = 0
    for item in items:
        doi = item["DOI"]
        assert entry["print_issn"] in item["ISSN"]
        assert item["published-print"]["date-parts"][0][:2] == list(map(int, entry["print_month"].split("-")))
        assert (item["volume"], item["issue"]) == (entry["volume"], entry["issue"])
        refs = item.get("reference", [])
        assert len(refs) == item["reference-count"]
        nrefs += len(refs)
        for ref in refs:
            if entry["article_doi"] and ref.get("DOI", "").lower() == entry["article_doi"]:
                cites[doi] = ref["doi-asserted-by"]
        page = item.get("page", "")
        if not page or page.startswith("A"):
            assert item["type"] == "journal-issue" or re.fullmatch("A[0-9]+(-A[0-9]+)?", page)
            continue
        first, last = bounds(page)
        if first > hi or last < lo:
            continue
        overlaps.append(doi)
        title = norm(item["title"][0])
        if title not in {"correction", "errata", "erratum", "corrigendum", norm(original["title"])}:
            continue
        candidates.append(doi)
        assert not item.get("abstract") and not item.get("relation")
        for field in ["update-to", "updated-by"]:
            updates = item.get(field, [])
            if entry["source_row"] == "157":
                event, = updates
                assert event["DOI"] == doi != entry["article_doi"] and event["type"] == "erratum"
            else:
                assert not updates
        if entry["source_row"] == "196":
            ref, = refs
            assert (ref["journal-title"], ref["year"], ref["volume"], ref["first-page"]) == (
                "Crit Care Med", "2004", "5", "337")
        else:
            assert len(refs) == int(entry["source_row"] == "263")
    assert nrefs == int(entry["references"])
    assert "|".join(sorted(overlaps)) == entry["overlapping_dois"]
    assert "|".join(sorted(candidates)) == entry["candidate_dois"]
    return cites


def main(args):
    with (HERE / "pages.csv").open() as f:
        ledger = list(csv.DictReader(f))
    screen = rows(HERE.parent / "screen.csv")
    refs = rows(HERE.parents[1] / "unkeyed/references.csv")
    assert len(ledger) == 12
    assert {int(r["source_row"]) for r in ledger} == {150, 157, 895, 935, 974, 196, 263, 396, 577, 853, 914}
    assert [sum(int(r[k]) for r in ledger) for k in ("records", "references")] == [279, 4433]
    assert sum(len(r["candidate_dois"].split("|")) for r in ledger if r["candidate_dois"]) == 9
    matches = {}
    assert [r["print_month"] for r in ledger if r["source_row"] == "914"] == ["1994-11", "1994-12"]
    for row in ledger:
        n = int(row["source_row"])
        a, r = screen[n], refs[n]
        assert row["pmid"] == a["pmid"] == r["target"][4:] and row["article_doi"] == r["target_doi"]
        suffix = "-dec" if n == 914 and row["print_month"] == "1994-12" else ""
        assert row["file"] == f"print-{n}{suffix}.json" and a["reference"] == r["reference"]
        page = row["cited_pages"].replace("650-652", "650-2")
        assert a["reference"].endswith(f';{row["volume"]}({row["issue"]}):{page}')
        assert set(filter(None, row["candidate_dois"].split("|"))) <= set(row["overlapping_dois"].split("|"))
        if args.direct:
            with gzip.open(args.direct / f'{int(a["page"]):05}.json.gz') as f:
                original, = [x for x in json.load(f) if x["source"] == "MED" and x["id"] == row["pmid"]]
            assert original["journalInfo"]["journal"]["issn"] == row["print_issn"]
            links = original["commentCorrectionList"]["commentCorrection"]
            assert any(x["type"] == "Erratum in" and x["reference"] == a["reference"] for x in links)
            if n == 263:
                assert any(x["type"] == "Comment in" and "2006.00399.x" in x["reference"] for x in links)
            matches.update(replay(row, args.crossref, original))
    print("Verified eleven locators, twelve searches and nine candidates")
    if args.direct:
        assert matches == {"10.1097/00130478-200411000-00018": "crossref",
                           "10.1111/j.1399-3038.2006.00382.x": "publisher",
                           "10.1111/j.1399-3038.2006.00399.x": "publisher"}
        print("Checked 279 records, page overlaps and 4433 references")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", type=Path)
    parser.add_argument("--crossref", type=Path)
    args = parser.parse_args()
    if not __debug__ or bool(args.direct) != bool(args.crossref):
        parser.error("Enable assertions and provide both directories or neither")
    main(args)
