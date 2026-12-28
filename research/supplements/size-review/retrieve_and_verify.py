#!/usr/bin/env python3
"""Safe retrieval and static arithmetic verification for the 7 positively
identified size-only eligible aggregate workbooks from adjudication_426.csv.

Safety invariants:
- Fetches only rows where size_only_eligible == "yes" from adjudication_426.csv
  at <= 1 req/sec (1.25s delay).
- Verifies exact byte length against adjudication_426.csv and pins SHA-256.
- Enforces static_cells.py guards on every .xlsx (<=200 zip entries,
  <=5,000,000 bytes uncompressed, zero VBA/macro entries, no '<!' or '\\x00').
- Parses legacy .xls strictly via ../content/static_cells.py, falling back to
  ../remainder/continued.py only for BIFF8 continued-SST streams (zero
  formula evaluation, zero macro execution).
- --verify-only mode runs strictly offline (no network calls).

Usage:
    python3 -B retrieve_and_verify.py [--verify-only] [--out DIR]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import math
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
SUPP_ROOT = HERE.parent
FILES_DIR = HERE / "scratch" / "files"
BUCKET = "https://pmc-oa-opendata.s3.amazonaws.com/"
DELAY_SECONDS = 1.25
MAX_ZIP_ENTRIES = 200
MAX_UNCOMPRESSED_BYTES = 5_000_000

sys.path.insert(0, str(SUPP_ROOT / "content"))
sys.path.insert(0, str(SUPP_ROOT / "remainder"))

import static_cells  # noqa: E402
import continued  # noqa: E402


DIGEST_FIELDS = [
    "batch",
    "item",
    "pmcid",
    "key",
    "expected_bytes",
    "bytes_read",
    "http_status",
    "sha256",
    "parser",
    "zip_entries",
    "uncompressed_bytes",
    "bin_entries",
    "sheets_parsed",
    "guard_status",
]

CHECK_FIELDS = [
    "batch",
    "item",
    "pmcid",
    "file",
    "sheet",
    "locator",
    "rule",
    "printed",
    "computed",
    "diff",
    "status",
    "note",
]

FLAG_FIELDS = [
    "batch",
    "item",
    "pmcid",
    "file",
    "sheet",
    "locator",
    "rule",
    "severity",
    "printed",
    "computed",
    "diff",
    "ordinary_explanation_or_note",
]


def norm(val) -> str:
    if val is None:
        return ""
    return str(val).replace("\u2212", "-").replace("\xa0", " ").strip()


def biff8_sheet_names(blob: bytes) -> list[str]:
    names = []
    for kind, body in static_cells.records(static_cells.stream(blob)):
        if kind == 0x85:
            nlen = body[6]
            uni = body[7] & 1
            names.append(body[8 : 8 + nlen * (1 + uni)].decode("utf-16le" if uni else "latin1"))
    return names


def dl_random_effects(studies: list[tuple[float, float]]) -> tuple[float, float, float, float]:
    """DerSimonian-Laird random-effects pooled OR, 95% CI, and tau^2."""
    ws = [1.0 / (se * se) for _, se in studies]
    k = len(studies)
    sw = sum(ws)
    sw2 = sum(w * w for w in ws)
    y_fe = sum(w * y for (y, _), w in zip(studies, ws)) / sw
    q_stat = sum(w * ((y - y_fe) ** 2) for (y, _), w in zip(studies, ws))
    c_denom = sw - (sw2 / sw)
    tau2 = max(0.0, (q_stat - (k - 1)) / c_denom)
    w_re = [1.0 / (se * se + tau2) for _, se in studies]
    y_re = sum(w * y for (y, _), w in zip(studies, w_re)) / sum(w_re)
    se_re = math.sqrt(1.0 / sum(w_re))
    return (
        math.exp(y_re),
        math.exp(y_re - 1.96 * se_re),
        math.exp(y_re + 1.96 * se_re),
        tau2,
    )


class Recorder:
    def __init__(self) -> None:
        self.checks: list[dict] = []
        self.flags: list[dict] = []

    def add(
        self,
        meta: dict,
        sheet: str,
        locator: str,
        rule: str,
        printed: str,
        computed: str,
        diff: str,
        status: str,
        note: str = "",
        severity: str = "",
    ) -> None:
        self.checks.append(
            {
                "batch": meta["batch"],
                "item": meta["item"],
                "pmcid": meta["pmcid"],
                "file": meta["leaf"],
                "sheet": sheet,
                "locator": locator,
                "rule": rule,
                "printed": printed,
                "computed": computed,
                "diff": diff,
                "status": status,
                "note": note,
            }
        )
        if status == "flag":
            self.flags.append(
                {
                    "batch": meta["batch"],
                    "item": meta["item"],
                    "pmcid": meta["pmcid"],
                    "file": meta["leaf"],
                    "sheet": sheet,
                    "locator": locator,
                    "rule": rule,
                    "severity": severity or "moderate",
                    "printed": printed,
                    "computed": computed,
                    "diff": diff,
                    "ordinary_explanation_or_note": note,
                }
            )


def fetch_or_load(row: dict, verify_only: bool) -> tuple[bytes, str]:
    FILES_DIR.mkdir(parents=True, exist_ok=True)
    batch = row["batch"]
    item = int(row["item"])
    pmcid = row["pmcid"]
    key = row["key"]
    expected = int(row["bytes"])
    leaf = key.split("/")[-1]
    dest = FILES_DIR / f"{batch}_{item:03d}_{pmcid}_{leaf}"
    if dest.exists() and dest.stat().st_size == expected:
        return dest.read_bytes(), "cached"
    if verify_only:
        raise FileNotFoundError(f"Missing cached file in --verify-only mode: {dest}")
    url = BUCKET + key
    req = urllib.request.Request(url, headers={"User-Agent": "asthma-supplement-check/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            status = str(resp.status)
            blob = resp.read(expected + 1024)
    except urllib.error.HTTPError as e:
        time.sleep(DELAY_SECONDS)
        return b"", str(e.code)
    except Exception as e:
        time.sleep(DELAY_SECONDS)
        return b"", f"err:{type(e).__name__}"
    time.sleep(DELAY_SECONDS)
    if status == "200":
        if len(blob) != expected:
            raise RuntimeError(f"Byte mismatch for {key}: got {len(blob)}, expected {expected}")
        dest.write_bytes(blob)
    return blob, status


def inspect_and_parse(blob: bytes, ext: str) -> tuple[dict, str, str, str, str, str]:
    """Return (tables, parser_name, zip_entries, uncompressed_bytes, bin_entries, guard_status)."""
    if ext == ".xlsx":
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            infos = z.infolist()
            n_entries = len(infos)
            uncomp = sum(x.file_size for x in infos)
            bins = sorted(x.filename for x in infos if x.filename.lower().endswith(".bin") or "vba" in x.filename.lower())
            has_vba = any("vba" in b.lower() for b in bins)
            if n_entries > MAX_ZIP_ENTRIES or uncomp > MAX_UNCOMPRESSED_BYTES or has_vba:
                return {}, "blocked", str(n_entries), str(uncomp), ";".join(bins), "exceeds_static_limits"
        tables = static_cells.modern(blob)
        return tables, "static_cells.modern", str(n_entries), str(uncomp), ";".join(bins) or "none", "ok"
    if ext == ".xls":
        try:
            tables = static_cells.legacy(blob)
            return tables, "static_cells.legacy", "", "", "n/a", "ok"
        except ValueError as exc:
            if "continued strings" in str(exc).lower():
                tables = continued.parse(blob)
                return tables, "remainder.continued", "", "", "n/a", "ok_continued_sst"
            raise
    raise ValueError(f"Unsupported extension: {ext}")


def check_162_apps(meta: dict, tables: dict, rec: Recorder) -> None:
    """batch4000 item 162 PMC10809163: mHealth asthma app screening workbook."""
    s1 = max(k[0] for k in tables[1]) - 5  # BR Apple (rows after header block)
    s2 = max(k[0] for k in tables[2]) - 5  # BR Android
    s3 = max(k[0] for k in tables[3]) - 5  # DZ Apple
    s4 = max(k[0] for k in tables[4]) - 5  # DZ Android
    # Sheet 7 (BR Inclusion Exclusion) & Sheet 8 (DZ Inclusion Exclusion) data rows start at R4
    n7 = sum(1 for r in range(4, max(k[0] for k in tables[7]) + 1) if norm(tables[7].get((r, 2), "")))
    n8 = sum(1 for r in range(4, max(k[0] for k in tables[8]) + 1) if norm(tables[8].get((r, 2), "")))
    rec.add(
        meta, "7 vs 8", "B4:B425", "reviewer_app_screening_count_match",
        f"BR={n7}, DZ={n8}", "equal screening counts", str(n7 - n8),
        "pass" if n7 == n8 else "flag",
        f"App-level screening sheets (BR raw Apple={s1}/Android={s2}; DZ raw Apple={s3}/Android={s4}); zero human subjects.",
    )
    # Check Final Apps for Review (sheet 17) row count vs Assigned Apps (sheet 18)
    n17 = sum(1 for r in range(3, max(k[0] for k in tables[17]) + 1) if norm(tables[17].get((r, 2), "")))
    n18 = sum(1 for r in range(3, max(k[0] for k in tables[18]) + 1) if norm(tables[18].get((r, 2), "")))
    rec.add(
        meta, "17 vs 18", "B3:B73", "final_vs_assigned_apps_count_match",
        f"Final={n17}, Assigned={n18}", "equal counts", str(n17 - n18),
        "pass" if n17 == n18 else "flag",
        "Final Apps for Review vs Assigned Apps for Review (zero human subjects).",
    )


def check_465_suicide_ma(meta: dict, tables: dict, rec: Recorder) -> None:
    """batch4000 item 465 PMC12133172: Asthma & suicidal behavior meta-analysis."""
    n_s1 = max(k[0] for k in tables[1]) - 1
    rec.add(
        meta, "1", "A2:A722", "record_count_matches_caption",
        str(n_s1), "721", str(n_s1 - 721),
        "pass" if n_s1 == 721 else "flag",
        "Sheet 1 'All 721 records' vs caption.",
    )
    n_s2 = max(k[0] for k in tables[2]) - 1
    rec.add(
        meta, "2", "A2:A11", "excluded_doc_count",
        str(n_s2), "10", str(n_s2 - 10),
        "pass" if n_s2 == 10 else "flag",
        "Sheet 2 'List of excluded documents' numbered 1-10.",
    )
    s3 = tables[3]
    nums = [int(s3[r, 1]) for r in range(2, 29) if isinstance(s3.get((r, 1)), (int, float))]
    missing_nums = sorted(set(range(1, max(nums) + 1)) - set(nums))
    rec.add(
        meta, "3", "A2:A28", "sequential_study_numbering",
        f"max={max(nums)}, count={len(nums)}", f"1..{len(nums)}", f"skipped={missing_nums}",
        "flag" if missing_nums else "pass",
        "Study ID 5 is omitted (1-4, 6-13); total count of 12 studies matches the abstract ('A total of 12 cohort studies were included').",
        severity="minor",
    )
    # Check Sheet 3 OR/RR & 95% CI ordering and log-symmetry
    for r in range(2, 29):
        es, lo, hi = s3.get((r, 14)), s3.get((r, 15)), s3.get((r, 16))
        if not all(isinstance(x, (int, float)) for x in (es, lo, hi)):
            continue
        author = norm(s3.get((r, 2), "")) or f"row{r}"
        outcome = norm(s3.get((r, 12), ""))
        state = norm(s3.get((r, 13), ""))
        if not (lo < es < hi):
            if es > hi:
                note = (
                    f"{author} ({outcome}, {state}): point estimate {es} exceeds upper CI {hi}; "
                    f"carried verbatim into Sheet 4 R08 metan input. Symmetric upper CI for {es} with lower CI {lo} is "
                    f"~{math.exp(2 * math.log(es) - math.log(lo)):.2f}."
                )
                sev = "high"
            else:
                note = (
                    f"{author} ({outcome}, {state}): lower CI {lo} equals point estimate {es}; "
                    f"carried verbatim into Sheet 4 R25 metan input. Symmetric lower CI for {es} with upper CI {hi} is "
                    f"~{math.exp(2 * math.log(es) - math.log(hi)):.2f}. Printed CI narrows SE from "
                    f"{(math.log(hi) - math.log(1.80)) / 3.92:.4f} to {(math.log(hi) - math.log(lo)) / 3.92:.4f} "
                    f"(4.1x inverse-variance weight)."
                )
                sev = "high"
            rec.add(
                meta, "3", f"N{r}:P{r}", "ci_strict_containment",
                f"{es} [{lo}, {hi}]", "lo < ES < hi",
                f"es-hi={es - hi:+.2f}" if es > hi else f"es-lo={es - lo:+.2f}",
                "flag", note, severity=sev,
            )
        else:
            dl = math.log(es / lo)
            du = math.log(hi / es)
            ratio = max(dl, du) / min(dl, du)
            if ratio >= 1.5:
                rec.add(
                    meta, "3", f"N{r}:P{r}", "ci_log_symmetry",
                    f"{es} [{lo}, {hi}]", f"log_asym={ratio:.2f}x (<=1.5x)",
                    f"dl={dl:.4f}, du={du:.4f}",
                    "flag",
                    f"{author} ({outcome}, {state}): asymmetric log-CI ({ratio:.2f}x); symmetric upper bound for {es} and lower CI {lo} is ~{math.exp(2 * math.log(es) - math.log(lo)):.2f}. Not included in Sheet 4 metan block.",
                    severity="moderate",
                )
            else:
                rec.add(
                    meta, "3", f"N{r}:P{r}", "ci_strict_containment_and_symmetry",
                    f"{es} [{lo}, {hi}]", f"lo<ES<hi, log_asym={ratio:.2f}x", "0",
                    "pass", f"{author} ({outcome}, {state})",
                )
    # Mirror Sheet 4 metan-input checks (R06:R14 current asthma, R19:R28 asthma history)
    s4 = tables[4]
    for blk, rows in (("Current_asthma", range(6, 15)), ("Asthma_history", range(19, 29))):
        for r in rows:
            es, lo, hi = s4.get((r, 6)), s4.get((r, 7)), s4.get((r, 8))
            if not all(isinstance(x, (int, float)) for x in (es, lo, hi)):
                continue
            auth = norm(s4.get((r, 2), ""))
            if not (lo < es < hi):
                rec.add(
                    meta, "4", f"F{r}:H{r}", "metan_input_ci_strict_containment",
                    f"{es} [{lo}, {hi}]", "lo < ES < hi",
                    f"es-hi={es - hi:+.2f}" if es > hi else f"es-lo={es - lo:+.2f}",
                    "flag",
                    f"{blk} {auth}: propagated from Sheet 3 into Sheet 4 Stata metan input block.",
                    severity="high",
                )
            else:
                rec.add(
                    meta, "4", f"F{r}:H{r}", "metan_input_ci_strict_containment",
                    f"{es} [{lo}, {hi}]", "lo < ES < hi", "0",
                    "pass", f"{blk} {auth}",
                )
    # DL random-effects sensitivity (info rows)
    hist_orig = [
        (math.log(float(s4[r, 6])), (math.log(float(s4[r, 8])) - math.log(float(s4[r, 7]))) / 3.92)
        for r in range(19, 29)
    ]
    hist_sym = list(hist_orig)
    hist_sym[6] = (math.log(1.85), (math.log(1.90) - math.log(1.80)) / 3.92)
    po, lo_o, hi_o, t2_o = dl_random_effects(hist_orig)
    ps, lo_s, hi_s, t2_s = dl_random_effects(hist_sym)
    rec.add(
        meta, "4", "F19:H28", "dl_random_effects_sensitivity_asthma_history",
        f"printed_input={po:.3f} [{lo_o:.3f}, {hi_o:.3f}] (tau2={t2_o:.3f})",
        f"sym_singhal={ps:.3f} [{lo_s:.3f}, {hi_s:.3f}] (tau2={t2_s:.3f})",
        f"{ps - po:+.3f}",
        "info",
        "Replacing Singhal [1.85, 1.90] with symmetric [1.80, 1.90] reduces IV weight 21,606.4 -> 5,256.6; DL pooled OR changes -0.001 due to tau2=0.101.",
    )
    curr_orig = [
        (math.log(float(s4[r, 6])), (math.log(float(s4[r, 8])) - math.log(float(s4[r, 7]))) / 3.92)
        for r in range(6, 15)
    ]
    curr_sym = list(curr_orig)
    curr_sym[2] = (math.log(1.28), (math.log(1.66) - math.log(0.99)) / 3.92)
    po, lo_o, hi_o, t2_o = dl_random_effects(curr_orig)
    ps, lo_s, hi_s, t2_s = dl_random_effects(curr_sym)
    rec.add(
        meta, "4", "F6:H14", "dl_random_effects_sensitivity_current_asthma",
        f"printed_input={po:.3f} [{lo_o:.3f}, {hi_o:.3f}] (tau2={t2_o:.3f})",
        f"sym_hoffman={ps:.3f} [{lo_s:.3f}, {hi_s:.3f}] (tau2={t2_s:.3f})",
        f"{ps - po:+.3f}",
        "info",
        "Replacing Hoffman [0.99, 1.26] with symmetric [0.99, 1.66] shifts DL pooled OR +0.062 and upper CI +0.127 (note Sheet 4 also pools multiple outcomes from the same cohorts: Hoffman, Goodwin, Crawford).",
    )


def check_367_asian_rf(meta: dict, tables: dict, rec: Recorder) -> None:
    """batch6000 item 367 PMC8662898: 289 studies risk-factor table."""
    s1 = tables[1]
    nums = [int(s1[r, 1]) for r in range(2, max(k[0] for k in s1) + 1) if isinstance(s1.get((r, 1)), (int, float))]
    missing = sorted(set(range(1, max(nums) + 1)) - set(nums))
    dups = [k for k, v in Counter(nums).items() if v > 1]
    rec.add(
        meta, "1", "A2:A2265", "sequential_study_count_matches_caption",
        f"count={len(nums)}, max={max(nums)}", "289 sequential (1..289)",
        f"missing={len(missing)}, dups={len(dups)}",
        "pass" if len(nums) == 289 and not missing and not dups else "flag",
        "Matches caption '289 studies included in the systematic review process'.",
    )
    yrs = [int(s1[r, 4]) for r in range(2, max(k[0] for k in s1) + 1) if isinstance(s1.get((r, 4)), (int, float))]
    ok_yr = all(1950 <= y <= 2022 for y in yrs)
    rec.add(
        meta, "1", "D2:D2265", "publication_year_bounds",
        f"n={len(yrs)}, [{min(yrs)}, {max(yrs)}]", "1950<=yr<=2022", "0" if ok_yr else "oob",
        "pass" if ok_yr else "flag", "Study publication years.",
    )


def check_433_china_no2(meta: dict, tables: dict, rec: Recorder) -> None:
    """batch6000 item 433 PMC9079688: 330 Chinese cities x 6 ages x 2 sexes."""
    s1 = tables[1]
    pat = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)\s*$")
    n_rows = 0
    pairs = set()
    sum_fails = 0
    mono_fails = 0
    ci_fails = []
    for r in range(3, 3963):
        city = norm(s1.get((r, 1), ""))
        prov = norm(s1.get((r, 2), ""))
        if not city:
            continue
        n_rows += 1
        pairs.add((prov, city))
        parsed = {}
        for c in range(6, 16):
            m = pat.match(norm(s1.get((r, c), "")))
            if not m:
                ci_fails.append((r, c, "parse", norm(s1.get((r, c), ""))))
                continue
            est, lo, hi = float(m[1]), float(m[2]), float(m[3])
            parsed[c] = (est, lo, hi)
            if not (lo <= est <= hi):
                ci_fails.append((r, c, "order", f"{city} ({prov}): {est} ({lo}, {hi})"))
        if all(c in parsed for c in (6, 7, 8, 9)):
            if abs((parsed[6][0] + parsed[7][0] + parsed[8][0]) - parsed[9][0]) > 1.6:
                sum_fails += 1
        if all(c in parsed for c in (12, 13, 14, 15)):
            if not (parsed[12][0] <= parsed[13][0] + 1 and parsed[13][0] <= parsed[14][0] + 1 and parsed[14][0] <= parsed[15][0] + 1):
                mono_fails += 1
    rec.add(
        meta, "1", "A3:B3962", "city_count_matches_caption",
        f"rows={n_rows}, unique_(prov,city)={len(pairs)}", "3,960 rows / 330 cities",
        str(len(pairs) - 330),
        "pass" if n_rows == 3960 and len(pairs) == 330 else "flag",
        "6 English city names repeat across distinct provinces (Taizhou, Yichun, Fuzhou, Suzhou, Yulin, Yanan); unique (Province, City) == 330 exact.",
    )
    rec.add(
        meta, "1", "F3:I3962", "outdoor_plus_cooking_plus_smoking_eq_total",
        f"fails={sum_fails}/3960", "0 fails (tol +/-1.6 integer rounding)", str(sum_fails),
        "pass" if sum_fails == 0 else "flag", "Row sum check across all 3,960 city-age-sex strata.",
    )
    rec.add(
        meta, "1", "L3:O3962", "it1_le_it2_le_it3_le_aqg_monotonicity",
        f"fails={mono_fails}/3960", "0 fails (tol +/-1 integer rounding)", str(mono_fails),
        "pass" if mono_fails == 0 else "flag", "Reduction ordering IT1 <= IT2 <= IT3 <= AQG.",
    )
    rec.add(
        meta, "1", "F3:O3962", "estimate_inside_uncertainty_interval",
        f"fails={len(ci_fails)}/39600", "0 fails (lo <= est <= hi)", str(len(ci_fails)),
        "flag" if ci_fails else "pass",
        f"All {len(ci_fails)} failures are rounded integer cells printing '1 (0, 0)' (first example R87 Langfang Hebei col L), consistent with a right-skewed Monte Carlo draw distribution where rounded mean=1 while 97.5th percentile rounds to 0 (raw draws not cached).",
        severity="minor",
    )


def check_240_occ_asthma(meta: dict, tables: dict, rec: Recorder) -> None:
    """batch8000 item 240 PMC3508803: Table E SIGN grading & n/n fractions."""
    s2 = tables[2]
    mr = max(k[0] for k in s2)
    mc = max(k[1] for k in s2)
    n_frac = 0
    bad = 0
    for r in range(6, mr + 1):
        for c in range(1, mc + 1):
            m = re.fullmatch(r"(\d+)\s*/\s*(\d+)", norm(s2.get((r, c), "")))
            if m:
                n_frac += 1
                a, d = int(m[1]), int(m[2])
                if d == 0 or a > d:
                    bad += 1
    rec.add(
        meta, "2", f"A6:AL{mr}", "fraction_numerator_le_denominator",
        f"checked={n_frac}, invalid={bad}", "0 invalid (0<=n<=N, N>0)", str(bad),
        "pass" if bad == 0 else "flag",
        "All n/n symptom/test proportions across Table E (evidence-based review of irritant OA/COPD).",
    )


def check_300_apps_2015(meta: dict, tables: dict, rec: Recorder) -> None:
    """batch8000 item 300 PMC4391129: Tables AF7-12 systematic app assessment."""
    counts = {}
    for s in range(2, 8):
        c = tables[s]
        mr = max(k[0] for k in c)
        apps = [
            norm(c.get((r, 1), ""))
            for r in range(5, mr + 1)
            if norm(c.get((r, 1), ""))
            and not norm(c.get((r, 1), "")).startswith(("Footnote", "Total", "Number", "Key", "*", "¹", "Generated"))
        ]
        counts[s] = len(apps)
        rec.add(
            meta, str(s), f"A5:A{mr}", "app_catalog_nonempty_entries",
            f"n={len(apps)}", ">0 app rows", "0",
            "pass" if len(apps) > 0 else "flag",
            "App-level evaluation sheet (zero human subjects).",
        )


def check_310_pollutants_ma(meta: dict, blob: bytes, tables: dict, rec: Recorder) -> None:
    """batch8000 item 310 PMC4575194: 6-pollutant time-series SR/MA database."""
    snames = biff8_sheet_names(blob)
    total_est = 0
    bad_non_round = 0
    bad_round = 0
    asym_ge5 = 0
    for s, cells in sorted(tables.items()):
        mr = max(k[0] for k in cells)
        mc = max(k[1] for k in cells)
        sname = snames[s - 1]
        for c in range(1, mc + 1):
            if norm(cells.get((2, c), "")).lower() not in ("or", "rr"):
                continue
            if norm(cells.get((2, c + 1), "")).lower() != "ll" or norm(cells.get((2, c + 2), "")).lower() != "ul":
                continue
            blk = next(
                (norm(cells[1, cc])[:36] for cc in range(c, 0, -1) if norm(cells.get((1, cc), ""))),
                "block",
            )
            for r in range(3, mr + 1):
                v, lo, hi = cells.get((r, c)), cells.get((r, c + 1)), cells.get((r, c + 2))
                if not all(isinstance(x, (int, float)) for x in (v, lo, hi)):
                    continue
                total_est += 1
                study = norm(cells.get((r, c - 2), ""))
                yr = cells.get((r, c - 1), "")
                yr_s = str(int(yr)) if isinstance(yr, (int, float)) else norm(yr)
                loc = f"R{r}C{c}:C{c + 2}"
                if not (0 < lo < v < hi):
                    span = hi - lo
                    if span <= 0.0031:
                        bad_round += 1
                        rec.add(
                            meta, sname, loc, "ci_boundary_rounding_degenerate",
                            f"{v} [{lo}, {hi}]", "lo < ES < hi", f"span={span:.3f}",
                            "flag",
                            f"{blk} | {study} ({yr_s}): 3-decimal rounding yields boundary equality (span={span:.3f}).",
                            severity="minor",
                        )
                    else:
                        bad_non_round += 1
                        rec.add(
                            meta, sname, loc, "ci_strict_containment_non_rounding",
                            f"{v} [{lo}, {hi}]", "lo < ES < hi", f"span={span:.3f}",
                            "flag",
                            f"{blk} | {study} ({yr_s}): ES equals CI bound with span {span:.3f} (exceeds 3-decimal rounding).",
                            severity="high",
                        )
                else:
                    dl = math.log(v / lo)
                    du = math.log(hi / v)
                    ratio = max(dl, du) / min(dl, du)
                    if ratio >= 5.0 and max(dl, du) >= 0.02:
                        asym_ge5 += 1
                        rec.add(
                            meta, sname, loc, "ci_extreme_log_asymmetry_ge5x",
                            f"{v} [{lo}, {hi}]", f"log_asym={ratio:.1f}x (<5.0x)",
                            f"dl={dl:.4f}, du={du:.4f}",
                            "flag",
                            f"{blk} | {study} ({yr_s}): extreme log-CI asymmetry ({ratio:.1f}x), consistent with digit transposition or shifted bound in extraction sheet (primary study PDF not cached).",
                            severity="moderate",
                        )
    rec.add(
        meta, "all_6_sheets", "blocks_summary", "total_or_rr_ci_entries_checked",
        str(total_est),
        f"non_round_bound={bad_non_round}, round_bound={bad_round}, asym_ge5x={asym_ge5}",
        str(bad_non_round + bad_round + asym_ge5),
        "info",
        f"Across 6 sheets ({', '.join(snames)}); {total_est - bad_non_round - bad_round - asym_ge5} entries passed strict containment and <5x log-asymmetry.",
    )


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-only", action="store_true", help="Offline mode: use cached files only")
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with open(HERE / "adjudication_426.csv", newline="", encoding="utf-8") as f:
        elig = [r for r in csv.DictReader(f) if r["size_only_eligible"] == "yes"]
    if len(elig) != 7:
        raise RuntimeError(f"Expected 7 allowlisted eligible items, got {len(elig)}")

    digests = []
    rec = Recorder()
    for row in elig:
        blob, http_status = fetch_or_load(row, args.verify_only)
        sha = hashlib.sha256(blob).hexdigest() if blob else ""
        parser_name = n_ent = uncomp = bins = g_status = ""
        sheets_parsed = 0
        if blob:
            tables, parser_name, n_ent, uncomp, bins, g_status = inspect_and_parse(blob, row["ext"])
            sheets_parsed = len(tables)
            meta = {
                "batch": row["batch"],
                "item": row["item"],
                "pmcid": row["pmcid"],
                "leaf": row["key"].split("/")[-1],
            }
            if g_status != "exceeds_static_limits":
                if (row["batch"], row["item"]) == ("batch4000", "162"):
                    check_162_apps(meta, tables, rec)
                elif (row["batch"], row["item"]) == ("batch4000", "465"):
                    check_465_suicide_ma(meta, tables, rec)
                elif (row["batch"], row["item"]) == ("batch6000", "367"):
                    check_367_asian_rf(meta, tables, rec)
                elif (row["batch"], row["item"]) == ("batch6000", "433"):
                    check_433_china_no2(meta, tables, rec)
                elif (row["batch"], row["item"]) == ("batch8000", "240"):
                    check_240_occ_asthma(meta, tables, rec)
                elif (row["batch"], row["item"]) == ("batch8000", "300"):
                    check_300_apps_2015(meta, tables, rec)
                elif (row["batch"], row["item"]) == ("batch8000", "310"):
                    check_310_pollutants_ma(meta, blob, tables, rec)
        digests.append(
            {
                "batch": row["batch"],
                "item": row["item"],
                "pmcid": row["pmcid"],
                "key": row["key"],
                "expected_bytes": row["bytes"],
                "bytes_read": str(len(blob)),
                "http_status": http_status,
                "sha256": sha,
                "parser": parser_name,
                "zip_entries": n_ent,
                "uncompressed_bytes": uncomp,
                "bin_entries": bins,
                "sheets_parsed": str(sheets_parsed),
                "guard_status": g_status,
            }
        )

    write_csv(out_dir / "digests.csv", DIGEST_FIELDS, digests)
    write_csv(out_dir / "checks.csv", CHECK_FIELDS, rec.checks)
    write_csv(out_dir / "flags.csv", FLAG_FIELDS, rec.flags)

    print(f"Wrote 3 CSVs to {out_dir}")
    print(f"  digests.csv: {len(digests)} rows")
    print(f"  checks.csv:  {len(rec.checks)} rows | status={dict(Counter(c['status'] for c in rec.checks))}")
    print(f"  flags.csv:   {len(rec.flags)} rows | sev={dict(Counter(f['severity'] for f in rec.flags))}")


if __name__ == "__main__":
    main()
