"""Replay the article checks from frozen review rows and published aggregate counts."""
import argparse
import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from math import comb, erfc, exp, log, prod, sqrt
from pathlib import Path
import re
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
INDEX = HERE.parent / "direct-index/papers.csv"
FULL = HERE.parents[1] / "fulltext"
SKIP = {"PMC13646851", "PMC8169780", "PMC7764376", "PMC5673723"}
INDEX_HASH = "b2b7339ca1129066bfaa09797c87c4c8ce15642f5a066a2bffebbdbef3b4b264"


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def queue():
    path = HERE / "queue.csv"
    require(sha256(path.read_bytes()).hexdigest() ==
            "9f37f2cca80fa898884088419c087be36b303f6206a26c534af6126cf4ab7d80", "Queue digest")
    roster = read(path)
    if sha256(INDEX.read_bytes()).hexdigest() == INDEX_HASH:
        rows = [r for r in read(INDEX) if r["followup_gap"] and r["pmcid"] not in SKIP]
        rows.sort(key=lambda r: -int(r["discrepancies"]))
        require([r["pmcid"] for r in rows] == [r["pmcid"] for r in roster], "Order")
    return roster


def source_row(path, row):
    key = row["pmcid"]
    raw = (path.parent / "scratch/xml" / (key+".1.xml")).read_bytes()
    require(sha256(raw).hexdigest() == row["sha256"], key)
    table = ET.fromstring(raw).findall(".//table-wrap")[int(row["table_num"])-1]
    tr = table.findall(".//tr")[int(row["row_num"])-1]
    cell = tr[int(row["col_num"])-1]
    text = " ".join("".join(cell.itertext()).split())
    if row["rule"].startswith("ci_"):
        if len(re.findall(r"\d*\.?\d+", text)) < 3:
            text += " " + " ".join("".join(tr[int(row["col_num"])].itertext()).split())
        raw_numbers = re.findall(r"\d*\.?\d+", text)
        require(list(map(Decimal, raw_numbers[:3])) ==
                [abs(Decimal(s)) for s in row["flagged_numbers"].split("|")], key+" interval")
    require(text, row["review_id"])
    return text


def pct(n, d):
    return f"{100*Decimal(n)/Decimal(d):.4f}%"


def compute(row):
    a, b, c = row["flagged_numbers"].split("|")
    if row["rule"].startswith("ci_"):
        x, lo, hi = map(Decimal, (a, b, c))
        require(lo > hi or not lo <= x <= hi, row["review_id"])
        gap = max(min(lo, hi)-x, x-max(lo, hi), 0)
        return f"estimate {a} [{b}, {c}] sorted gap {gap}"
    return f"{a}/{b} printed {c}% gives {pct(a, b)}"


def diagnose(i, row, cells):
    tokens = re.findall(r"\d*\.?\d+", cells)[:3]
    x, lo, hi = map(Decimal, row["flagged_numbers"].split("|"))
    require([abs(x), abs(lo), abs(hi)] == list(map(Decimal, tokens)), row["pmcid"])
    dx, dl, dh = (Decimal("0.5").scaleb(Decimal(t).as_tuple().exponent) for t in tokens)
    require(max(lo-dl, x-dx) > min(hi+dh, x+dx), row["pmcid"]+" rounding overlap")
    x, lo, hi = map(float, (x, lo, hi))
    if i in {18, 22, 30, 45, 52, 53, 55, 67, 68, 76, 77}:
        return f"midpoint {(lo+hi)/2:.6g}, reflected limits {2*x-hi:.6g}, {2*x-lo:.6g}"
    require(min(x, lo, hi) > 0, row["pmcid"])
    return f"log-scale center {sqrt(lo*hi):.6g}, reflected limits {x*x/hi:.6g}, {x*x/lo:.6g}"


def compare(label, totals, counts):
    p = sum(counts)/sum(totals)
    chi = sum((x-p*n)**2/(n*p*(1-p)) for x, n in zip(counts, totals))
    k = sum(counts)
    if len(totals) == 3:
        pearson = exp(-chi/2)
        possibilities = ((i, j, k-i-j) for i in range(totals[0]+1)
                         for j in range(totals[1]+1) if 0 <= k-i-j <= totals[2])
    else:
        pearson = erfc(sqrt(chi/2))
        possibilities = ((i, k-i) for i in range(totals[0]+1) if 0 <= k-i <= totals[1])

    def ways(xs):
        return prod(comb(n, x) for n, x in zip(totals, xs))

    obs = ways(counts)
    exact = sum(w for w in map(ways, possibilities) if w <= obs)/comb(sum(totals), k)
    print(label, totals, counts, f"Pearson {pearson:.6g} exact {exact:.6g}", end="")
    if len(totals) == 3:
        print(f" Cramer V {sqrt(chi/sum(totals)):.6g}", end="")
    if len(totals) == 2:
        delta = max(0, abs(counts[0]-p*totals[0])-0.5)
        yates = erfc(delta*sqrt(sum(1/n for n in totals)/(2*p*(1-p))))
        print(f" continuity correction {yates:.6g}", end="")
    print()


def sensitivity():
    compare("PMC11761874 ethnicity", [65, 77], [56, 54])
    for counts in ([17, 13, 4], [23, 16, 4], [8, 1, 1], [11, 19, 4]):
        compare("PMC9534243 TAI low, medium, high then MMAS-8 medium", [48, 30, 9], counts)
    for n in (139, 150):
        for counts in ([52, 28], [84, 34]):
            compare("PMC7559596 baseline then follow-up", [n, 78], counts)


def contrast(label, a, n, b, m):
    ratio = (a/(n-a))/(b/(m-b))
    se = sqrt(sum(1/x for x in (a, n-a, b, m-b)))
    print(label, "crude OR and 95% Wald limits", *(round(v, 5) for v in
          (ratio, ratio*exp(-1.96*se), ratio*exp(1.96*se))))
    print(label, "two-sided Wald P", erfc(abs(log(ratio))/se/sqrt(2)))
    compare(label, [n, m], [a, b])


def pooled():
    # PMC5270317, Tables 1 and 2. CT and CC in cases, then CT and CC in controls.
    strata = [(27, 65, 27, 64), (45, 72, 77, 120), (199, 422, 213, 516),
              (167, 278, 578, 1247), (3558, 6306, 5156, 10310)]
    weights = [1/sum(1/x for x in row) for row in strata]
    effects = [log(a*d/(b*c)) for a, b, c, d in strata]
    center = sum(w*y for w, y in zip(weights, effects))/sum(weights)
    delta = 1.96/sqrt(sum(weights))
    print("PMC5270317 fixed inverse-variance OR and 95% limits",
          *(round(exp(z), 6) for z in (center, center-delta, center+delta)))
    terms = [((a+d)/(a+b+c+d), a*d/(a+b+c+d), b*c/(a+b+c+d)) for a, b, c, d in strata]
    u = sum(r for _, r, _ in terms)
    v = sum(s for _, _, s in terms)
    variance = sum(p*r/u**2 + (p*s+(1-p)*r)/(u*v) + (1-p)*s/v**2
                   for p, r, s in terms)/2
    delta = 1.96*sqrt(variance)
    print("PMC5270317 Mantel-Haenszel OR and 95% limits",
          *(round((u/v)*exp(z), 6) for z in (0, -delta, delta)))


def later(n):
    if n >= 35:
        contrast("PMC13067144 yes and no", 7, 42, 121, 361)
        compare("PMC13067144 percentage scenario", [42, 361], [7, 247])
        for count in (23, 26, 27):
            compare("PMC13842024", [102, 64], [count, 6])
        compare("PMC10294341", [46, 631], [18, 299])
        print("PMC13404525 log ORs", log(.92), log(3.74))
        print("PMC12124554 OR from B", exp(.729))
        print("PMC10297620 IRR and Wald P from B, SE", exp(.273), erfc(.273/.09/sqrt(2)))
    if n >= 55:
        for first, count in [(169, 128), (169, 80), (169, 81), (267, 127), (269, 128)]:
            compare("PMC10768388", [first, 57, 64], [count, 26, 38])
        compare("PMC6896598", [155, 327], [66, 174])
    if n >= 75:
        for events in (15, 13):
            compare("PMC7889250", [11, 20, 9], [7, events, 8])
        for events in (41, 48):
            contrast("PMC8615363", 111, 405, events, 98)
        compare("PMC7062758", [48, 83], [27, 56])
        print("PMC7695122 OR from coefficient", exp(-1.848))
        contrast("PMC6155548", 128, 476, 11, 43)
        for users, others, events in [(80, 42, 24), (80, 42, 27), (80, 42, 28), (81, 41, 28)]:
            compare("PMC6966973", [users, others], [63, events])
        pooled()
    if n >= 95:
        half = 2.201*1.85/sqrt(10.63)  # Two-sided 95% t critical value at 11 df.
        print("PMC5650135 implied df and t limits", 10.63*(1-.492)/.492, 1.85-half, 1.85+half)
        compare("PMC5870296", [377, 261], [150, 81])
        compare("PMC5036728", [375, 102], [10, 0])
        compare("PMC5036728", [656, 113], [10, 0])
        for count in (32, 34):
            contrast("PMC4189933", 20, 57, count, 129)
            print("PMC4189933 Table 3 cases and total", sum([28, 10, count, 20, 17, 7, 12, 12]),
                  sum([101, 33, 129, 57, 88, 30, 127, 40]))
        print("PMC4189933 Table 1 cases and total", 49+89, 156+435)
        for males, total in [(346, 588), (346, 585), (348, 588)]:
            compare("PMC4281071", [total, 286], [males, 170])
        contrast("PMC3432556", 1, 8, 18, 193)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-xml", action="store_true", help="Compare cached v1 sources")
    parser.add_argument("--write", action="store_true", help="Refresh calculated fields")
    args = parser.parse_args()
    roster = queue()
    require(len(roster) == len({r["pmcid"] for r in roster}) == 95, "Queue size")
    reviews = {}
    for entry in read(FULL / "direct/reviewed.csv"):
        path = FULL / entry["folder"] / "adjudications.csv"
        for row in read(path):
            if row["verdict"] == "confirmed_numerical_or_table_error":
                reviews.setdefault(row["pmcid"], []).append((path, row))
    path = HERE / "papers.csv"
    results = read(path)
    require(len(results) == len(roster), "Incomplete batch")
    for i, (paper, entry) in enumerate(zip(results, roster), 1):
        key = paper["pmcid"]
        require(key == entry["pmcid"] and key not in SKIP, key)
        pairs = reviews[key]
        require(len(pairs) == (2 if i <= 15 else 1), key)
        rows = [r for _, r in pairs]
        require(all(r["asthma_relevance"] == "direct_asthma" and r["affects_conclusion"].startswith("no")
                    for r in rows), key)
        paper["order"] = str(i)
        paper["review_ids"] = " ".join(r["review_id"] for r in rows)
        require(entry["review_ids"] == paper["review_ids"], key+" IDs")
        require(int(entry["batch"]) == (1 if i <= 15 else 2+(i-16)//20), key+" batch")
        paper["locations"] = " ".join(f"T{r['table_num']}R{r['row_num']}C{r['col_num']}" for r in rows)
        paper["calculation"] = " / ".join(map(compute, rows))
        if not rows[0]["rule"].startswith("ci_"):
            parts = paper["source_cells"].split(" / ")
            require(len(parts) == len(rows), key+" cell count")
            for r, cell in zip(rows, parts):
                values = r["flagged_numbers"].split("|")
                if r["rule"] == "partition_percent":
                    values = values[::2]
                observed = re.findall(r"\d*\.?\d+", cell.replace(",", ""))
                require(list(map(Decimal, observed)) == list(map(Decimal, values)), key+" fraction")
        if args.check_xml:
            cells = " / ".join(source_row(p, r) for p, r in pairs)
            require(cells == paper["source_cells"], key+" "+cells)
        paper["alternative_percentages"] = " ".join(pct(*s.split("/")) for s in paper["test_fractions"].split())
        paper["source"] = rows[0]["source_xml_url"]
        if rows[0]["rule"].startswith("ci_"):
            print(key, "conditional symmetry", diagnose(i, rows[0], paper["source_cells"]))
        require(all(paper[k] for k in ("context", "assessment", "implication_and_limit", "notice")), key)
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(results[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(results)
    if args.write:
        path.write_bytes(out.getvalue().encode())
    require(out.getvalue().encode() == path.read_bytes(), "Calculated fields differ")
    print(len(results), "papers,", len(results)+15, "discrepancies")
    sensitivity()
    later(len(results))


if __name__ == "__main__":
    main()
