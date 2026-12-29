"""Measure token changes without changing the main comparison."""
import argparse
from collections import Counter
import gzip
import html
import itertools
import re
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nonmed-overlap"))
from screen_nonmed import pm, records
from scan import TAG, CITE, URL, RANGE, NUMBER, YEAR, normalize

SIGN = re.compile(r"([=(\[])\s*[-−]\s+(?=\d|\.\d)")
MODES = ("original", "sign", "markup", "both")


def parse(raw, mode):
    if mode in ("markup", "both"):
        text = html.unescape(TAG.sub(" ", raw))
    else:
        text = TAG.sub(" ", html.unescape(raw))
    if mode in ("sign", "both"):
        text = SIGN.sub(r"\1 -", text)
    text = URL.sub(" ", CITE.sub(" ", text))
    text = RANGE.sub(" ", text.replace("−", "-"))
    return [normalize(v) for v in NUMBER.findall(text) if not YEAR.fullmatch(v)]


def test(args):
    args.out.mkdir(exist_ok=True, parents=True)
    table = HERE.parent / "nonmed-overlap" / "coverage.csv"
    selected = {r["record"] for r in pm.read(table)
                if r["origin"] == "broad_only" and r["stream"] == "new"}
    assert len(selected) == 9874
    totals = Counter()
    trio = {}
    for ident, _, _, text in records(args.folder, args.out, args.stop):
        if ident == "PPR:PPR300446":
            trio[ident] = text
        original = pm.numbers(text)
        previous = list(pm.windows(original))
        for mode in MODES:
            values = parse(text, mode)
            if mode == "original":
                assert values == original
            hits = list(pm.windows(values))
            for scope in (["all", "new_broad"] if ident in selected else ["all"]):
                for metric, count in enumerate((1, values != original, hits != previous, bool(hits),
                                                len(hits), bool(hits) and not previous,
                                                bool(previous) and not hits)):
                    totals[scope, mode, metric] += count
    rows = [[scope, mode, *(totals[scope, mode, i] for i in range(7))]
            for scope in ("all", "new_broad") for mode in MODES]
    pm.write(args.out / "sensitivity.csv", "scope rule records different_tokens different_windows "
             "eligible starts gained lost", rows)
    pages = list(pm.read(HERE.parent / "pubmed-coverage/pages.csv"))
    for page, key in [(530, "31694093"), (1023, "34983482")]:
        data = gzip.decompress((args.root / f"xml/{page:05}.xml.gz").read_bytes())
        assert pm.sha(data) == pages[page]["xml_sha256"]
        node, = [x for x in ET.fromstring(data) if x.findtext("MedlineCitation/PMID") == key]
        trio["MED:" + key] = pm.article_text(node)
    assert len(trio) == 3
    matches = []
    for mode in MODES:
        for a, b in itertools.combinations(sorted(trio), 2):
            screen = pm.Screen("contrast")
            for ident in (a, b):
                values = parse(trio[ident], mode)
                screen.add(ident, values, list(pm.windows(values)))
            run = screen.best[a, b][1] if (a, b) in screen.best else []
            matches.append([mode, a, b, len(run)])
    pm.write(args.out / "contrasts.csv", "rule a b qualifying_length", matches)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("folder", "root", "out", "stop"):
        parser.add_argument("--" + name, type=Path, required=name != "stop")
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    test(parser.parse_args())
