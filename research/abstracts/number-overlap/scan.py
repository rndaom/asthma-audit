"""Screen local Europe PMC records for exact runs of numbers in abstracts."""
import argparse
import csv
import gzip
import hashlib
import html
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[3]
DATES = ROOT / "research/discovery/date-check/differences.csv"
CACHE = ROOT / ".local"
ADDITIONS = CACHE / "number-overlap" / "additions.json"
SKIP = {"0.05", "0.01", "0.005", "0.001", "0.0001", "0.025"}
TAG = re.compile(r"<[A-Za-z/][^<>]{0,150}>")
CITE = re.compile(r"\[\s*[0-9]{1,3}(?:[\s,;–—-]+[0-9]{1,3})*\s*\]")
URL = re.compile(r"(?i)\b(?:https?://|www\.|10\.[0-9]{4,9}/)\S+")
RANGE = re.compile(r"(?<=[0-9])-(?=[0-9])")
NUMBER = re.compile(
    r"(?<![A-Za-z0-9_.])[+-]?(?:(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?|\.[0-9]+)(?![0-9])"
)
YEAR = re.compile(r"(?:19|20)[0-9]{2}")


def normalize(value):
    whole, _, fraction = value.lstrip("+-").replace(",", "").partition(".")
    fraction = fraction.rstrip("0")
    result = (whole.lstrip("0") or "0") + ("." + fraction if fraction else "")
    return "-" + result if value.startswith("-") and result != "0" else result


def numbers(abstract):
    text = html.unescape(abstract)
    for pattern in (TAG, CITE, URL):
        text = pattern.sub(" ", text)
    text = RANGE.sub(" ", text.replace("−", "-"))
    return [normalize(v) for v in NUMBER.findall(text) if not YEAR.fullmatch(v)]


def uncommon(v):
    return len(v.partition(".")[2]) >= 2 and v.lstrip("-") not in SKIP


def windows(values):
    marked = [v if uncommon(v) else None for v in values]
    for i in range(len(values) - 5):
        if len(set(marked[i:i + 6]) - {None}) >= 4:
            yield i, " ".join(values[i:i + 6])


def date_ids():
    with DATES.open() as f:
        return sorted((r["source"], r["id"]) for r in csv.DictReader(f)
                      if r["direct"] == r["broad"] == "0" and r["final_date_window"] == "1")


def lookup():
    terms = " OR ".join("EXT_ID:" + key for source, key in date_ids() if source == "MED")
    query = "(SRC:MED AND (" + terms + ")) OR (SRC:PMC AND PMCID:PMC2104696)"
    return "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urlencode(
        dict(query=query, resultType="core", pageSize=100, format="json"))


def key(row):
    return row["source"] + ":" + row["id"]


def pages(folder, extra, stop):
    cursor = "*"
    for i in range(225):
        if stop and stop.exists():
            raise SystemExit("STOP")
        info = json.loads((folder / f"{i:05}.json.meta").read_bytes())
        assert info["cursor"] == cursor
        cursor = info["next"]
        with gzip.open(folder / f"{i:05}.json.gz") as f:
            rows = json.load(f)
        assert len(rows) == info["n"]
        yield str(i), rows
    assert not rows and not cursor
    additions = json.loads(extra.read_bytes())["resultList"]["result"]
    assert sorted((r["source"], r["id"]) for r in additions) == date_ids()
    yield "date", sorted(additions, key=key)


def extend(x, y, i, j):
    while i > 0 and j > 0 and x[i - 1] == y[j - 1]:
        i -= 1
        j -= 1
    length = 6
    while i + length < len(x) and j + length < len(y) and x[i + length] == y[j + length]:
        length += 1
    return length, i, j


def normalized(text):
    text = unicodedata.normalize("NFKD", html.unescape(text))
    return "".join(c for c in text.lower() if c.isalnum())


def metadata(row):
    authors = row.get("authorList", {}).get("author", [])
    surnames = {normalized(a["lastName"]) for a in authors if a.get("lastName")}
    title = html.unescape(re.sub("<[^>]+>", "", row.get("title", "")))
    links = row.get("commentCorrectionList", {}).get("commentCorrection", [])
    notices = [(r["type"] + " " + r.get("id", "")).strip() for r in links
               if re.search("erratum|retract|concern", r["type"], re.I)]
    record = key(row)
    fields = [record, "https://europepmc.org/article/" + record.replace(":", "/"),
              row.get("pmcid", ""), row.get("doi", ""), row.get("pubYear", ""),
              row.get("language", ""), " | ".join(notices)]
    return fields, normalized(title), surnames, row["abstractText"], links


def evidence(a, b):
    left, t1, s1, text1, links1 = a
    right, t2, s2, text2, links2 = b
    relation = [r["type"] for links, target in [(links1, right[0]), (links2, left[0])]
                for r in links if r.get("source") and r.get("id") and key(r) == target]
    same_doi = bool(left[3]) and left[3].lower() == right[3].lower()
    return [int(same_doi), int(t1 == t2), len(s1 & s2), int(text1 == text2), "|".join(relation)]


def scan(folder, extra, output, stop=None):
    output.mkdir(parents=True, exist_ok=True)
    seen = set()
    index = {}
    streams = {}
    best = {}
    info = {}
    with (output / "coverage.csv").open("w", newline="") as f:
        coverage = csv.writer(f, lineterminator="\n")
        coverage.writerow(["record", "page", "abstract", "numbers", "windows"])
        for page, rows in pages(folder, extra, stop):
            for row in rows:
                name = key(row)
                assert name not in seen
                seen.add(name)
                abstract = row.get("abstractText") or ""
                values = numbers(abstract)
                hits = list(windows(values))
                coverage.writerow([name, page, int(bool(abstract.strip())), len(values), len(hits)])
                if not hits:
                    continue
                streams[name] = values
                info[name] = metadata(row)
                for i, signature in hits:
                    matches = index.setdefault(signature, [])
                    for other, j in matches:
                        if other == name:
                            continue
                        a, b = sorted((name, other))
                        start, end = (i, j) if name == a else (j, i)
                        length, u, v = extend(streams[a], streams[b], start, end)
                        rank = (-length, u, v)
                        if (a, b) not in best or rank < best[a, b]:
                            best[a, b] = rank
                    matches.append((name, i))
    assert len(seen) == 223698 + 53
    with (output / "records.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["record", "url", "pmcid", "doi", "year", "language", "notice"])
        for name in sorted({name for pair in best for name in pair}):
            out.writerow(info[name][0])
    with (output / "matches.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["a", "b", "start_a", "start_b", "length", "uncommon", "sha256",
                      "same_doi", "same_title", "shared_surnames", "same_abstract", "relation"])
        for (a, b), (negative, u, v) in sorted(best.items()):
            run = streams[a][u:u - negative]
            assert run == streams[b][v:v - negative]
            digest = hashlib.sha256(" ".join(run).encode()).hexdigest()
            out.writerow([a, b, u + 1, v + 1, len(run), len(set(filter(uncommon, run))), digest,
                          *evidence(info[a], info[b])])
    print(len(seen), "records,", len(index), "distinct windows,", len(best), "pairs")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--direct", type=Path, default=CACHE / "direct")
    cli.add_argument("--extra", type=Path, default=ADDITIONS)
    cli.add_argument("--out", type=Path, default=ADDITIONS.parent)
    cli.add_argument("--stop", type=Path, help="Stop between pages if this file exists")
    cli.add_argument("--lookup", action="store_true", help="Print the date additions query and exit")
    args = cli.parse_args()
    if args.lookup:
        print(lookup())
    else:
        if not __debug__:
            raise SystemExit("Run with assertions enabled")
        scan(args.direct, args.extra, args.out, args.stop)
