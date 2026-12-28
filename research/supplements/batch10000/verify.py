"""Offline static arithmetic verification for the 13 selected batch10000 workbooks.

Reads only local cached files in scratch/files/ via ../content/static_cells.py
(and ../remainder/continued.py as fallback for BIFF8 continued-SST streams).
Outputs checks.csv and flags.csv using the exact batch6000/batch8000 schemas.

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


def parse_n_pct(val):
    m = re.fullmatch(r"([0-9,]+)\s*\(\s*([0-9.]+)\s*%?\s*\)", norm(val).rstrip("*†‡"))
    if not m:
        return None
    return int(m[1].replace(",", "")), float(m[2])


def parse_rate(val):
    m = re.fullmatch(r"([0-9,]+)\s*/\s*([0-9.]+)\s*\(\s*([0-9.]+)\s*\)", norm(val))
    if not m:
        return None
    return int(m[1].replace(",", "")), float(m[2]), float(m[3])


def parse_est_ci(val):
    m = re.fullmatch(r"([+-]?[0-9.]+)\s*\(\s*([+-]?[0-9.]+)\s*[,–-]\s*([+-]?[0-9.]+)\s*\)", norm(val))
    if not m:
        return None
    return float(m[1]), float(m[2]), float(m[3])


def wald_p(est: float, lo: float, hi: float, log_scale: bool = True) -> float:
    if log_scale:
        se = (math.log(hi) - math.log(lo)) / (2.0 * 1.9599639845)
        z = math.log(est) / se
    else:
        se = (hi - lo) / (2.0 * 1.9599639845)
        z = est / se
    return math.erfc(abs(z) / math.sqrt(2.0))


class CheckRecorder:
    def __init__(self) -> None:
        self.counts: dict[tuple[str, str, str], int] = Counter()
        self.flag_counts: dict[tuple[str, str, str], int] = Counter()
        self.flags: list[list] = []

    def check(self, item: str, pmcid: str, rule: str, ok: bool, cell: str = "", severity: str = "minor", detail: str = "") -> None:
        k = (item, pmcid, rule)
        self.counts[k] += 1
        if not ok:
            self.flag_counts[k] += 1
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


def load_workbook(row: dict) -> dict:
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


def verify_biologics_ma(item: str, pmcid: str, tables: dict, v: CheckRecorder) -> None:
    """items 126 (dupilumab, 113 outcomes) & 127 (omalizumab, 61 outcomes)."""
    t = tables[1]
    mr = max(k[0] for k in t)
    for r in range(2, mr + 1):
        out = norm(t[r, 4])
        rr, lo, hi = float(t[r, 5]), float(t[r, 6]), float(t[r, 7])
        k_st = int(float(t[r, 8]))
        e1, n1 = int(float(t[r, 9])), int(float(t[r, 10]))
        e0, n0 = int(float(t[r, 11])), int(float(t[r, 12]))
        i2 = float(t[r, 13])
        p_val = float(t[r, 14])
        v.check(
            item, pmcid, "rr_ci_bounds_and_events",
            0 < lo < rr < hi and 0 <= e1 <= n1 and 0 <= e0 <= n0 and k_st >= 1 and 0.0 <= i2 <= 100.0,
            f"R{r}E:M", "high",
            f"{out}: RR={rr} [{lo},{hi}], e={e1}/{n1} vs {e0}/{n0}, I2={i2}%",
        )
        dl, du = math.log(rr / lo), math.log(hi / rr)
        ratio = max(dl, du) / min(dl, du)
        # 2-decimal rounding on rare-event lower bounds (0.02) allows ~1.12x asymmetry
        v.check(
            item, pmcid, "rr_ci_log_symmetry",
            ratio <= 1.15,
            f"R{r}E:G", "minor",
            f"{out}: RR={rr} [{lo},{hi}] log_asym={ratio:.2f}x",
        )
        pw = wald_p(rr, lo, hi, log_scale=True)
        v.check(
            item, pmcid, "wald_p_consistency",
            abs(p_val - pw) <= 0.03,
            f"R{r}N", "minor",
            f"{out}: printed P={p_val} vs Wald P={pw:.4f} (note: exact/MH P may differ slightly from Wald)",
        )


def verify_201(item: str, pmcid: str, tables: dict, v: CheckRecorder) -> None:
    t = tables[1]
    N = 34959
    for r in range(4, 22):
        for c in (3, 4):
            np_ = parse_n_pct(t.get((r, c), ""))
            if np_:
                n, pct = np_
                exp = 100.0 * n / N
                v.check(
                    item, pmcid, "count_pct",
                    abs(pct - exp) <= 0.015,
                    f"R{r}C{c}", "minor",
                    f"{n}/{N}={exp:.2f}% vs printed {pct}%",
                )
    s_dx = parse_n_pct(t[14, 3])[0] + parse_n_pct(t[15, 3])[0]
    v.check(item, pmcid, "subgroup_sum", s_dx == N, "C14:C15", "moderate", f"Asthma+Bronchiolitis={s_dx} vs {N}")
    s_dur = parse_n_pct(t[19, 3])[0] + parse_n_pct(t[20, 3])[0]
    v.check(item, pmcid, "subgroup_sum", s_dur == N, "C19:C20", "moderate", f"Hosp<6d+>=6d={s_dur} vs {N}")


def verify_202(item: str, pmcid: str, tables: dict, v: CheckRecorder) -> None:
    t = tables[1]
    mr = max(k[0] for k in t)
    for r in range(4, mr + 1):
        nm = norm(t.get((r, 1), "")) or norm(t.get((r, 2), ""))
        for c, grp in ((3, "exposed"), (4, "unexposed")):
            pr = parse_rate(t.get((r, c), ""))
            if pr:
                ev, py, rate = pr
                calc = ev / py
                diff = rate - calc
                ok = abs(diff) <= 0.05
                note = f"{nm} ({grp}): {ev}/{py}={calc:.3f} vs printed {rate:.2f} (diff={diff:+.3f})"
                if r == 22 and c == 3:
                    note += "; 0.29 matches unexposed row 14/49.2=0.285"
                elif r == 22 and c == 4:
                    note += "; 0.75 matches SLE unexposed R21C4 directly above (37/49.1=0.75)"
                v.check(
                    item, pmcid, "incidence_rate",
                    ok, f"R{r}C{c}",
                    "high" if abs(diff) >= 0.4 else "minor",
                    note,
                )
        ec = parse_est_ci(t.get((r, 5), ""))
        if ec:
            est, lo, hi = ec
            v.check(
                item, pmcid, "hr_ci_bounds",
                0 < lo < est < hi,
                f"R{r}C5", "high",
                f"{nm}: aHR={est} [{lo},{hi}]",
            )
            dl, du = math.log(est / lo), math.log(hi / est)
            ratio = max(dl, du) / min(dl, du)
            v.check(
                item, pmcid, "hr_ci_log_symmetry",
                ratio <= 1.20,
                f"R{r}C5", "moderate",
                f"{nm}: aHR={est} [{lo},{hi}] log_asym={ratio:.2f}x (dl={dl:.4f}, du={du:.4f}; sym upper={math.exp(2*math.log(est)-math.log(lo)):.3f}; Cox CI may be mildly asymmetric if sparse)",
            )


def verify_203_204(item: str, pmcid: str, tables: dict, v: CheckRecorder, c_exp: int, c_un: int, c_ard: int, c_hr: int) -> None:
    t = tables[1]
    mr = max(k[0] for k in t)
    for r in range(4, mr):
        e1 = parse_rate(t.get((r, c_exp), ""))
        e0 = parse_rate(t.get((r, c_un), ""))
        ard = parse_est_ci(t.get((r, c_ard), ""))
        hr = parse_est_ci(t.get((r, c_hr), ""))
        if not (e1 and e0 and ard and hr):
            continue
        r1 = e1[0] / e1[1]
        r0 = e0[0] / e0[1]
        v.check(item, pmcid, "incidence_rate", abs(r1 - e1[2]) <= 0.25, f"R{r}C{c_exp}", "minor", f"{e1[0]}/{e1[1]}={r1:.2f} vs {e1[2]}")
        v.check(item, pmcid, "incidence_rate", abs(r0 - e0[2]) <= 0.25, f"R{r}C{c_un}", "minor", f"{e0[0]}/{e0[1]}={r0:.2f} vs {e0[2]}")
        v.check(item, pmcid, "ard_diff", abs((r1 - r0) - ard[0]) <= 0.5, f"R{r}C{c_ard}", "minor", f"r1-r0={r1-r0:.3f} vs printed ARD={ard[0]:.3f}")
        dl, du = math.log(hr[0] / hr[1]), math.log(hr[2] / hr[0])
        v.check(item, pmcid, "hr_ci_bounds_and_sym", 0 < hr[1] < hr[0] < hr[2] and max(dl, du) / min(dl, du) <= 1.10, f"R{r}C{c_hr}", "minor", f"aHR={hr}")


def verify_353(item: str, pmcid: str, tables: dict, v: CheckRecorder) -> None:
    t = tables[1]
    denoms = {2: 38, 3: 48, 4: 74}
    for r in range(5, 10):
        lbl = norm(t[r, 1])
        for c, d in denoms.items():
            np_ = parse_n_pct(t.get((r, c), ""))
            if not np_:
                continue
            n, pct = np_
            exp = 100.0 * n / d
            diff = pct - exp
            ok = abs(diff) <= 0.06
            note = f"{lbl}: {n}/{d}={exp:.2f}% vs printed {pct:.1f}% (diff={diff:+.2f}pp)"
            if c == 4 and abs(pct - (100.0 * n / 73.0)) <= 0.06:
                note += "; matches denominator 73 (1 missing response undisclosed in header n=74)"
            if r == 7 and c == 3:
                note += "; 10/48=20.83%, consistent with digit typo 10.8 for 20.8"
            v.check(
                item, pmcid, "count_pct",
                ok, f"R{r}C{c}",
                "high" if abs(diff) >= 5.0 else "minor",
                note,
            )


def verify_395(item: str, pmcid: str, tables: dict, v: CheckRecorder) -> None:
    t = tables[1]
    denoms = (681313, 191254, 872567)
    for r in (4, 5, 7, 8, 9, 10, 11, 12, 14, 15):
        vals = [parse_n_pct(t[r, c]) for c in (2, 3, 4)]
        for c, (n, p), d in zip((2, 3, 4), vals, denoms):
            exp = 100.0 * n / d
            v.check(item, pmcid, "count_pct", abs(p - exp) <= 0.015, f"R{r}C{c}", "minor", f"{n}/{d}={exp:.2f}% vs {p}%")
        v.check(item, pmcid, "horizontal_sum", vals[0][0] + vals[1][0] == vals[2][0], f"R{r}B:D", "moderate", f"{vals[0][0]}+{vals[1][0]} vs {vals[2][0]}")
    for grp, rows in (("Sex", (4, 5)), ("Race", (7, 8, 9, 10, 11, 12)), ("White_dichot", (14, 15))):
        for c, d in zip((2, 3, 4), denoms):
            s = sum(parse_n_pct(t[r, c])[0] for r in rows)
            v.check(item, pmcid, "category_sum", s == d, f"C{c}:{grp}", "moderate", f"sum={s} vs {d}")


def verify_397_398(item: str, pmcid: str, tables: dict, v: CheckRecorder) -> None:
    t = tables[1]
    mr = max(k[0] for k in t)
    for r in range(3, mr + 1):
        ec = parse_est_ci(t.get((r, 2), ""))
        if not ec:
            continue
        b, lo, hi = ec
        v.check(
            item, pmcid, "beta_ci_symmetry",
            lo < b < hi and abs((hi - b) - (b - lo)) <= 0.003,
            f"R{r}C2", "minor",
            f"B={b} [{lo},{hi}]",
        )
        pr = norm(t.get((r, 3), ""))
        if pr and re.fullmatch(r"[0-9.]+", pr):
            pw = wald_p(b, lo, hi, log_scale=False)
            v.check(item, pmcid, "wald_p_consistency", abs(float(pr) - pw) <= 0.01, f"R{r}C3", "minor", f"printed P={pr} vs Wald P={pw:.4f}")


def verify_472(item: str, pmcid: str, tables: dict, v: CheckRecorder) -> None:
    t = tables[1]
    for r in range(3, 18):
        for c, d in ((3, 72), (4, 282)):
            np_ = parse_n_pct(t.get((r, c), ""))
            if np_:
                n, p = np_
                exp = 100.0 * n / d
                v.check(item, pmcid, "count_pct", abs(p - exp) <= 0.015, f"R{r}C{c}", "minor", f"{n}/{d}={exp:.2f}% vs {p}%")
        ps = norm(t.get((r, 5), ""))
        if ps:
            ok = (0.0 < float(ps.replace("<", "").strip()) <= 1.0) if ps.startswith("<") else (0.0 <= float(ps) <= 1.0)
            v.check(item, pmcid, "p_value_bounds", ok, f"R{r}C5", "minor", f"P={ps}")


def verify_525(item: str, pmcid: str, tables: dict, v: CheckRecorder) -> None:
    t = tables[1]
    for r in range(3, 13):
        ec = parse_est_ci(t[r, 2])
        pr = norm(t[r, 3])
        est, lo, hi = ec
        dl, du = math.log(est / lo), math.log(hi / est)
        v.check(item, pmcid, "or_ci_log_symmetry", 0 < lo < est < hi and max(dl, du) / min(dl, du) <= 1.10, f"R{r}C2", "minor", f"aOR={est} [{lo},{hi}]")
        if re.fullmatch(r"[0-9.]+", pr):
            pw = wald_p(est, lo, hi, log_scale=True)
            v.check(item, pmcid, "wald_p_consistency", abs(float(pr) - pw) <= 0.04, f"R{r}C3", "minor", f"printed P={pr} vs Wald P={pw:.4f}")


def verify_601(item: str, pmcid: str, tables: dict, v: CheckRecorder) -> None:
    s3 = tables[3]
    for r in range(5, max(k[0] for k in s3) + 1):
        tot = s3.get((r, 3))
        if isinstance(tot, (int, float)):
            hs = sum(float(s3.get((r, c), 0) or 0) for c in (5, 7, 9, 11, 13))
            v.check(item, pmcid, "horizontal_hospital_sum", abs(hs - tot) < 1e-6, f"S3R{r}", "moderate", f"sum(HospA-E)={hs} vs Total={tot}")
    for grp, rows in (("Species", range(5, 12)), ("Sex", (13, 14)), ("AgeGroup", range(17, 21)), ("Race", range(22, 28)), ("Ethnicity", (29, 30, 31))):
        sv = sum(float(s3.get((r, 3), 0) or 0) for r in rows)
        v.check(item, pmcid, "vertical_total_sum_96", abs(sv - 96.0) < 1e-6, f"S3C3:{grp}", "moderate", f"sum={sv} vs 96")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()

    with (HERE / "digests.csv").open(newline="", encoding="utf-8") as f:
        digests = list(csv.DictReader(f))
    if len(digests) != 13:
        raise RuntimeError(f"Expected 13 digests, got {len(digests)}")

    v = CheckRecorder()
    for row in digests:
        item = row["item"]
        pmcid = row["pmcid"]
        tables = load_workbook(row)
        if item in ("126", "127"):
            verify_biologics_ma(item, pmcid, tables, v)
        elif item == "201":
            verify_201(item, pmcid, tables, v)
        elif item == "202":
            verify_202(item, pmcid, tables, v)
        elif item == "203":
            verify_203_204(item, pmcid, tables, v, 3, 4, 5, 6)
        elif item == "204":
            verify_203_204(item, pmcid, tables, v, 2, 3, 4, 5)
        elif item == "353":
            verify_353(item, pmcid, tables, v)
        elif item == "395":
            verify_395(item, pmcid, tables, v)
        elif item in ("397", "398"):
            verify_397_398(item, pmcid, tables, v)
        elif item == "472":
            verify_472(item, pmcid, tables, v)
        elif item == "525":
            verify_525(item, pmcid, tables, v)
        elif item == "601":
            verify_601(item, pmcid, tables, v)
        else:
            raise KeyError(f"Unhandled item: {item}")

    v.write(args.out.resolve())
    tot_cmp = sum(v.counts.values())
    tot_flg = len(v.flags)
    print(f"Wrote checks.csv ({len(v.counts)} rules, {tot_cmp} comparisons) and flags.csv ({tot_flg} flags) to {args.out.resolve()}")
    for fl in v.flags:
        print(f"  FLAG [{fl[4]:<8}] item={fl[0]:>3} {fl[1]} {fl[2]:<18} {fl[3]:<8} {fl[5]}")


if __name__ == "__main__":
    main()
