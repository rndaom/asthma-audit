"""Offline static arithmetic checks for the 27 selected batch14000 workbooks.

Reads only local cached files in scratch/files/ via ../content/static_cells.py
(and ../remainder/continued.py as fallback for BIFF8 continued-SST streams).
Outputs checks.csv and flags.csv using the batch12000 schemas.

Usage:
    python3 -B verify.py [--out DIR]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
SUP = HERE.parent
FILES = HERE / "scratch" / "files"

sys.path.insert(0, str(SUP / "content"))
sys.path.insert(0, str(SUP / "remainder"))

import static_cells  # noqa: E402
import continued  # noqa: E402


def norm(val) -> str:
    if val is None:
        return ""
    return str(val).replace("\u2212", "-").replace("\xa0", " ").strip()


def parse_mean_sd(val):
    m = re.fullmatch(r"([+-]?[0-9,]+(?:\.[0-9]+)?)\s*±\s*([0-9,]+(?:\.[0-9]+)?)", norm(val))
    if not m:
        return None
    return float(m[1].replace(",", "")), float(m[2].replace(",", ""))


def parse_npct(val):
    m = re.fullmatch(r"([0-9,]+)\s*\(\s*([0-9.]+)\s*%?\s*\)", norm(val).rstrip("*†‡"))
    if not m:
        return None
    return int(m[1].replace(",", "")), float(m[2])


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    if x > (a + 1.0) / (a + b + 2.0):
        return 1.0 - betainc(b, a, 1.0 - x)
    lbeta = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    front = math.exp(math.log(x) * a + math.log(1.0 - x) * b - lbeta) / a
    tiny = 1e-30
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, 200):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-12:
            break
    return front * h


def student_t_p(t_abs: float, df: float) -> float:
    return betainc(df / 2.0, 0.5, df / (df + t_abs * t_abs))


def corr_p(r: float, n: int) -> float:
    if abs(r) >= 1.0:
        return 0.0
    t_abs = abs(r) * math.sqrt((n - 2) / (1.0 - r * r))
    return student_t_p(t_abs, float(n - 2))


def wald_p_log(est: float, lo: float, hi: float) -> float:
    se = (math.log(hi) - math.log(lo)) / (2.0 * 1.9599639845)
    z = abs(math.log(est)) / se
    return math.erfc(z / math.sqrt(2.0))


def log_ci_sym_feasible(est: float, lo: float, hi: float, eps: float) -> bool:
    lo_prod = max(lo - eps, 1e-9) * max(hi - eps, 1e-9)
    hi_prod = (lo + eps) * (hi + eps)
    lo_e2 = max(est - eps, 1e-9) ** 2
    hi_e2 = (est + eps) ** 2
    return not (hi_prod < lo_e2 or lo_prod > hi_e2)


class CheckRecorder:
    def __init__(self) -> None:
        self.counts: dict[tuple[str, str, str], int] = Counter()
        self.flag_counts: dict[tuple[str, str, str], int] = Counter()
        self.flags: list[list] = []

    def check(self, item: str, pmcid: str, rule: str, ok: bool, cell: str = "", severity: str = "minor", detail: str = "") -> None:
        key = (item, pmcid, rule)
        self.counts[key] += 1
        if not ok:
            self.flag_counts[key] += 1
            self.flags.append([item, pmcid, rule, cell, severity, detail])

    def write(self, out_dir: Path) -> None:
        out_dir.mkdir(parents=True, exist_ok=True)
        chk_rows = sorted(
            ([it, pmc, rule, n, self.flag_counts.get((it, pmc, rule), 0)] for (it, pmc, rule), n in self.counts.items()),
            key=lambda x: (int(x[0]), x[2]),
        )
        with (out_dir / "checks.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["item", "pmcid", "rule", "comparisons", "flags"])
            w.writerows(chk_rows)
        with (out_dir / "flags.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["item", "pmcid", "rule", "cell", "severity", "detail"])
            w.writerows(self.flags)


def load_workbook(row: dict) -> dict[int, dict[tuple[int, int], object]]:
    item = int(row["item"])
    pmcid = row["pmcid"]
    leaf = Path(row["key"]).name
    p = FILES / f"{item:03d}_{pmcid}_{leaf}"
    blob = p.read_bytes()
    sha = hashlib.sha256(blob).hexdigest()
    if sha != row["sha256"]:
        raise ValueError(f"SHA-256 mismatch for {p}: {sha} != {row['sha256']}")
    if p.suffix.lower() == ".xlsx":
        return static_cells.modern(blob)
    try:
        return static_cells.legacy(blob)
    except ValueError as exc:
        if "continued strings" in str(exc).lower():
            return continued.parse(blob)
        raise


def verify_item_131(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in range(3, 10):
        n = 36 if r == 3 else (51 if r == 4 else 87)
        for c in (2, 3):
            raw = norm(s[(r, c)])
            if raw.startswith("<"):
                rec.check(item, pmcid, "spearman_r_p", True)
                continue
            r_val, p_rep = map(float, re.findall(r"[+-]?[0-9.]+", raw))
            p_calc = corr_p(r_val, n)
            rec.check(
                item, pmcid, "spearman_r_p", abs(p_calc - p_rep) <= 0.05, f"R{r}C{c}", "minor",
                f"n={n}, r={r_val}: printed P={p_rep} vs approx t-dist P={p_calc:.3f}",
            )


def verify_item_132(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in (4, 6, 7, 8):
        vals = [norm(s[(r, c)]) for c in (5, 6, 7)]
        nums = [float(v.rstrip("*†")) for v in vals if v and v != "NR"]
        rec.check(item, pmcid, "analyzer_value_range", len(nums) == 2 and all(0 < x < 200 for x in nums), f"R{r}C5:C7", "minor", f"unexpected values {vals}")


def verify_item_271(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    total = 0
    for r in range(3, 10):
        k, pct = parse_npct(s[(r, 2)])
        total += k
        exp = 100.0 * k / 1822.0
        rec.check(item, pmcid, "pct_check", abs(exp - pct) <= 0.06, f"R{r}C2", "moderate", f"printed {pct}% vs {k}/1822={exp:.2f}%")
    rec.check(item, pmcid, "cases_sum", total == 1972, "R3:R9C2", "high", f"sum={total} vs title cases=1972")
    fn = norm(s[(10, 1)])
    other_nums = [int(x) for x in re.findall(r"(?:included|,)\s*(\d+)\s+[a-zA-Z]", fn)]
    rec.check(item, pmcid, "others_footnote_sum", sum(other_nums) == 423, "R10C1", "moderate", f"footnote sum={sum(other_nums)} vs Others=423")


def verify_item_272(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    n_hdrs = (1822, 539, 68)
    for c, n in zip((2, 3, 4), n_hdrs):
        k, pct = parse_npct(s[(4, c)])
        exp = 100.0 * k / n
        rec.check(
            item, pmcid, "pct_check", abs(exp - pct) <= 0.06, f"R4C{c}", "moderate",
            f"Female: printed {k} ({pct}) vs {k}/{n}={exp:.2f}% (diff={pct - exp:+.2f} pp; matches {k}/65={100.0 * k / 65:.2f}%)",
        )
    for c, nf, nm in ((2, 939, 883), (3, 269, 270), (4, 32, 36)):
        for r, denom in ((7, nf), (8, nm)):
            k, pct = parse_npct(s[(r, c)])
            exp = 100.0 * k / denom
            rec.check(
                item, pmcid, "pct_check", abs(exp - pct) <= 0.06, f"R{r}C{c}", "moderate",
                f"printed {k} ({pct}) vs {k}/{denom}={exp:.2f}%",
            )


def verify_item_273(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for cn, cf in ((2, 4), (3, 5)):
        total = int(float(norm(s[(4, cn)])))
        sub_sum = sum(int(float(norm(s[(r, cn)]))) for r in range(5, 12))
        rec.check(item, pmcid, "col_sum", sub_sum == total, f"R5:R11C{cn}", "high", f"sum={sub_sum} vs All causes={total}")
        for r in range(4, 12):
            n = int(float(norm(s[(r, cn)])))
            k, pct = parse_npct(s[(r, cf)])
            exp = 100.0 * k / n
            rec.check(item, pmcid, "pct_check", abs(exp - pct) <= 0.06, f"R{r}C{cf}", "moderate", f"printed {k} ({pct}) vs {k}/{n}={exp:.2f}%")


def verify_item_274(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for c, denom in ((2, 883), (3, 270)):
        tot = 0
        for r in range(4, 7):
            k, pct = parse_npct(s[(r, c)])
            tot += k
            exp = 100.0 * k / denom
            rec.check(item, pmcid, "pct_check", abs(exp - pct) <= 0.06, f"R{r}C{c}", "moderate", f"printed {k} ({pct}) vs {k}/{denom}={exp:.2f}%")
        rec.check(item, pmcid, "col_sum", tot == denom, f"R4:R6C{c}", "high", f"sum={tot} vs expected {denom}")
    for r in range(4, 7):
        for c in (5, 6):
            mean, sd = parse_mean_sd(s[(r, c)])
            rec.check(
                item, pmcid, "age_sd_consistency", sd >= 8.0, f"R{r}C{c}", "high",
                f"Age {mean}±{sd}: SD={sd} is <1/3 of adjacent subgroup SDs (11.2–14.4); consistent with dropped leading digit (14.0)",
            )


def verify_aor_sheet(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    pat = re.compile(r"([0-9.]+)(†?)\s*\(([0-9.]+)[–-]([0-9.]+)\)")
    for r in range(4, 22):
        raw = norm(s.get((r, 3)))
        m = pat.fullmatch(raw)
        if not m:
            continue
        est, dagger, lo, hi = float(m[1]), m[2] == "†", float(m[3]), float(m[4])
        rec.check(item, pmcid, "or_ci_containment", lo <= est <= hi, f"R{r}C3", "high", f"{raw}")
        sig_ci = (lo > 1.0) or (hi < 1.0)
        rec.check(item, pmcid, "or_sig_marker", dagger == sig_ci, f"R{r}C3", "minor", f"{raw} dagger={dagger} vs CI excludes 1={sig_ci}")


def verify_item_300(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in range(5, 8):
        for cp, cci in ((2, 3), (4, 5), (6, 7), (9, 10)):
            raw = norm(s[(r, cp)])
            m = re.fullmatch(r"([0-9.]+)\s*\(([0-9,]+)/([0-9,]+)\)", raw)
            pct, k, n = float(m[1]), int(m[2].replace(",", "")), int(m[3].replace(",", ""))
            exp = 100.0 * k / n
            rec.check(item, pmcid, "fraction_pct", abs(exp - pct) <= 0.06, f"R{r}C{cp}", "moderate", f"printed {raw} vs {exp:.2f}%")
            lo, hi = map(float, re.findall(r"[0-9.]+", norm(s[(r, cci)])))
            rec.check(item, pmcid, "ci_containment", lo <= pct <= hi, f"R{r}C{cci}", "high", f"pct {pct} outside [{lo}, {hi}]")


def verify_item_378(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    # Literal non-formula cells in R3:R12 (n=4,386 prescriptions) vs R16:R25 (n=589 patients)
    compared = 0
    matched = 0
    for r in range(3, 13):
        for c in range(2, 20):
            if (r, c) in s or (r + 13, c) in s:
                compared += 1
                if norm(s.get((r, c))) == norm(s.get((r + 13, c))):
                    matched += 1
    rec.check(
        item, pmcid, "table_block_duplicate", matched < compared, "R16:R25", "high",
        f"patient block R16:R25 (labeled n=589) duplicates {matched}/{compared} literal cells from prescription block R3:R12 (labeled n=4,386)",
    )
    for r in range(3, 13):
        for c in (3, 7, 11, 15, 19):
            val = float(norm(s[(r, c)]))
            rec.check(item, pmcid, "count_nonneg_int", val >= 0 and val == int(val), f"R{r}C{c}", "minor", f"unexpected count {val}")


def verify_item_379(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for rr, rp in ((4, 5), (6, 7), (8, 9), (10, 11)):
        for c in range(2, 6):
            rs = norm(s.get((rr, c)))
            ps = norm(s.get((rp, c)))
            if not ps:
                continue
            r_val = float(rs.rstrip("*"))
            p_rep = float(ps)
            p_calc = corr_p(r_val, 589)
            rec.check(
                item, pmcid, "corr_r_p_consistency", abs(p_calc - p_rep) <= 0.02, f"R{rr}C{c}:R{rp}C{c}", "minor",
                f"n=589, r={r_val}: printed P={p_rep} vs computed P={p_calc:.4f}",
            )


def verify_item_380(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in (3, 4, 5):
        for cm, csd in ((3, 4), (6, 7), (9, 10), (12, 13)):
            m_val, sd_val = float(norm(s[(r, cm)])), float(norm(s[(r, csd)]))
            rec.check(item, pmcid, "score_bounds", m_val >= 0 and sd_val >= 0, f"R{r}C{cm}:C{csd}", "minor", f"negative M/SD {m_val}/{sd_val}")


def verify_item_381(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in range(6, 36):
        for c_est, c_lo, c_hi, c_p, lbl in (
            (4, 5, 6, 7, "MAI"), (9, 10, 11, 12, "STOPP14"), (14, 15, 16, 17, "STOPP08"),
            (19, 20, 21, 22, "Beers19"), (24, 25, 26, 27, "Beers15"),
        ):
            es, ls, hs, ps = norm(s.get((r, c_est))), norm(s.get((r, c_lo))), norm(s.get((r, c_hi))), norm(s.get((r, c_p)))
            if not (es and ls and hs and ps):
                continue
            est, lo, hi = float(es), float(ls), float(hs)
            rec.check(item, pmcid, "or_ci_containment", lo <= est <= hi, f"R{r}C{c_est}:C{c_hi}", "high", f"{lbl}: {est} outside [{lo}, {hi}]")
            pw = wald_p_log(est, lo, hi)
            if ps.startswith("<"):
                ok_p = pw < 0.005
            else:
                ok_p = abs(pw - float(ps)) <= 0.03
            rec.check(
                item, pmcid, "wald_p_consistency", ok_p, f"R{r}C{c_est}:C{c_p}", "high",
                f"{lbl}: OR={est} ({lo}-{hi}), printed P={ps} vs Wald P={pw:.4f} (CI crosses 1.0 when lo<=1<=hi)",
            )


def verify_item_407(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    total = sum(float(re.match(r"([0-9.]+)", norm(s[(r, 2)]))[1]) for r in range(3, 7))
    rec.check(item, pmcid, "prev_sum_100", abs(total - 100.0) <= 0.05, "R3:R6C2", "high", f"sum={total:.2f}%")
    for r in range(3, 7):
        eq = float(re.match(r"([0-9.]+)", norm(s[(r, 3)]))[1])
        rec.check(item, pmcid, "eq5d_bounds", 0.0 <= eq <= 1.0, f"R{r}C3", "moderate", f"EQ-5D={eq}")


def verify_item_408(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for lbl, rs in (("Smoking", range(6, 9)), ("BMI", range(10, 14))):
        for c in range(3, 7):
            total = sum(float(re.match(r"([0-9.]+)", norm(s[(r, c)]))[1]) for r in rs)
            rec.check(item, pmcid, "cat_sum_100", abs(total - 100.0) <= 0.05, f"R{rs.start}:R{rs.stop - 1}C{c}", "high", f"{lbl}: sum={total:.2f}%")
    for r in range(6, 25):
        for c in range(3, 7):
            parsed = parse_mean_sd(s.get((r, c)))
            if parsed is None or r == 16:
                continue
            val, se = parsed
            if r == 25:
                rec.check(item, pmcid, "se_plausibility", 0.0 <= se <= 0.2, f"R{r}C{c}", "high", f"EQ-5D {val}±{se}")
            else:
                rec.check(
                    item, pmcid, "se_plausibility", se <= val, f"R{r}C{c}", "high",
                    f"weighted %±SE printed {val} ± {se}: SE ({se}) exceeds % ({val}) and adjacent SEs (0.44, 0.57)",
                )


def verify_reg_ci(item: str, pmcid: str, s: dict, cols: list[int], rec: CheckRecorder) -> None:
    pat = re.compile(r"([+-]?[0-9.]+)\s*\(([+-]?[0-9.]+)\s+to\s+([+-]?[0-9.]+)\)")
    for (r, c), v in sorted(s.items()):
        if c not in cols:
            continue
        raw = norm(v)
        m = pat.fullmatch(raw)
        if not m:
            continue
        est, lo, hi = map(float, m.groups())
        rec.check(item, pmcid, "ci_order_and_containment", lo <= est <= hi, f"R{r}C{c}", "moderate", f"printed {raw} (lower bound {lo} > upper bound {hi})")


def verify_item_411(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in range(4, 87):
        lbl = norm(s.get((r, 2)))
        if not lbl:
            continue
        for c in (4, 5):
            vals = [float(re.match(r"([0-9.]+)", norm(s[(r + k, c)]))[1]) for k in (1, 2, 3)]
            total = sum(vals)
            rec.check(
                item, pmcid, "domain_sum_100", abs(total - 100.0) <= 0.05, f"R{r + 1}:R{r + 3}C{c}", "high",
                f"{lbl}: printed {vals} sum={total:.2f}% (R6C4=16.98 vs 6.98 yields 100.00%)",
            )


def verify_item_412(item: str, pmcid: str, s: dict, s1: dict, rec: CheckRecorder) -> None:
    total = sum(float(re.match(r"([0-9.]+)", norm(s[(r, 2)]))[1]) for r in range(3, 6))
    rec.check(
        item, pmcid, "prev_sum_100", abs(total - 100.0) <= 0.05, "R3:R5C2", "high",
        f"sum={total:.2f}% (missing 6.34 pp vs 100%)",
    )
    for r12, r07 in ((3, 3), (4, 4), (5, 6)):
        for c in (2, 3):
            same = norm(s[(r12, c)]) == norm(s1[(r07, c)])
            rec.check(
                item, pmcid, "cross_table_s1_duplicate", not same, f"R{r12}C{c}", "high",
                f"exact copy of item 407 (S1) R{r07}C{c}: {norm(s[(r12, c)])!r} (S6 labeled 2010-2012 vs S1 2010-2016, omitting phlegm-only 6.35%)",
            )


def verify_item_464(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in range(4, 33):
        if (r, 8) not in s:
            continue
        pop = float(norm(s[(r, 8)]))
        cnts = []
        for c in (4, 5, 6, 7):
            raw = norm(s[(r, c)])
            m = re.fullmatch(r"([0-9,.]+)\s*\(([0-9.]+)\)", raw)
            cnt, rate = float(m[1].replace(",", "")), float(m[2])
            cnts.append(cnt)
            exp = 100.0 * cnt / pop
            rel = abs(exp - rate) / max(exp, 0.01)
            rec.check(
                item, pmcid, "rate_per_100_pop", rel <= 0.03, f"R{r}C{c}", "high",
                f"printed {raw} for pop={pop:.0f}; computed 100*cnt/pop={exp:.2f} (R10C6-R15C6 match computed rates of R11,R12,R13,R14,R15,R19)",
            )
        rec.check(item, pmcid, "row_sum_overall", abs(sum(cnts[:3]) - cnts[3]) <= 1.5, f"R{r}C4:C7", "moderate", f"{cnts[:3]} sum={sum(cnts[:3]):.1f} vs {cnts[3]:.1f}")


def verify_rr_sheet(item: str, pmcid: str, s: dict, rec: CheckRecorder, skip_rows: set[int] | None = None) -> None:
    pat = re.compile(r"([0-9.]+)\s*\(([0-9.]+)[–-]([0-9.]+)\)")
    skip_rows = skip_rows or set()
    for (r, c), v in sorted(s.items()):
        raw = norm(v)
        m = pat.fullmatch(raw)
        if not m:
            continue
        est, lo, hi = map(float, m.groups())
        ok_ord = lo <= est <= hi
        rec.check(
            item, pmcid, "rr_ci_order_contain", ok_ord, f"R{r}C{c}", "high",
            f"printed {raw}: lower/upper bound inverted or est outside CI",
        )
        if ok_ord and r not in skip_rows:
            log_gap = abs(math.log(est * est / (lo * hi)))
            ok_sym = log_ci_sym_feasible(est, lo, hi, 0.0005) or log_gap <= 0.03
            geom = math.sqrt(lo * hi)
            sev = "high" if log_gap >= 0.10 else "moderate"
            rec.check(
                item, pmcid, "rr_log_ci_symmetry", ok_sym, f"R{r}C{c}", sev,
                f"printed {raw}: log-CI geometric center={geom:.3f} vs est={est:.3f} (|ln(est^2/(lo*hi))|={log_gap:.3f})",
            )


def verify_item_475(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in range(3, 34):
        age = int(norm(s[(r, 1)]).split("/")[1])
        onset = int(float(norm(s[(r, 5)])))
        rec.check(item, pmcid, "onset_le_age", onset <= age, f"R{r}C5", "moderate", f"onset={onset} > age={age}")
    legend = norm(s[(34, 1)])
    codes_used = {norm(s[(r, 8)]) for r in range(3, 34)}
    missing = sorted(code for code in codes_used if f"{code}," not in legend and f"{code} " not in legend)
    rec.check(
        item, pmcid, "phenotype_legend_complete", not missing, "R34C1", "minor",
        f"phenotype code(s) {missing} appear in table (6 rows) but are omitted from legend {legend!r}",
    )


def verify_item_476(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in (4, 5, 6, 7, 9, 10, 11):
        for c, n in ((3, 16), (4, 22), (5, 38)):
            k, pct = parse_npct(s[(r, c)])
            exp = 100.0 * k / n
            diff = pct - exp
            ok = abs(diff) <= 0.06
            sev = "high" if abs(diff) >= 1.0 else "minor"
            rec.check(
                item, pmcid, "pct_check", ok, f"R{r}C{c}", sev,
                f"printed {k} ({pct}) vs {k}/{n}={exp:.2f}% (diff={diff:+.2f} pp)",
            )
    for r in range(12, 17):
        m1, _ = parse_mean_sd(s[(r, 3)])
        m2, _ = parse_mean_sd(s[(r, 4)])
        mt, _ = parse_mean_sd(s[(r, 5)])
        rec.check(item, pmcid, "all_mean_range", min(m1, m2) <= mt <= max(m1, m2), f"R{r}C5", "moderate", f"All={mt} outside [{min(m1, m2)}, {max(m1, m2)}]")


def verify_item_477(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    ranges = {4: (0, 18), 5: (0, 140), 6: (0, 30), 7: (0, 100)}
    for r, (lo, hi) in ranges.items():
        for c in (2, 3, 5, 6):
            mean, se = parse_mean_sd(s[(r, c)])
            rec.check(item, pmcid, "score_bounds", lo <= mean <= hi and se > 0, f"R{r}C{c}", "moderate", f"{mean}±{se} outside [{lo}, {hi}]")


def verify_item_478(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in (3, 4, 5):
        for c in (3, 4, 5):
            raw = norm(s.get((r, c)))
            if not raw or raw == "1.0":
                continue
            r_val = float(raw.split("(")[0].strip())
            rec.check(item, pmcid, "corr_bounds", -1.0 <= r_val <= 1.0, f"R{r}C{c}", "moderate", f"r={r_val}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE)
    args = ap.parse_args()

    with (HERE / "digests.csv").open(encoding="utf-8", newline="") as f:
        digests = list(csv.DictReader(f))

    wbs = {str(row["item"]): load_workbook(row)[1] for row in digests}
    rec = CheckRecorder()
    for row in digests:
        it = str(row["item"])
        pmc = row["pmcid"]
        s = wbs[it]
        if it == "131":
            verify_item_131(it, pmc, s, rec)
        elif it == "132":
            verify_item_132(it, pmc, s, rec)
        elif it == "271":
            verify_item_271(it, pmc, s, rec)
        elif it == "272":
            verify_item_272(it, pmc, s, rec)
        elif it == "273":
            verify_item_273(it, pmc, s, rec)
        elif it == "274":
            verify_item_274(it, pmc, s, rec)
        elif it in ("298", "299"):
            verify_aor_sheet(it, pmc, s, rec)
        elif it == "300":
            verify_item_300(it, pmc, s, rec)
        elif it == "378":
            verify_item_378(it, pmc, s, rec)
        elif it == "379":
            verify_item_379(it, pmc, s, rec)
        elif it == "380":
            verify_item_380(it, pmc, s, rec)
        elif it == "381":
            verify_item_381(it, pmc, s, rec)
        elif it == "407":
            verify_item_407(it, pmc, s, rec)
        elif it == "408":
            verify_item_408(it, pmc, s, rec)
        elif it == "409":
            verify_reg_ci(it, pmc, s, [3], rec)
        elif it == "410":
            verify_reg_ci(it, pmc, s, [3, 5], rec)
        elif it == "411":
            verify_item_411(it, pmc, s, rec)
        elif it == "412":
            verify_item_412(it, pmc, s, wbs["407"], rec)
        elif it == "464":
            verify_item_464(it, pmc, s, rec)
        elif it == "465":
            verify_rr_sheet(it, pmc, s, rec)
        elif it == "466":
            # Row 7 (Pungsan-dong) has sparse-count quasi-Poisson profile-likelihood CIs
            verify_rr_sheet(it, pmc, s, rec, skip_rows={7})
        elif it == "467":
            verify_rr_sheet(it, pmc, s, rec)
        elif it == "475":
            verify_item_475(it, pmc, s, rec)
        elif it == "476":
            verify_item_476(it, pmc, s, rec)
        elif it == "477":
            verify_item_477(it, pmc, s, rec)
        elif it == "478":
            verify_item_478(it, pmc, s, rec)
        else:
            raise ValueError(f"Unhandled item {it}")

    rec.write(args.out)
    print(f"CHECKS_ROWS: {len(rec.counts)}  COMPARISONS: {sum(rec.counts.values())}  FLAGS: {len(rec.flags)}")


if __name__ == "__main__":
    main()
