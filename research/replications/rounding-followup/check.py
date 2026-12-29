"""Rebuild the sensitivity checks from the 17 frozen direct review files."""
import argparse
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from io import StringIO
from math import erfc, sqrt
from pathlib import Path
import re
from urllib.parse import urlencode
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
SKIP = {
    "REV5000-54", "REV5000-55", "REV5000-56",
    "REV7500-68", "REV7500-69", "REV7500-70", "REV7500-72", "REV7500-73",
    "REV7500-75", "REV7500-76", "REV7500-78", "REV7500-79",
    "REV15000-94", "REV15000-95",
}


def queue():
    rows = {}
    for start in range(0, 40001, 2500):
        source = HERE.parents[1] / "fulltext" / f"review-{start:04}" / "adjudications.csv"
        with source.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if row["verdict"] == "indeterminate_requires_raw_data_or_source":
                    key = row["review_id"]
                    assert key not in rows
                    rows[key] = row
    assert len(rows) == 40 and SKIP <= rows.keys()
    return {k: r for k, r in rows.items() if k not in SKIP}


def verify_xml(r, folder):
    name = r["source_xml_url"].split("/")[-1]
    raw = (folder / name).read_bytes()
    if sha256(raw).hexdigest() != r["sha256"]:
        raise ValueError(f"Unexpected article version for {name}")
    table = ET.fromstring(raw).findall(".//table-wrap")[int(r["table_num"])-1]
    rows = table.findall(".//tr")
    cells = ["".join(c.itertext()).replace("−", "-").replace(",", "")
             for c in rows[int(r["row_num"])-1]]
    a, b, c = map(D, r["flagged_numbers"].split("|"))
    numbers = [D(x) for x in re.findall(r"-?(?:\d*\.\d+|\d+)", cells[int(r["col_num"])-1])]
    if r["review_id"] == "REV5000-73":
        assert cells[2:6] == ["55/65 (91.7)", "185/220 (88.1)", "80/85 (94.1)", "80/80 (100)"]
    if r["rule"] == "partition_percent":
        assert numbers == [a, c] and str(int(b)) in "".join(rows[0].itertext())
    elif r["rule"] == "fraction_percent":
        assert numbers == [a, b, c]
    elif r["rule"] == "two_sided_bound":
        assert (D(cells[3]), D(cells[4])) == (a, b)
    else:
        offset = 2 if r["review_id"] == "REV10000-07" else 1
        assert (D(cells[offset]), D(cells[offset+1]), numbers[0]) == (a, b, c)


def unit(x):
    return D(1).scaleb(x.as_tuple().exponent)


def nearest(x, u):
    return x.quantize(u, rounding=ROUND_HALF_UP)


def bounds(x, truncate=False):
    if truncate:
        return sorted((x, x + unit(x).copy_sign(x)))
    return x-unit(x)/2, x+unit(x)/2


def percent(key, a, b, c):
    if key == "REV2500-32":
        b += a
    if key in ("REV10000-01", "REV12500-38", "REV2500-50"):
        c = c.quantize(D(1))
    u = unit(c)
    x = 100*a/b
    text = f"{a}/{b} = {x:.6f}% vs {c}%"
    if key == "REV5000-73":
        assert nearest(100*D(55)/60, D(".1")) == D("91.7")
        assert 60 + 210 + 85 + 80 == 435
    if key in ("REV5000-73", "REV5000-75"):
        lo, hi = 100*(a-2)/(b+2), 100*(a+2)/(b-2)
        alt = 435 if key == "REV5000-73" else 210
        assert hi < c-u/2 and nearest(100*a/alt, u) == c
        return text, "Outside count bounds", f"Nearest five gives {lo:.4f} to {hi:.4f}%. Using {alt} instead gives {100*a/alt:.4f}%."
    mid = nearest(x, u/10)
    direct, twice = nearest(x, u), nearest(mid, u)
    assert direct != c
    if twice == c:
        return text, "Two-stage fit", f"Direct {direct}%. Via {mid}% gives {twice}%."
    if (x//u)*u == c:
        return text, "Truncation fit", f"Direct and via {mid}% give {direct}%. Dropping digits gives {c}%."
    assert (x//u+1)*u == c
    return text, "Upward rounding only", f"Direct and via {mid}% give {direct}%. Rounding upward gives {c}%."


def odds(beta, ratio):
    lo, hi = bounds(beta)
    left, right = bounds(ratio)
    assert hi.exp() < left or lo.exp() > right
    possible = []
    for cut_b, cut_or, label in [(False, True, "OR"), (True, False, "coefficient"), (True, True, "both")]:
        a, b = bounds(beta, cut_b)
        c, d = bounds(ratio, cut_or)
        if max(a.exp(), c) < min(b.exp(), d):
            possible.append(label)
    text = f"exp({beta}) = {beta.exp():.7f} vs {ratio}"
    alt = "Truncation fits for " + ", ".join(possible) + "." if possible else "Neither truncation nor nearest fits."
    return text, "Truncation fit" if possible else "No rounding fit", (
        f"Nearest gives [{lo.exp():.8f}, {hi.exp():.8f}] vs [{left}, {right}]. {alt}")


def t_tail(t, df):
    # Two-sided Student t tail for even df, by the incomplete beta recurrence.
    u = t/sqrt(df+t*t)
    term = total = u
    for k in range(2, df, 2):
        term *= (k-1)/k * (1-u*u)
        total += term
    return 1-total


def test_pair(key, t, p):
    low = erfc(float(bounds(t)[1])/sqrt(2))
    assert low > float(bounds(p)[1])
    n, m, gap, a, b = ((520, 194, .17, 3.05, 2.91) if key == "REV10000-20"
                       else (31, 31, .28, 5.20, 5.17))
    candidates = []
    for sign in (-1, 1):
        x, y = a-sign*.005, b-sign*.005
        pooled = ((n-1)*x*x+(m-1)*y*y)/(n+m-2)
        for variance in [pooled*(1/n+1/m), x*x/n+y*y/m]:
            candidates.append((gap+sign*.01)/sqrt(variance))
    text = f"t={t}, P={p}, normal lower bound {low:.7f}"
    probe = .266 if n == 520 else .259
    if n == 520:
        assert nearest(D(str(t_tail(probe, n+m-2))), unit(p)) == p
    else:
        assert erfc(probe/sqrt(2)) > float(bounds(p)[1])
    return text, "Outside two-sided bound", (
        f"Full groups {n}/{m} imply |t| {min(candidates):.4f} to {max(candidates):.4f}. "
        f"At {probe} with {n+m-2} df, P={t_tail(probe, n+m-2):.6f}.")


def calculate(key, row):
    a, b, c = map(D, row["flagged_numbers"].split("|"))
    rule = row["rule"]
    if rule.endswith("_percent"):
        return percent(key, a, b, c)
    if rule == "beta_exp":
        if key == "REV2500-42":
            witness = D("0.4089")
            assert witness//unit(a)*unit(a) == a and nearest(witness.exp(), unit(c)) == c
        return odds(a, c)
    if rule == "two_sided_bound":
        return test_pair(key, a, b)
    assert rule == "beta_stat"
    lo, hi = bounds(a)[0]/bounds(b)[0], bounds(a)[1]/bounds(b)[1]
    mid = nearest(a/b, unit(c)/10)
    assert lo > bounds(c)[1] and nearest(mid, unit(c)) == c
    return (f"{a}/{b} = {a/b:.7f} vs {c}", "Two-stage fit",
            f"Nearest inputs give [{lo:.7f}, {hi:.7f}]. Via {mid} gives {c}.")


LABELS = {
    "REV0-30": "Loculated pneumothorax, air leak over two days",
    "REV2500-18": "Weighted mode",
    "REV2500-32": "LTRA use, stable or increased IgE",
    "REV2500-42": "Male sex",
    "REV2500-50": "Symptoms, full-term group",
    "REV5000-20": "mMRC score",
    "REV5000-73": "SABA prescriptions, overall",
    "REV5000-75": "SABA prescriptions, one to three exacerbations",
    "REV10000-01": "Age 60 or older, round two",
    "REV10000-07": "Crohn's disease",
    "REV10000-08": "September events, sensitized",
    "REV10000-20": "Right postoperative Lund–Mackay score",
    "REV10000-41": "Asthma by right anterior insula interaction",
    "REV10000-50": "Gender",
    "REV10000-51": "Eosinophil count",
    "REV12500-23": "Coronary disease, survivors",
    "REV12500-26": "Vasoactive support, survivors",
    "REV12500-28": "Dialysis, non-survivors",
    "REV12500-30": "Low leukocyte count, survivors",
    "REV12500-38": "Emphysema, psoriasis group",
    "REV12500-70": "Age, asthma and control groups",
    "REV15000-17": "Asthma without type 1 diabetes",
    "REV15000-37": "Food allergy, obesity and asthma",
    "REV15000-40": "Stage III asthma column, Yamaguchi threshold",
    "REV17500-40": "Hospital since 2018, under 40",
    "REV17500-41": "Betel nut use, overall",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml", type=Path, help="Folder of versioned article XMLs")
    parser.add_argument("--print-csv", action="store_true", help="Write the recalculation to standard output")
    args = parser.parse_args()
    rows = queue()
    assert rows.keys() == LABELS.keys()
    output = StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["review_id", "pmcid", "relevance", "table", "row", "column", "measure",
                     "comparison", "disposition", "sensitivity", "article", "source_xml",
                     "europe_pmc", "crossref_updates"])
    for k, r in rows.items():
        if args.xml:
            verify_xml(r, args.xml)
        writer.writerow([k, r["pmcid"], r["asthma_relevance"], r["table_num"], r["row_num"],
                         r["col_num"], LABELS[k], *calculate(k, r), "https://doi.org/"+r["doi"],
                         r["source_xml_url"], "https://europepmc.org/articles/"+r["pmcid"],
                         "https://api.crossref.org/works?"+urlencode({"filter": "updates:"+r["doi"], "rows": 5})])
    if args.print_csv:
        print(output.getvalue(), end="")
    else:
        if output.getvalue().encode() != (HERE/"dispositions.csv").read_bytes():
            raise ValueError("Recalculation differs from dispositions.csv")
        print("Matched", len(rows), "rows across", len({r["pmcid"] for r in rows.values()}), "papers")


if __name__ == "__main__":
    main()
