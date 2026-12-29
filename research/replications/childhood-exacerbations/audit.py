"""Aggregate consistency checks on Tables I–III and E2 of Turner et al. (PMID 26774659)."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
from math import erfc, exp, log, sqrt
from pathlib import Path
import re
from statistics import NormalDist
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
DIGEST = "c25e8e76ff716938cd202b52ad79a3b1b656a5dd82f48a4b58bde246d787fcef"
SITES = ("BREATHE", "GALA II", "PACMAN", "PAGES", "PASS")
GROUPS = ("SABA", "ICS", "ICS+LABA", "ICS+LTRA", "ICS+LABA+LTRA")
GENO = ("AA", "AG", "GG")
Z = NormalDist().inv_cdf(0.975)


def serialize(rows):
    stream = StringIO()
    csv.writer(stream, lineterminator="\n").writerows(rows)
    return stream.getvalue().encode()


def source(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected XML. Check the article version.")
    root = ET.parse(path)
    tables = {t.get("id"): [["".join(c.itertext()).strip() for c in r]
              for r in t.findall(".//tr")] for t in root.findall(".//table-wrap")}
    a, b, c = (tables[k] for k in ("T1", "T2", "T3"))
    if tuple(b[1][:5]) != SITES or tuple(c[0][1:]) != SITES or tuple(c[1]) != GENO * 5:
        raise ValueError("Check column labels")
    cohort = [["site", "total", "recent", "recent_pct", *GENO]]
    cells = [["site", "group", "i_n", "i_pct", "ii_n", "ii_or", "ii_lower", "ii_upper",
              *[g + suffix for g in GENO for suffix in ("_recent", "_total", "_pct")]]]
    pooled = [["group", "omitted", "ii_n", "ii_or", "ii_lower", "ii_upper", "ii_p"]]

    def nums(cell):
        return re.findall(r"\d+(?:\.\d+)?", cell)

    for i, site in enumerate(SITES):
        pct, recent = nums(a[4][-5+i])
        cohort.append([site, nums(a[0][-5+i])[0], recent, pct,
                       *(nums(a[j][-5+i])[1] for j in (10, 11, 12))])
        for j, group in enumerate(GROUPS):
            if (i, j) == (4, 0):
                if b[2][5] != "*" or c[2][-3:] != ["0"] * 3:
                    raise ValueError("Unexpected empty treatment")
                continue
            p, n = nums(a[13+j][-5+i])
            estimate, low, high, model_n = nums(b[2+j][1+i])
            raw = [v for col in c[2+j][1+3*i:4+3*i] for v in nums(col)]
            if len(raw) != 9:
                raise ValueError(f"Check Table III {site} {group}")
            cells.append([site, group, n, p, model_n, estimate, low, high, *raw])
    for j, group in enumerate(GROUPS):
        for name, cell in zip(("none", "GALA II"), b[2+j][-2:]):
            estimate, low, high, n, p = nums(cell)
            pooled.append([group, name, n, estimate, low, high, p])
    return {"cohorts": cohort, "groups": cells, "printed_pools": pooled}


def read(name):
    with (HERE / (name + ".csv")).open(newline="") as f:
        data = list(csv.DictReader(f, strict=True))
    if not data or any(None in r or None in r.values() for r in data):
        raise ValueError(name)
    return data


def total(rows, field):
    return sum(int(row[field]) for row in rows)


def audit_counts(cohorts, rows):
    result = [["site", "i_total", "i_group_sum", "ii_group_sum", "iii_total_as_printed",
               "iii_total_if_pacman_9", "i_recent", "iii_recent", "unlisted_n_scenario",
               "recent_upper_bound", "minimum_unexplained_gap", "i_without", "iii_triple_without",
               "triple_excess_over_cohort_without",
               *[g + "_shortfall_scenario" for g in GENO]]]
    for site in cohorts:
        group = [r for r in rows if r["site"] == site["site"]]
        n, recent = int(site["total"]), int(site["recent"])
        raw_counts = [total(group, g + "_total") for g in GENO]
        corrected = [total(group, g + "_scenario") for g in GENO]
        attacks = sum(total(group, g + "_recent") for g in GENO)
        missing = n - sum(corrected)
        if missing < 0:
            raise ValueError("Treatment rows exceed cohort")
        maximum = attacks + missing
        triple = next(r for r in group if r["group"] == "ICS+LABA+LTRA")
        without = sum(int(triple[g+"_total"])-int(triple[g+"_recent"]) for g in GENO)
        result.append([site["site"], n, total(group, "i_n"), total(group, "ii_n"),
                       sum(raw_counts), sum(corrected), recent, attacks, missing, maximum,
                       max(0, recent - maximum, attacks - recent), n-recent, without, max(0, without-(n-recent)),
                       *(int(site[g]) - v for g, v in zip(GENO, corrected))])
    return result


def pools(rows, printed):
    """Approximate inverse variance combination from rounded odds ratios and limits."""
    result = [["group", "omitted", "k", "i_group_sum", "ii_group_sum", "iii_sum_scenario",
               "reported_n", "reported_or", "reported_lower", "reported_upper", "reported_p",
               "recalculated_or", "recalculated_lower", "recalculated_upper", "recalculated_p"]]
    for group in GROUPS:
        for omit in ("none", "GALA II", "PASS"):
            keep = [r for r in rows if r["group"] == group and r["site"] != omit]
            entries = []
            for r in keep:
                se = log(float(r["ii_upper"]) / float(r["ii_lower"])) / (2*Z)
                entries.append((log(float(r["ii_or"])), 1/se**2))
            info = sum(w for _, w in entries)
            mean = sum(y*w for y, w in entries) / info
            half = Z / sqrt(info)
            p = erfc(abs(mean) * sqrt(info/2))
            original = printed.get((group, omit), {})
            result.append([group, omit, len(keep), total(keep, "i_n"), total(keep, "ii_n"),
                           sum(total(keep, g + "_scenario") for g in GENO),
                           *(original.get(k, "") for k in ("ii_n", "ii_or", "ii_lower", "ii_upper", "ii_p")),
                           *(f"{v:.6f}" for v in (exp(mean), exp(mean-half), exp(mean+half), p))])
    return result


def subset_bound(row):
    """Necessary, insufficient precision bound for unweighted additive logistic regression."""
    n = int(row["ii_n"])
    source = [int(row[g + "_total"]) for g in GENO]
    hi, lo = float(row["ii_upper"]), float(row["ii_lower"])
    widest_se = log((hi + .005) / (lo - .005)) / (2*Z)
    needed = 1 / widest_se**2
    out = [["AA", "AG", "GG", "AA_omitted", "AG_omitted", "GG_omitted",
            "max_information", "minimum_information_needed"]]
    n_checked = 0
    for aa in range(source[0] + 1):
        for gg in range(source[2] + 1):
            ag = n - aa - gg
            if not 0 <= ag <= source[1]:
                continue
            n_checked += 1
            upper = (aa + gg - (aa - gg)**2/n)/4
            if upper >= needed:
                out.append([aa, ag, gg, source[0]-aa, source[1]-ag, source[2]-gg,
                            f"{upper:.6f}", f"{needed:.6f}"])
    print(f"PASS subset bound: {len(out)-1} of {n_checked} compositions survive a necessary check")
    return out


def lower_limit(ranges, maximize):
    """Extreme lower confidence limit for independent log-effect and weight boxes."""
    # For a fixed total weight, fill weights in order of the chosen log effects.
    # This minimizes (or maximizes) the numerator while the margin stays fixed.
    items = sorted(((r[int(maximize)], r[2], r[3]) for r in ranges), reverse=maximize)
    weight = sum(a for _, a, _ in items)
    numerator = sum(y*a for y, a, _ in items)
    limits = []
    for y, low, high in items:
        end = weight + high - low
        # Over this segment log(limit) = y + offset/W - Z/sqrt(W).
        offset = numerator - y*weight
        candidates = [weight, end]
        if offset > 0:
            stationary = (2*offset/Z)**2
            if weight < stationary < end:
                candidates.append(stationary)
        limits.extend(y + offset/w - Z/sqrt(w) for w in candidates)
        weight = end
        numerator += (high-low)*y
    return exp((max if maximize else min)(limits))


def appendix_pools(entries):
    """Table E2 sensitivity and conservative rounding enclosures."""
    rows = [["omitted", "n", "or", "lower", "upper", "p",
             "lower_rounding_min_bound", "lower_rounding_max_bound",
             "incompatible_site_centers"]]
    for omit in ((), ("PASS",), ("PACMAN",), ("PACMAN", "PASS")):
        point = []
        ranges = []
        incompatible = []
        keep = [r for r in entries if r["site"] not in omit]
        for r in keep:
            effect, lo, hi = (float(r[k]) for k in ("odds_ratio", "lower", "upper"))
            eps = 0.005
            if ((effect-eps)**2 > (lo+eps)*(hi+eps) or
                    (effect+eps)**2 < (lo-eps)*(hi-eps)):
                incompatible.append(r["site"])
            point.append((log(effect), (2*Z/log(hi/lo))**2))
            ranges.append((log(effect-eps), log(effect+eps),
                           (2*Z/log((hi+eps)/(lo-eps)))**2,
                           (2*Z/log((hi-eps)/(lo+eps)))**2))
        weight = sum(w for _, w in point)
        m = sum(y*w for y, w in point)/weight
        half = Z/sqrt(weight)
        p = erfc(abs(m)*sqrt(weight/2))
        min_limit = lower_limit(ranges, False)
        max_limit = lower_limit(ranges, True)
        rows.append(["+".join(omit) or "none", total(keep, "n"),
                     *(f"{v:.7f}" for v in (exp(m), exp(m-half), exp(m+half), p,
                                           min_limit, max_limit)),
                     "+".join(incompatible) or "none"])
    return rows


def all_treatment_bound(site, entry):
    """Check the separate all-treatment interval from the public manuscript appendix."""
    estimate, lo, hi = (float(entry[k]) for k in ("odds_ratio", "lower", "upper"))
    sizes = [int(site[g]) for g in GENO]
    n = int(site["total"])
    if sum(sizes) != n:
        raise ValueError("Genotype totals do not reconcile")
    c = -1/3
    squares = [(x - c)**2 for x in (1, 0, -1)]
    a = sum(size*v for size, v in zip(sizes, squares))/4
    b = sum(size/v for size, v in zip(sizes, squares))
    se_max = log((hi + .005)/(lo - .005)) / (2*Z)
    required = 1 / se_max**2

    def ceiling(m):
        return a - (m - n/2)**2/b

    possible = [m for m in range(n+1) if ceiling(m) >= required]
    events = int(site["recent"])
    cap = ceiling(events)
    return [["site", "n", "recent", "appendix_or", "appendix_low", "appendix_high",
             "max_se_interval", "min_se_from_counts", "min_information_interval",
             "max_information_counts", "counts_pass_necessary_test", "min_recent_surviving",
             "max_recent_surviving"],
            [site["site"], n, events, estimate, lo, hi, f"{se_max:.8f}", f"{1/sqrt(cap):.8f}",
             f"{required:.8f}", f"{cap:.8f}", int(events in possible), min(possible), max(possible)]]


def main(args):
    if args.xml:
        for file, raw in source(args.xml).items():
            filename = HERE / (file + ".csv")
            if args.extract:
                filename.write_bytes(serialize(raw))
            elif filename.read_bytes() != serialize(raw):
                raise ValueError(f"Source transcription differs in {file}")
    elif args.extract:
        raise ValueError("Specify --xml to extract")
    cohorts, rows, printed = map(read, ("cohorts", "groups", "printed_pools"))
    expected = {(s, g) for s in SITES for g in GROUPS} - {("PASS", "SABA")}
    by_group = {(r["site"], r["group"]): r for r in rows}
    by_pool = {(r["group"], r["omitted"]): r for r in printed}
    if (set(by_group) != expected or len(rows) != len(expected) or
            tuple(r["site"] for r in cohorts) != SITES or len(printed) != len(by_pool) or
            set(by_pool) != {(g, omit) for g in GROUPS for omit in ("none", "GALA II")}):
        raise ValueError("Incomplete inputs")
    for r in rows:
        for g in GENO:
            r[g + "_scenario"] = int(r[g + "_total"])
    pac = by_group["PACMAN", "ICS+LTRA"]
    inferred = int(pac["i_n"]) - int(pac["AA_total"]) - int(pac["AG_total"])
    if pac["GG_total"] != "0" or round(100*int(pac["GG_recent"])/inferred) != int(pac["GG_pct"]):
        raise ValueError("Revisit PACMAN scenario")
    pac["GG_scenario"] = inferred
    e2 = read("table_e2")
    if (tuple(r["site"] for r in e2) != (*SITES, "Pooled") or
            [r["n"] for r in e2[:-1]] != [r["total"] for r in cohorts] or
            total(cohorts, "total") != int(e2[-1]["n"])):
        raise ValueError("Check appendix labels or sample sizes")
    outputs = {"appendix_bound": all_treatment_bound(cohorts[-1], e2[-2]),
               "appendix_pools": appendix_pools(e2[:-1]),
               "counts": audit_counts(cohorts, rows), "pool_check": pools(rows, by_pool),
               "subset_bound": subset_bound(by_group["PASS", "ICS+LABA+LTRA"])}
    for file, data in outputs.items():
        target = HERE / (file + ".csv")
        if args.write:
            target.write_bytes(serialize(data))
        elif target.read_bytes() != serialize(data):
            raise ValueError(f"Calculation differs in {file}")
    print("Cohorts", len(cohorts), "nonempty treatment groups", len(rows), "printed pools", len(printed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml", type=Path, help="Verify the inputs against the original version 1 XML")
    parser.add_argument("--extract", action="store_true", help="Rebuild the three inputs from --xml")
    parser.add_argument("--write", action="store_true", help="Rebuild the calculated tables")
    main(parser.parse_args())
