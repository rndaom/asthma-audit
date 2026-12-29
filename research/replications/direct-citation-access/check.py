"""Reconcile the access ledger and reproduce the numerical checks offline."""
import csv
import hashlib
import math
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
FROZEN = HERE.parent / "direct-citations" / "citations.csv"
DIGEST = "c8f27d0e74efa3c4b88d716787795a5fa737d67ba5965160b10afe857c417f94"


def rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        data = list(csv.DictReader(handle))
    assert all(None not in row and None not in row.values() for row in data)
    return data


def check():
    assert hashlib.sha256(FROZEN.read_bytes()).hexdigest() == DIGEST
    prior = [r for r in rows(FROZEN) if r["use"] == "unresolved"]
    current = rows(HERE / "access.csv")
    sources = rows(HERE / "routes.csv")
    assert len(prior) == len(current) == len({r["doi"] for r in current}) == 193
    assert len(sources) == 152
    assert [r["item"] for r in sources] == [
        r["item"] for r in current if r["route"] != "PMC XML"
    ]
    routes = {r["item"]: r for r in sources}
    for n, (old, new) in enumerate(zip(prior, current), 1):
        assert int(new["item"]) == n
        assert all(old[k] == new[k] for k in ("target", "pmid", "pmcid", "doi", "preprint_id"))
        assert old["access"] == new["prior"]
        assert new["checked_utc"] == "2026-12-29"
        assert new["context_or_limit"].strip()
        assert new["locator"] or new["result"] == "unresolved"
        if new["route"] == "Indexed PMC passage":
            assert new["url"] == f'https://pmc.ncbi.nlm.nih.gov/articles/{new["pmcid"]}/'
            assert not new["sha256"]
        elif new["result"] != "unresolved" or new["route"] == "Journal PDF":
            assert re.fullmatch("[a-f0-9]{64}", new["sha256"])
        if new["route"] == "PMC XML":
            name = new["url"].split("/")[-1]
            assert new["pmcid"] and name.startswith(new["pmcid"] + ".")
            assert name.endswith(".xml")
            continue
        src = routes[str(n)]
        assert src["doi"] == new["doi"] and src["checked_utc"] == new["checked_utc"]
        assert bool(src["pmc_listing"]) == bool(new["pmcid"])
        if new["pmcid"]:
            assert src["pmc_listing"].endswith("=" + new["pmcid"] + ".")
        assert src["crossref_url"] == "https://api.crossref.org/works/" + new["doi"]
        for pos in src["target_doi_positions"].split():
            assert 1 <= int(pos) <= int(src["crossref_entries"])
        assert src["article_url"]
        for prefix in ("article", "linked", "alternate", "file"):
            assert bool(src[prefix + "_url"]) == bool(src[prefix + "_result"])
        if new["route"] != "Indexed PMC passage":
            assert new["url"] in [v for k, v in src.items() if k.endswith("_url") and k != "crossref_url"]
    for row in current + sources:
        for key, value in row.items():
            if value and key.endswith("url"):
                url = urlsplit(value)
                assert url.scheme == "https" and url.hostname and not url.username
    counts = Counter(r["result"] for r in current)
    assert counts == dict(estimate=1, direction=2, secondary=4, version=1,
                          included=1, other=67, unresolved=117)
    assert [r["item"] for r in current if r["pmcid"] and r["result"] == "unresolved"] == ["105", "189"]
    assert sum(bool(r["pmcid"]) for r in current) == 52
    assert sum(bool(r["target_doi_positions"]) for r in sources) == 123
    assert sum(bool(r["openaire"]) for r in sources) == 111
    print("193 earlier links", dict(counts))
    print("Sources", dict(Counter(r["route"] for r in current)))


def calculations():
    # Ahmed Table 5. Two conditional Wald tests using the displayed standard error.
    for coefficient in (0.434, math.log(1.397)):
        p = math.erfc(abs(coefficient / 0.175) / math.sqrt(2))
        print(f"OR {math.exp(coefficient):.3f}, two-sided P {p:.4f}")
    print("Crude OR", round((78 / 108) / (198 / 396), 3))
    # The first contrast overlaps. Its conventional interval is diagnostic only.
    for label, c, d in [("all", 619, 387), ("non-admitted", 492, 251)]:
        a, b = 127, 136
        odds = (a * d) / (b * c)
        factor = math.exp(1.96 * math.sqrt(sum(1 / v for v in (a, b, c, d))))
        print(f"Admitted versus {label}, OR {odds:.4f} ({odds / factor:.4f}–{odds * factor:.4f})")
    # Counts as printed, including conflicting totals. No imputed records.
    for numerator, denominators in (
        (31, (54, 31 + 9 + 12)),  # Dufrois, status at transition
        (263, (1006,)),  # Izquierdo, Table 2
        (127, (263, 619)), (619, (1006,)), (619 - 127, (743,)),
        (263 - 127, (1006 - 619,)), (2, (865, 20, 18)),  # Table 3 and Results
    ):
        for denominator in denominators:
            print(f"{numerator}/{denominator} = {100 * numerator / denominator:.2f}%")


if __name__ == "__main__":
    check()
    calculations()
