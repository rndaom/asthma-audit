"""Reconstruct the five-predictor linear regression in PMC13662873 from aggregates."""

import argparse
import csv
from hashlib import sha256
from io import StringIO
from itertools import product
from math import fsum, sqrt
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
XML_HASH = "801c8797d7a290825dbebcecab8b24d7cdcc903884e367af577cec034fadde5e"
N = 168
K = 5
DF = N - K - 1
LABELS = ("age", "importance", "confidence", "family_routines", "parental_support")
MEANS = [13.94, 67.79, 63.32, 11.20, 61.22, 4.39]
SD = [1.41, 7.46, 10.49, 2.66, 19.95, 2.11]
# Strict lower triangle of Table 1, row by row. Adherence comes last.
CORR = [-.028, -.029, .603, .090, .111, .180, -.145, .242, .233, .163,
        .010, .163, .242, .314, .129]
# Table 2, columns B, SE, t, p. A leading less-than is retained.
PRINT = [(-.006, 2.169, -.053, ".708"), (.006, .112, .216, ".958"),
         (.035, .019, 1.845, ".067"), (.219, .060, 3.651, "<.001"),
         (.004, .008, .502, ".616")]


def verify_source(path):
    data = path.read_bytes()
    if sha256(data).hexdigest() != XML_HASH:
        raise ValueError("Check source version")
    root = ElementTree.fromstring(data)

    def table(name):
        el = root.find(f".//table-wrap[@id='{name}']")
        return [["".join(cell.itertext()).strip().replace("−", "-") for cell in r]
                for r in el.findall(".//tr") if len(r) > 1]

    t1, t2 = table("T1"), table("T2")
    stats = [r for r in t1 if r[0] in ("M", "SD")]
    if [[float(v) for v in r[1:]] for r in stats] != [MEANS, SD]:
        raise ValueError("Check Table 1 means and standard deviations")
    coeffs = [float(v.rstrip("*†")) for r in t1[-5:] for v in r[1:] if v]
    if coeffs != CORR:
        raise ValueError("Check Table 1 correlations")
    printed = [(float(a), float(b), float(c), d) for _, a, b, c, d in t2[-5:]]
    if printed != PRINT:
        raise ValueError("Check Table 2")
    body = " ".join("".join(root.itertext()).split())
    for term in ("168 urban", "SD = 1.40", "F(6, 138) 4.443", "11.0%", "F(6, 162) = 5.110"):
        if term not in body:
            raise ValueError(f"Missing source marker {term}")


def dot(u, v):
    return fsum(a*b for a, b in zip(u, v, strict=True))


def apply(matrix, vector):
    return [dot(row, vector) for row in matrix]


def inverse(corr):
    """Invert the predictor correlation matrix by triangular solves."""
    m = [[0.0]*K for _ in LABELS]
    for i in range(K):
        for j in range(i+1):
            x = 1 if i == j else corr[i*(i-1)//2 + j]
            v = x - dot(m[i][:j], m[j][:j])
            if i == j:
                if v <= 0:
                    raise ValueError("Predictor matrix is not positive definite")
                m[i][j] = sqrt(v)
            else:
                m[i][j] = v / m[j][j]
    result = []
    for k in range(K):
        z = [0.0]*K
        for i in range(K):
            z[i] = (int(i == k) - dot(m[i], z))/m[i][i]
        x = [0.0]*K
        for i in reversed(range(K)):
            x[i] = (z[i] - fsum(m[j][i]*x[j] for j in range(i+1, K)))/m[i][i]
        result.append(x)
    return result


def f_tail(value, num, den):
    """Survival probability from the finite beta series for even residual df."""
    if den % 2 or num <= 0 or den <= 0 or value < 0:
        raise ValueError("Expected positive df, even residual df and nonnegative F")
    r2 = num*value/(num*value + den)
    a = num/2
    terms = [r2**a]
    for j in range(1, den//2):
        terms.append(terms[-1]*(1-r2)*(a+j-1)/j)
    return 1 - fsum(terms)


def fit(means, sd, corr):
    inv = inverse(corr)
    r = corr[-K:]
    beta = apply(inv, r)
    r2 = dot(beta, r)
    if not 0 <= r2 < 1:
        raise ValueError("Invalid full correlation matrix")
    f = DF*r2/(K*(1-r2))
    adj = 1-(1-r2)*(N-1)/DF
    u = [means[j]/sd[j] for j in range(K)]
    scale = sd[-1]*sqrt((1-r2)/DF)
    b = [means[-1] - sd[-1]*dot(beta, u)] + [beta[j]*sd[-1]/sd[j] for j in range(K)]
    se = [scale*sqrt((N-1)/N + dot(u, apply(inv, u)))]
    se.extend(scale*sqrt(inv[j][j])/sd[j] for j in range(K))
    rows = []
    for estimate, error in zip(b, se, strict=True):
        t = estimate/error
        rows.append((estimate, error, t, f_tail(t*t, 1, DF)))
    return rows, (r2, adj, f, f_tail(f, K, DF))


def rounding_bounds():
    """Conservative enclosure using the matrix infinity norm."""
    inv = inverse(CORR)
    r = CORR[-K:]
    beta = apply(inv, r)
    r2 = dot(beta, r)
    norm = max(sum(map(abs, row)) for row in inv)
    delta = .0005
    e = (K-1)*delta
    if norm*e >= 1:
        raise ValueError("No perturbation guarantee")
    db = norm*(delta + e*max(map(abs, beta)))/(1-norm*e)
    di = norm**2*e/(1-norm*e)
    dr = delta*sum(map(abs, beta)) + (sum(map(abs, r))+K*delta)*db
    for i, value in enumerate(beta):
        low = max(0, abs(value)-db)/sqrt((inv[i][i]+di)*(1-r2+dr)/DF)
        high = (abs(value)+db)/sqrt((inv[i][i]-di)*(1-r2-dr)/DF)
        yield LABELS[i], low, high, f_tail(high**2, 1, DF), f_tail(low**2, 1, DF)


def intercept_limits():
    """Upper bounds given the five-slope F, sample size and rounded summaries."""
    u_boxes = []
    for age_sd in (1.41, 1.40):
        sd = [age_sd] + SD[1:K]
        u_boxes.append(list(product(*[((mean-.005)/(s+.005), (mean+.005)/(s-.005))
                                      for mean, s in zip(MEANS[:K], sd, strict=True)])))
    maxima = [0.0, 0.0]
    for corr in product(*[(v-.0005, v+.0005) for v in CORR[:10]]):
        inv = inverse(corr)
        for i, box in enumerate(u_boxes):
            maxima[i] = max(maxima[i], max(dot(u, apply(inv, u)) for u in box))
    r2_min = K*5.1095/(DF+K*5.1095)
    for age_sd, q in zip((1.41, 1.40), maxima, strict=True):
        yield age_sd, r2_min, q, (SD[-1]+.005)*sqrt((1-r2_min)*((N-1)/N+q)/DF)


# Constructed offsets in fractions of a half rounding unit. These are algebraic
# examples only. Their order is MEANS, SD, CORR, and neither is a source record.
EXAMPLES = {
    1.41: [0, 0, 0, 0, 0, 0, -.900, .900, -.900, -.321, -.001, .377,
           .900, -.900, .900, .179, .034, .394, -.900, -.794, .900, -.529,
           -.843, .900, .605, .369, -.001],
    1.40: [.900, .900, .900, .900, .900, -.900, .660, -.900, -.900, -.900,
           -.900, .900, -.900, -.900, -.815, -.295, -.900, .883, -.900, -.900,
           .900, .900, -.900, .357, .557, .550, .453],
}


def example(age_sd):
    offsets = EXAMPLES[age_sd]
    if max(map(abs, offsets)) >= 1:
        raise ValueError("Outside rounding range")
    centers = MEANS + [age_sd] + SD[1:] + CORR
    data = [v + d*(.005 if i < 12 else .0005)
            for i, (v, d) in enumerate(zip(centers, offsets, strict=True))]
    rows, stats = fit(data[:6], data[6:12], data[12:])
    # First two SE and p entries tested one row earlier, other columns unchanged.
    for j, (b, se, t, p) in enumerate(PRINT, 1):
        ref = j-1 if j <= 2 else j
        checks = [(rows[j][0], b), (rows[j][2], t)]
        if j != 1 or age_sd == 1.40:
            checks.append((rows[ref][1], se))
            if p.startswith("<"):
                if not rows[ref][3] < float(p[1:]):
                    raise ValueError("Failed threshold")
            else:
                checks.append((rows[ref][3], float(p)))
        if any(abs(a-b) >= .0005 for a, b in checks):
            raise ValueError(f"Example does not meet listed cell constraints for row {j}")
    if abs(stats[2]-5.110) >= .0005 or abs(stats[0]-.136) >= .0005:
        raise ValueError("Example does not meet joint fit statistics")
    return rows, stats


def results():
    coefficients = [["calculation", "term", "b", "se", "t", "p"]]
    summaries = [["calculation", "total_if_intercept", "df1", "df2", "f", "r2", "adjusted_r2", "p"]]
    for label, solution in (
        ("table_1_midpoints", fit(MEANS, SD, CORR)),
        ("age_sd_from_methods", fit(MEANS, [1.4]+SD[1:], CORR)),
        ("constructed_1.41", example(1.41)),
        ("constructed_1.40", example(1.40)),
    ):
        rows, (r2, adj, f, p) = solution
        for term, row in zip(("intercept", *LABELS), rows, strict=True):
            coefficients.append([label, term, *row])
        summaries.append([label, N, K, DF, f, r2, adj, p])
    for label, num, den, f in (
        ("table_2_implied", 6, 162, 5.110),
        ("table_2_using_five_slopes", 5, 162, 5.110),
        ("results_implied", 6, 138, 4.443),
    ):
        r2 = num*f/(num*f+den)
        summaries.append([label, num+den+1, num, den, f, r2, 1-(1-r2)*(num+den)/den,
                          f_tail(f, num, den)])
    return {
        "coefficients": coefficients,
        "summaries": summaries,
        "rounding": [["term", "abs_t_min_bound", "abs_t_max_bound", "p_min_bound", "p_max_bound"],
                     *rounding_bounds()],
        "intercept": [["age_sd_center", "r2_min", "quadratic_max", "intercept_se_upper_bound"],
                      *intercept_limits()],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml", type=Path, help="Verify manuscript version, input values and text markers")
    parser.add_argument("--write", action="store_true", help="Regenerate the four result files")
    args = parser.parse_args()
    if args.xml:
        verify_source(args.xml)
    for name, rows in results().items():
        stream = StringIO()
        csv.writer(stream, lineterminator="\n").writerows(
            [[f"{v:.9f}" if isinstance(v, float) else v for v in row] for row in rows])
        path = HERE / (name + ".csv")
        data = stream.getvalue().encode()
        if args.write:
            path.write_bytes(data)
        elif path.read_bytes() != data:
            raise ValueError(f"Calculation differs for {name}")
        print(f"{name}  {len(rows)-1} rows")


if __name__ == "__main__":
    main()
