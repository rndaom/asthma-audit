"""Compare paired published summary values and test a specified arithmetic scenario."""
import argparse
import csv
import hashlib
import io
from decimal import Decimal as D, localcontext
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
SOURCES = {
    "babar.pdf": "2d0a03d213ca742c9ee4284b5bb3464b1ae1dbd1bd735f771ea8ea561696b7a6",
    "atta.pdf": "c72b6df2cdd480984a1a872d4202955d921611fc38dee2d3ffc651e7b7ed760c",
    "deposit.pdf": "f167aaa9c0e412e72f8635d4cf3d5d3bc5f5451b0ba11c3f52cad41b6790ed2f",
    "PMC5673723.1.xml": "201c2efc979624ae42f0265a6e3bcd86e88571d525cd006d71b75f31c828b5a8",
}
FIELDS = ("a_mean", "a_spread", "b_mean", "b_spread", "p")
ROWS = (
    ("I", "age", r"age"),
    ("I", "body_mass_index", r"bmi"),
    ("I", "asthma_duration", r"duration of asthma"),
    ("I", "vitamin_d_before", r"pre.treatment vit"),
    ("I", "fev1_before", r"pre.treatment fev"),
    ("II", "fev1_before", r"fev\s*1 at baseline"),
    ("II", "fev1_month1", r"fev\s*1 at 1 month"),
    ("II", "fev1_month2", r"fev\s*1 at 2 month"),
    ("II", "fev1_month3", r"fev\s*1 at 3 month"),
)


def require(condition, context):
    if not condition:
        raise ValueError(context)


def extract(lines):
    """Check the row labels as well as the values and their order."""
    out = []
    for line in lines:
        numbers = re.findall(r"\d+\.\d+", line)
        if len(numbers) < 5:
            continue
        require(len(out) < len(ROWS) and len(numbers) == 5, "Unexpected table layout")
        require(re.match(ROWS[len(out)][2], line.strip(), re.I), f"Check label on row {len(out)+1}")
        out.append(numbers)
    require(len(out) == len(ROWS), "Missing table rows")
    return out


def original(path, key):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == SOURCES[key], f"Different bytes for {key}")
    if key.endswith(".xml"):
        tables = ET.parse(path).findall(".//table-wrap")
        require(len(tables) == 2, "Unexpected XML table count")
        return extract(" ".join("".join(c.itertext()) for c in row)
                       for t in tables for row in t.findall(".//tr"))
    pages = subprocess.check_output(["pdftotext", "-layout", str(path), "-"]).decode().split("\f")
    return extract(line for page in pages[1:2 if key == "babar.pdf" else 3]
                   for line in page.splitlines())


def p98(t):
    """Two-sided t probability by the even-degrees-of-freedom recurrence."""
    x = abs(t) / (D(98) + t*t).sqrt()
    term = integral = x
    for k in range(2, 98, 2):
        term *= D(k - 1) / k * (1 - x*x)
        integral += term
    return 1 - integral


def scenario(row):
    """Two independent groups of 50. Bound the p-value under input rounding."""
    a, s, b, u, printed = map(D, row)
    gap = abs(a - b)
    q = D("0.005")
    half = D(1).scaleb(printed.as_tuple().exponent) / 2

    def se(change):
        return (((s + change)**2 + (u + change)**2) / 50).sqrt()

    t = gap / se(0)
    low = p98((gap + 2*q) / se(-q))
    high = p98(max(D(0), gap - 2*q) / se(q))
    require(low <= p98(t) <= high, "Invalid rounding bounds")
    return [f"{t:.6f}", *(f"{v:.9g}" for v in [p98(t), low, high]),
            "yes" if low <= printed + half and high >= printed - half else "no"]


def audit(args):
    with (HERE / "comparisons.csv").open(newline="") as stream:
        table = list(csv.reader(stream, strict=True))
    require(table[0] == ["table", "measure"] +
            [f"{key}_{year}" for year in (2017, 2019) for key in FIELDS], "Unexpected header")
    pairs = table[1:]
    require(len(pairs) == len(ROWS), "Unexpected comparison count")
    for row, (roman, key, _) in zip(pairs, ROWS):
        require(len(row) == 12 and row[:2] == [roman, key], f"Check {key}")
    early = [r[2:7] for r in pairs]
    late = [r[7:12] for r in pairs]
    if args.pdf_dir:
        for name, data in [("babar.pdf", early), ("atta.pdf", late), ("deposit.pdf", late)]:
            require(original(args.pdf_dir / name, name) == data, f"Transcription mismatch in {name}")
    if args.xml:
        require(original(args.xml, "PMC5673723.1.xml") == early, "XML transcription mismatch")

    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(["measure", "printed_p_2017", "printed_p_2019", "abs_t98", "p98",
                  "p98_min_rounding", "p98_max_rounding", "agrees_2017_with_rounding"])
    seen = {}
    same = padded = total = 0
    for (_, key, _), a, b in zip(ROWS, early, late):
        same += sum(D(x) == D(y) for x, y in zip(a, b))
        padded += sum(x + "0" == y for x, y in zip(a, b))
        total += len(a)
        if key in seen:
            require(seen[key] == (a, b), "Within-paper baseline rows differ")
            continue
        seen[key] = a, b
        out.writerow([key, a[-1], b[-1], *scenario(a)])
    distinct = [(x, y) for a, b in seen.values() for x, y in zip(a, b)]
    print(f"Same value {same}/{total}, one extra trailing zero {padded}/{total}")
    print(f"Excluding the repeated baseline row {sum(D(x)==D(y) for x,y in distinct)}/{len(distinct)}"
          f" across {len(seen)} comparisons")
    require(same == padded == total, "Recheck nonmatching transcriptions against both PDFs")
    target = HERE / "arithmetic.csv"
    if args.write:
        target.write_bytes(buf.getvalue().encode())
    else:
        require(target.read_bytes() == buf.getvalue().encode(), "Arithmetic differs from file")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-dir", type=Path, help="Folder holding the three named public PDFs")
    parser.add_argument("--xml", type=Path, help="Optional version 1 XML for PMC5673723")
    parser.add_argument("--write", action="store_true", help="Regenerate arithmetic.csv")
    with localcontext() as ctx:
        ctx.prec = 70
        audit(parser.parse_args())
