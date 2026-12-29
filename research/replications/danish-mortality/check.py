"""Reported mortality counts and necessary interval bounds for PMID 34607861."""

import argparse
import csv
import hashlib
import importlib.util
import math
import re
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "precision", ROOT.parent / "direct-asthma-p-range-2" / "precision.py")
precision = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(precision)

DIGEST = "c421c1aea363e5acce69a683bbef50a52770c4eee895daf53e6f6af1c56760b9"
# Rows count all XML tr elements, starting with the column headings.
# Total, alive, dead. Retain all printed counts, even when totals disagree.
N = (785, 709, 76)
COUNTS = {
    2: ("Age 50–55", 50, 44, 6), 3: ("Age 55–60", 155, 136, 19),
    4: ("Age 60–65", 580, 529, 51), 5: ("Men", 290, 136, 19),
    8: ("Never smoked", 351, 318, 33), 9: ("Previous smoker", 260, 241, 33),
    10: ("Current smoker", 174, 150, 19), 13: ("Environmental smoke", 449, 403, 46),
    14: ("Active", 432, 404, 28), 16: ("Employed", 612, 559, 53),
    18: ("Single", 45, 35, 10), 19: ("Married", 558, 507, 51),
    20: ("Divorced", 136, 125, 11), 21: ("Widowed", 46, 42, 4),
    23: ("Schooling under 8 years", 223, 198, 25),
    24: ("Schooling 8–10 years", 395, 361, 34),
    25: ("Schooling 10 or more years", 167, 150, 23),
    27: ("Prior myocardial infarction", 13, 9, 4),
    28: ("Stroke", 4, 3, 1), 29: ("Diabetes", 13, 8, 5),
    30: ("Hypertension", 155, 126, 29),
    31: ("High cholesterol", 46, 45, 1),
}
# Table 2, univariate and multivariate columns. All non-reference estimates.
INTERVALS = [
    (4, "Age 55–60", (0.84, 0.33, 2.14), None),
    (5, "Age 60–65", (0.76, 0.28, 2.08), None),
    (8, "Male", (1.76, 1.12, 2.75), (1.83, 1.14, 2.93)),
    (11, "Overweight", (1.56, 0.93, 2.63), None),
    (12, "Obesity", (1.52, 0.79, 2.91), None),
    (15, "Previous smoker", (0.67, 0.38, 1.18), (0.59, 0.33, 1.05)),
    (16, "Current smoker", (1.64, 0.96, 2.78), (1.39, 0.81, 2.38)),
    (19, "Active", (0.47, 0.29, 0.74), (0.53, 0.33, 0.85)),
    (21, "Fruit intake", (0.91, 0.76, 1.07), None),
    (24, "Not employed", (1.17, 0.70, 1.96), (1.04, 0.87, 1.25)),
    (26, "Single", (2.77, 1.40, 5.48), (2.16, 2.06, 4.40)),
    (28, "Divorced", (0.79, 0.41, 1.51), (0.76, 0.40, 1.47)),
    (29, "Widowed", (0.83, 0.30, 2.30), (1.15, 0.40, 3.27)),
    (32, "Prior myocardial infarction", (2.87, 1.04, 7.89), None),
    (35, "Stroke", (1.58, 0.22, 11.43), None),
    (38, "Diabetes", (3.58, 1.44, 8.90), (2.42, 0.96, 6.11)),
    (41, "Hypertension", (2.57, 1.61, 4.09), (2.47, 1.54, 3.95)),
]
ABSTRACT_MALE = (1.83, 1.14, 2.38)


def verify_xml(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Expected the checked first version of PMC8491292")
    doc = ET.fromstring(raw)

    def text(elem):
        return "".join(elem.itertext())

    def table(key):
        return [[text(c).strip() for c in tr] for tr in
                doc.find(f'.//table-wrap[@id="{key}"]').iter('tr')]

    t1, t2 = table("T1"), table("T2")
    assert len(t1) == 31 and len(t2) == 41
    assert tuple(int(re.search(r'\d+', c)[0]) for c in t1[0][1:]) == N
    assert t1[5][1:] == ["26.5 (12)", "26.4 (4.2)", "27.1 (4.6)"]
    for row, (_, *values) in COUNTS.items():
        assert [int(cell.split()[0]) for cell in t1[row-1][1:]] == values, row
    observed = set()
    for i, cells in enumerate(t2, 1):
        for j, cell in enumerate(cells[1:], 1):
            if ' to ' in cell:
                observed.add((i, j, tuple(map(float, re.findall(r'\d+\.\d+', cell)))))
    expected = {(i, j, item) for i, _, a, b in INTERVALS
                for j, item in enumerate((a, b), 1) if item is not None}
    assert expected == observed, expected.symmetric_difference(observed)
    assert re.search(r'1\.83\D+95\s*%\s*CI\D+1\.14\D+2\.38',
                     text(doc.find('.//article-meta/abstract')))


def counts():
    for row, (label, total, alive, dead) in COUNTS.items():
        yield dict(xml_row=row, label=label, total=total, alive=alive, dead=dead,
                   alive_plus_dead_minus_total=alive+dead-total)


def estimates():
    for row, label, crude, adjusted in INTERVALS:
        for column, values in (("univariate", crude), ("multivariate", adjusted)):
            if values:
                yield row, label, column, values
    yield "abstract", "Male", "abstract", ABSTRACT_MALE


def checks():
    for row, label, column, (hr, lo, hi) in estimates():
        b = precision.bounds(N[2], hr, lo, hi)
        result = dict(xml_row=row, label=label, location=column, hr=f"{hr:.2f}",
                      lower=f"{lo:.2f}", upper=f"{hi:.2f}",
                      log_midpoint_possible=b["log_symmetric_center_possible"])
        for key in ("min_events_by_width", "below_width_bound", "too_close_left",
                    "too_close_right", "max_log_se_from_width", "min_log_se"):
            value = b[key]
            if isinstance(value, float):
                value = f"{value:.6f}"
            result[key] = "NA" if row == 21 else value
        yield result


def pooled_sd(n1, mean1, sd1, n2, mean2, sd2):
    ss = ((n1-1)*sd1**2 + (n2-1)*sd2**2
          + n1*n2/(n1+n2)*(mean1-mean2)**2)
    return math.sqrt(ss/(n1+n2-1))


def save(name, data):
    rows = list(data)
    with (ROOT / name).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml", type=Path, help="Optional deposited PMC8491292.1.xml")
    args = parser.parse_args()
    if args.xml:
        verify_xml(args.xml)
    save("counts.csv", counts())
    save("intervals.csv", checks())
    for group in ((2, 3, 4), (8, 9, 10), (18, 19, 20, 21), (23, 24, 25)):
        print(group, [sum(COUNTS[j][i] for j in group) for i in range(1, 4)])
    # Table 1 row 6. Use upper SD limits and the largest mean separation.
    print("BMI sample SD upper bound", pooled_sd(709, 26.35, 4.25, 76, 27.15, 4.65))
    print("Maximum adjusted and unadjusted log precision from 76 deaths", N[2]/4)
    print("Minimum endpoint ratio", math.exp(4*precision.Z/math.sqrt(N[2])))


if __name__ == "__main__":
    main()
