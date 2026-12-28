"""Offline static arithmetic checks for the 7 selected batch16000 workbooks.

Reads only local cached files in scratch/files/ via ../content/static_cells.py
and ../remainder/continued.py (zero formula evaluation, zero macro execution).
Outputs checks.csv and flags.csv using the batch14000 schemas.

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


def log_ci_sym_feasible(est: float, lo: float, hi: float, eps: float) -> bool:
    lo_prod = max(lo - eps, 1e-9) * max(hi - eps, 1e-9)
    hi_prod = (lo + eps) * (hi + eps)
    lo_e2 = max(est - eps, 1e-9) ** 2
    hi_e2 = (est + eps) ** 2
    return not (hi_prod < lo_e2 or lo_prod > hi_e2)


def wald_p_log(est: float, lo: float, hi: float) -> float | None:
    if min(est, lo, hi) <= 0.0 or hi <= lo:
        return None
    se = (math.log(hi) - math.log(lo)) / (2.0 * 1.9599639845)
    z = abs(math.log(est)) / se
    return math.erfc(z / math.sqrt(2.0))


def wald_p_rounding_ok(est: float, lo: float, hi: float, p_rep: float, eps: float, tol: float = 0.03) -> tuple[bool, float]:
    pw = wald_p_log(est, lo, hi)
    if pw is not None and abs(pw - p_rep) <= tol:
        return True, pw
    if eps <= 0.0:
        return False, pw if pw is not None else -1.0
    # Sample extreme corners of rounding box for 2-decimal rounded OR/CI triples
    p_vals = []
    for de in (-eps, 0.0, eps):
        for dl in (-eps, 0.0, eps):
            for dh in (-eps, 0.0, eps):
                ee, ll, hh = est + de, lo + dl, hi + dh
                if ll > 0.0 and hh > ll and ll <= ee <= hh:
                    pv = wald_p_log(ee, ll, hh)
                    if pv is not None:
                        p_vals.append(pv)
    if p_vals and (min(p_vals) - tol <= p_rep <= max(p_vals) + tol):
        return True, pw if pw is not None else -1.0
    return False, pw if pw is not None else -1.0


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


def verify_item_20(item: str, pmcid: str, wb: dict, rec: CheckRecorder) -> None:
    for sn in sorted(wb):
        if sn <= 3:
            continue
        rm: dict[int, dict[int, object]] = {}
        for (r, c), v in wb[sn].items():
            rm.setdefault(r, {})[c] = v
        for r in sorted(rm):
            lbl = norm(rm[r].get(1))
            if lbl in ("FixedRR", "RandomRR"):
                if norm(rm.get(r + 1, {}).get(1)) == "RRl" and norm(rm.get(r + 2, {}).get(1)) == "RRu":
                    for c, val in rm[r].items():
                        if c < 2:
                            continue
                        try:
                            e, lo, hi = float(val), float(rm[r + 1][c]), float(rm[r + 2][c])
                        except (KeyError, TypeError, ValueError):
                            continue
                        if min(e, lo, hi) <= 0.0:
                            continue
                        rec.check(
                            item, pmcid, "rr_ci_containment", lo <= e <= hi, f"S{sn}!R{r}C{c}", "high",
                            f"{lbl} {e} outside [{lo}, {hi}]",
                        )
                        rec.check(
                            item, pmcid, "rr_log_ci_symmetry", log_ci_sym_feasible(e, lo, hi, 0.005), f"S{sn}!R{r}C{c}", "moderate",
                            f"{lbl} {e} ({lo}-{hi}) infeasible under ±0.005 log-CI symmetry",
                        )
            elif lbl == "Het df":
                nr = r - 4
                if norm(rm.get(nr, {}).get(1)) == "N":
                    for c, val in rm[r].items():
                        if c < 2:
                            continue
                        try:
                            df, n = float(val), float(rm[nr][c])
                        except (KeyError, TypeError, ValueError):
                            continue
                        rec.check(
                            item, pmcid, "het_df_eq_n_minus_1", abs(df - (n - 1.0)) <= 1e-6, f"S{sn}!R{r}C{c}", "high",
                            f"Het df={df} vs N-1={n - 1}",
                        )
                        # Check NS <= N when NS row immediately follows N
                        ns_val = rm.get(nr + 1, {}).get(c)
                        if norm(rm.get(nr + 1, {}).get(1)) == "NS" and ns_val is not None:
                            try:
                                ns = float(ns_val)
                                rec.check(
                                    item, pmcid, "ns_le_n", ns <= n, f"S{sn}!R{nr + 1}C{c}", "high",
                                    f"NS={ns} > N={n}",
                                )
                            except (TypeError, ValueError):
                                pass


def verify_item_34(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    for r in range(7, 20):
        author = norm(s[(r, 2)])
        cases = float(norm(s[(r, 14)]))
        loss = float(norm(s[(r, 18)]))
        examined = float(norm(s[(r, 19)]))
        non_exam = 1.0 - (examined / cases)
        # Mathematically impossible for examined + lost > cases (i.e. loss > 1 - examined/cases + rounding)
        ok_bound = loss <= non_exam + 0.005
        rec.check(
            item, pmcid, "followup_loss_le_unexamined", ok_bound, f"R{r}C18:C19", "high",
            f"{author}: No_examined={examined:.0f} == Pneumonia_cases={cases:.0f} (unexamined fraction {non_exam:.3f}), "
            f"yet Followup_loss_proportion={loss:.3f} (approx {round(loss * cases)}/{cases:.0f}; examined + lost exceeds enrolled)",
        )
        rec.check(
            item, pmcid, "followup_loss_matches_unexamined", abs(loss - non_exam) <= 0.01 or not ok_bound, f"R{r}C18:C19", "note",
            f"{author}: printed loss={loss:.3f} vs 1-examined/cases={non_exam:.3f} "
            f"(subset may have completed follow-up without sequelae examination)",
        )
        rec.check(
            item, pmcid, "examined_le_cases", examined <= cases, f"R{r}C14:C19", "high",
            f"{author}: examined={examined:.0f} > cases={cases:.0f}",
        )
    legend = norm(s[(6, 28)])
    rec.check(
        item, pmcid, "quality_legend_bounds", not ("3.5-4.5" in legend and "4-5" in legend), "R6C28", "note",
        "quality rating legend overlaps at 4-4.5 stars ('Moderate quality = 3.5-4.5 stars, High quality = 4-5 stars')",
    )


def verify_item_129(item: str, pmcid: str, s: dict, rec: CheckRecorder) -> None:
    partitions = (
        ("GP 4", [5, 6, 7]), ("GP 10", [8, 9, 10]), ("GP 11", [11, 12]),
        ("GP 12a", [14, 15, 16, 17]), ("GP 15", [19, 20]), ("GP 15a", [21, 22]),
        ("Ph 10", [35, 36, 37]), ("Ph 11a", [43, 44]), ("Ph 14a", [51, 52]), ("Ph 15a", [58, 59]),
    )
    for lbl, rs in partitions:
        total = sum(float(norm(s[(r, 3)])) for r in rs)
        rec.check(
            item, pmcid, "partition_sum_100", abs(total - 100.0) <= 0.05, f"R{rs[0]}:R{rs[-1]}C3", "moderate",
            f"{lbl}: sum={total:.2f}%",
        )
    for r in list(range(3, 25)) + list(range(26, 30)) + list(range(32, 60)) + [61] + list(range(64, 70)):
        mu = float(norm(s[(r, 3)]))
        sd = float(norm(s[(r, 4)]))
        med = float(norm(s[(r, 5)]))
        lo, hi = map(float, norm(s[(r, 6)]).split("-"))
        ok = (lo <= mu <= hi) and (lo <= med <= hi) and (sd >= 0.0)
        rec.check(
            item, pmcid, "mean_median_within_range", ok, f"R{r}C3:C6", "moderate",
            f"mean={mu}, med={med}, sd={sd}, range=[{lo}, {hi}]",
        )


def verify_item_133(item: str, pmcid: str, wb: dict, rec: CheckRecorder) -> None:
    for sn in sorted(wb):
        rm: dict[int, dict[int, object]] = {}
        for (r, c), v in wb[sn].items():
            rm.setdefault(r, {})[c] = v
        c_lo, c_gm, c_hi = (4, 5, 6) if sn == 3 else (3, 4, 5)
        for r in range(2, max(rm) + 1):
            lo, gm, hi = float(rm[r][c_lo]), float(rm[r][c_gm]), float(rm[r][c_hi])
            rec.check(
                item, pmcid, "gmc_ci_containment", lo < gm < hi, f"S{sn}!R{r}C{c_lo}:C{c_hi}", "high",
                f"GMC={gm} outside ({lo}, {hi})",
            )
            log_gap = abs(math.log((gm * gm) / (lo * hi)))
            rec.check(
                item, pmcid, "gmc_log_symmetry", log_gap <= 1e-4, f"S{sn}!R{r}C{c_lo}:C{c_hi}", "moderate",
                f"GMC={gm}, LCL={lo}, UCL={hi}, |ln(GMC^2/(LCL*UCL))|={log_gap:.2e}",
            )


def verify_nos(item: str, pmcid: str, s: dict, r_end: int, rec: CheckRecorder) -> None:
    for r in range(3, r_end):
        stars = sum(norm(s[(r, c)]).count("*") for c in range(2, 10))
        rep = int(float(norm(s[(r, 10)])))
        rec.check(
            item, pmcid, "nos_star_sum", stars == rep, f"R{r}C2:C10", "moderate",
            f"{norm(s[(r, 1)])}: counted {stars} stars vs Score={rep}",
        )


def verify_item_161(item: str, pmcid: str, wb: dict, rec: CheckRecorder) -> None:
    for sn in sorted(wb):
        rm: dict[int, dict[int, object]] = {}
        for (r, c), v in wb[sn].items():
            rm.setdefault(r, {})[c] = v
        for r in range(6, max(rm) + 1):
            for co, cl, cu, cp in ((3, 4, 5, 6), (7, 8, 9, 10)):
                if co not in rm.get(r, {}) or cp not in rm.get(r, {}):
                    continue
                os_, ls_, us_, ps_ = norm(rm[r][co]), norm(rm[r][cl]), norm(rm[r][cu]), norm(rm[r][cp])
                if not (os_ and ls_ and us_ and ps_) or "---" in os_:
                    continue
                e, lo, hi, p_rep = float(os_), float(ls_), float(us_), float(ps_)
                rec.check(
                    item, pmcid, "or_ci_containment", lo <= e <= hi, f"S{sn}!R{r}C{co}:C{cu}", "high",
                    f"OR={e} outside [{lo}, {hi}]",
                )
                decs = max(
                    len(s.split(".")[1]) if "." in s else 0
                    for s in (os_, ls_, us_)
                )
                eps = 0.005 if decs <= 2 else (0.0005 if decs == 3 else 0.0)
                ok_p, pw = wald_p_rounding_ok(e, lo, hi, p_rep, eps, tol=0.03)
                rec.check(
                    item, pmcid, "wald_p_consistency", ok_p, f"S{sn}!R{r}C{co}:C{cp}", "moderate",
                    f"OR={os_} ({ls_}-{us_}), printed P={p_rep} vs Wald P={pw:.4f}",
                )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE)
    args = ap.parse_args()

    with (HERE / "digests.csv").open(encoding="utf-8", newline="") as f:
        digests = list(csv.DictReader(f))

    rec = CheckRecorder()
    for row in digests:
        it = str(row["item"])
        pmc = row["pmcid"]
        wb = load_workbook(row)
        if it == "20":
            verify_item_20(it, pmc, wb, rec)
        elif it == "34":
            verify_item_34(it, pmc, wb[1], rec)
        elif it == "129":
            verify_item_129(it, pmc, wb[1], rec)
        elif it == "133":
            verify_item_133(it, pmc, wb, rec)
        elif it == "146":
            verify_nos(it, pmc, wb[1], 12, rec)
        elif it == "147":
            verify_nos(it, pmc, wb[1], 11, rec)
        elif it == "161":
            verify_item_161(it, pmc, wb, rec)
        else:
            raise ValueError(f"Unhandled item {it}")

    rec.write(args.out)
    print(f"CHECKS_ROWS: {len(rec.counts)}  COMPARISONS: {sum(rec.counts.values())}  FLAGS: {len(rec.flags)}")


if __name__ == "__main__":
    main()
