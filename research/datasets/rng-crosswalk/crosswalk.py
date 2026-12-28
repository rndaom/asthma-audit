"""Join public metadata on exact DOI, then independently on linked PMC identifiers."""
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote
import subprocess

here = Path(__file__).resolve().parent
root = here.parents[2]
sources = {
    "Blacklight": "https://blacklight.science/posts/papers-report-rng-data/data/seeded_in_paper.csv",
    "Observatory": "https://metascienceobservatory.org/scaling-forensic-metascience/findings/projects/europepmc-rng/csv",
    "Supplementary": "https://metascienceobservatory.org/scaling-forensic-metascience/findings/projects/europepmc-supplementary-files-scan/csv",
}


def doi(value):
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", unquote(value.strip()).casefold())


def save(name, fields, items):
    with (here / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fields.split(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(items)


def refresh():
    papers, manifests = [], []
    for source, url in sources.items():
        data = subprocess.check_output(["curl", "-fsSL", "--max-time", "45", "--max-filesize", "16000000", url])
        if len(data) > 16_000_000:
            raise ValueError("Source size limit exceeded")
        rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
        manifests.append(dict(source=source, url=url, sha256=hashlib.sha256(data).hexdigest(), rows=len(rows)))
        print(source, len(rows), len(data), Counter(r.get('review') for r in rows))
        for r in rows:
            link = r.get("source_data_link", r.get("repo_url", ""))
            pmcs = set(re.findall(r"PMC[0-9]+", link.upper()))
            ref = doi(r.get("doi", r.get("paper_link", "")))
            if not ref.startswith("10."):
                print("nonstandard DOI", ref)
            papers.append(dict(source=source, doi=ref, pmcid="|".join(sorted(pmcs)),
                               reviewed=r.get("reviewed_on", ""), note=int(bool(r.get("note")))))
    save("sources.csv", "source url sha256 rows", manifests)
    save("keys.csv", "source doi pmcid reviewed note", papers)


def join():
    by_key = defaultdict(set)
    for r in csv.DictReader((here / "keys.csv").open()):
        for key in [r["doi"], *r["pmcid"].split("|")]:
            if key:
                by_key[key].add((r["source"], r["doi"]))
    output = []
    direct_summary = json.loads((root / "data" / "direct" / "summary.json").read_text()) if (root / "data" / "direct" / "summary.json").exists() else {}
    broad_summary = json.loads((root / "data" / "broad" / "summary.json").read_text()) if (root / "data" / "broad" / "summary.json").exists() else {}
    configs = [
        ("direct", direct_summary.get("unique_records", 223698)),
        ("broad", broad_summary.get("unique_records", 733039)),
    ]
    for index, expected in configs:
        count = 0
        for path in sorted((root / "data" / index).glob("index-*.csv")):
            with path.open() as handle:
                for r in csv.DictReader(handle):
                    count += 1
                    a = by_key.get(doi(r["doi"]), set())
                    b = by_key.get(r["pmcid"].upper(), set())
                    for source, ref in sorted(a | b):
                        pair = source, ref
                        via = "+".join(k for k, ids in [("doi", a), ("pmcid", b)] if pair in ids)
                        output.append(dict(index=index, source=source, ref=ref, via=via,
                                           **{key: r[key] for key in ("id", "doi", "pmcid", "match", "notice")}, database=r["source"]))
        if count != expected:
            raise ValueError((index, count, expected))
        print(index, count)
    save("hits.csv", "index source ref via database id doi pmcid match notice", output)


if __name__ == "__main__":
    if "--refresh" in sys.argv:
        refresh()
    join()
