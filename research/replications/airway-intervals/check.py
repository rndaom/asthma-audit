"""Check log-symmetric confidence limits with two-decimal rounding."""
from decimal import Decimal as D
from hashlib import sha256
from math import erfc, exp, log, sqrt
from pathlib import Path
import re
from statistics import NormalDist
import sys


def compatible(est, low, high):
    half = D(".005")
    return ((est-half)**2 <= (low+half)*(high+half)
            and (est+half)**2 >= (low-half)*(high-half))


def verify_workbooks(paths):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "supplements/content"))
    from static_cells import legacy
    hashes = ["ba97357a375ba944d42bdf47e8896584d0777d4e4082fbd92fbc68d0882c266b",
              "777f8343aaffc60ecdeea8823090a01e08957ce88a4731c179f88f3839a70896"]
    sheets = []
    for path, digest in zip(paths, hashes, strict=True):
        raw = Path(path).read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError("Expected Won S3 followed by Han S1")
        sheets.append(legacy(raw)[1])
    won, han = sheets
    assert float(won[3, 4]) == .097 and "Age" in won[3, 1]
    assert "Asthma" in han[17, 1] and "rhinitis" in han[31, 1]
    for name, cells, rows, cols in [
        ("Won S3", won, [3, 4, 7, 8, *range(11, 18)], [3]),
        ("Han S1", han, [start+i for start in (5, 19, 33, 47) for i in range(0, 12, 2)], range(4, 10)),
    ]:
        failed = []
        for row in rows:
            for col in cols:
                values = re.findall(r'\d+\.\d+', cells[row, col])
                if not compatible(*map(D, values)):
                    failed.append((row, col, values))
        print(name, len(rows)*len(cols), "intervals, non-overlap:", failed)


def main():
    if len(sys.argv) > 1:
        verify_workbooks(sys.argv[1:])
    for label, triple in [("Won C3", "1.05 0.99 1.19"), ("Han H35", "1.56 1.52 1.58"),
                          ("Han I35", "1.56 1.53 1.58")]:
        est, lo, hi = map(D, triple.split())
        print(label, "compatible", compatible(est, lo, hi), "squared estimate",
              (est-D(".005"))**2, (est+D(".005"))**2, "endpoint product",
              (lo-D(".005"))*(hi-D(".005")), (lo+D(".005"))*(hi+D(".005")))
    z = NormalDist().inv_cdf(.975)
    se = log(1.19/.99)/(2*z)
    print(f"Won P from interval width and estimate: {erfc(log(1.05)/(se*sqrt(2))):.4f}")
    se_from_p = log(1.05)/NormalDist().inv_cdf(1-.097/2)
    print("Won CI from P and estimate:", [round(1.05*exp(j*z*se_from_p), 4) for j in (-1, 1)])


if __name__ == "__main__":
    main()
