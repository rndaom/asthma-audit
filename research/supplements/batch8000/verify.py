"""Static verification of the 38 allowlisted safe aggregate batch8000 workbooks."""
import csv
import hashlib
import math
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUP = HERE.parent
SCRATCH = HERE / "scratch"
FILES = SCRATCH / "files"
sys.path.insert(0, str(SUP / "content"))
import static_cells
sys.path.insert(0, str(SUP / "remainder"))
import continued

Z95 = 1.959963984540054
Z90 = 1.6448536269514722
NUM = r"[+-]?\d+(?:\.\d+)?"


def norm(x):
  return str(x).replace("−", "-").replace("–", "-").replace("—", "-").replace("\xa0", " ").replace("\n", " ").strip()


def parse_ci(s):
  t = norm(s)
  if re.match(r"^Q[1-5]\b", t) or re.search(r"\d,\d{3}", t):
    return None
  m = re.fullmatch(rf"({NUM})\s*%?\s*\(\s*({NUM})\s*(?:to|--|-|,)\s*({NUM})\s*\)", t)
  if not m:
    return None
  return tuple(map(float, m.groups()))


def load_workbook(item, pmcid, key):
  fn = Path(key).name
  path = FILES / f"{item:03d}_{pmcid}_{fn}"
  blob = path.read_bytes()
  if fn.endswith(".xls"):
    try:
      return static_cells.legacy(blob)
    except ValueError as e:
      if "continued strings" in str(e).lower():
        return continued.parse(blob)
      raise
  return static_cells.modern(blob)


def is_num(v):
  return isinstance(v, (int, float)) and math.isfinite(v)


def main():
  digests = list(csv.DictReader((HERE / "digests.csv").open(newline="", encoding="utf-8")))
  assert len(digests) == 38, f"Expected 38 digests, got {len(digests)}"

  counts = Counter()
  flags = []
  sheets = {}

  def record(item, pmcid, rule, row, col, valid, severity, detail):
    counts[(item, pmcid, rule)] += 1
    if not valid:
      flags.append([item, pmcid, rule, f"R{row}C{col}", severity, detail])

  for r in digests:
    item = int(r["item"])
    pmcid = r["pmcid"]
    key = r["key"]
    fn = Path(key).name
    raw = (FILES / f"{item:03d}_{pmcid}_{fn}").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == r["sha256"], f"SHA mismatch for item {item}"
    try:
      wb = load_workbook(item, pmcid, key)
      sheets[item] = wb
    except Exception as e:
      record(item, pmcid, "static_parse", 0, 0, False, "parse_limit", f"{type(e).__name__}: {e}")
      continue

    # Generic checks on intervals & P-value ranges across every parsed sheet
    for sh, grid in sorted(wb.items()):
      p_cols = set()
      for (rr, cc), val in grid.items():
        s = norm(val).lower()
        if rr <= 6 and (
            s in ("p", "p value", "p-value", "p values", "p-values", "pval", "p_value", "p for trend", "p*", "p†", "p-val", "fdr", "q-value", "q value", "p_all")
            or re.fullmatch(r"p\s*(?:value|\(.+\))?", s)
        ):
          p_cols.add(cc)
      for (rr, cc), val in sorted(grid.items()):
        s = norm(val)
        if not s:
          continue
        if item not in (273, 323, 324):  # 273 has mean (SD), 323/324 use 90% CI checked below
          ci = parse_ci(s)
          if ci:
            x, lo, hi = ci
            if item not in (33, 274):  # linear diff CIs checked separately if needed
              record(item, pmcid, "interval_bounds", rr, cc, (lo <= x <= hi) or (hi <= x <= lo), "major", s)
            else:
              record(item, pmcid, "interval_bounds", rr, cc, lo <= x <= hi, "major", s)
        if cc in p_cols and rr > 2:
          m = re.fullmatch(r"(?:[<>]=?\s*)?([+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)", s)
          if m:
            pv = float(m.group(1))
            record(item, pmcid, "p_range", rr, cc, 0.0 <= pv <= 1.0, "major", f"p={pv}")

  # 22: Delphi Likert row sums == 100.0%
  g22 = sheets[22][1]
  for rr in range(3, max(x[0] for x in g22) + 1):
    vals = [g22.get((rr, cc)) for cc in range(3, 10)]
    if all(is_num(v) for v in vals):
      tot = sum(vals)
      record(22, "PMC13441556", "pct_sum_100", rr, 3, abs(tot - 100.0) <= 0.35, "minor", f"sum={tot:.2f}%")

  # 25: PMC13441557 baseline characteristics n (%) vs n=1656 (C3) and n=3402 (C4)
  g25 = sheets[25][1]
  for (rr, cc), v in sorted(g25.items()):
    m = re.fullmatch(r"([\d,]+)\s*\(([\d.]+)\)", norm(v))
    if m and rr >= 3 and cc in (3, 4):
      denom = 1656.0 if cc == 3 else 3402.0
      cnt, pct = float(m.group(1).replace(",", "")), float(m.group(2))
      record(25, "PMC13441557", "count_pct", rr, cc, abs(100.0 * cnt / denom - pct) <= 0.15, "minor", f"{norm(v)} vs {cnt:.0f}/{denom:.0f}={100*cnt/denom:.2f}%")

  # 26: Pearson r in [-1, 1], MAE >= 0
  g26 = sheets[26][1]
  for rr in range(3, max(x[0] for x in g26) + 1):
    rv, mae = g26.get((rr, 2)), g26.get((rr, 3))
    if is_num(rv) and is_num(mae):
      record(26, "PMC13441557", "range_check", rr, 2, -1.0 <= rv <= 1.0 and mae >= 0.0, "major", f"r={rv}, mae={mae}")

  # 27: Visits by trajectory non-negative finite
  g27 = sheets[27][1]
  for (rr, cc), v in sorted(g27.items()):
    if rr >= 3 and cc >= 2 and is_num(v):
      record(27, "PMC13441557", "nonneg_finite", rr, cc, v >= 0, "major", f"v={v}")

  # 28, 29: Diagnosis counts <= trajectory header n
  for it in (28, 29):
    g = sheets[it][1]
    hdr_n = {}
    for cc in range(2, max(x[1] for x in g) + 1):
      m = re.search(r"n\s*=\s*(\d+)", norm(g.get((2, cc), "")))
      if m:
        hdr_n[cc] = int(m.group(1))
    for rr in range(3, max(x[0] for x in g) + 1):
      for cc, hn in hdr_n.items():
        v = g.get((rr, cc))
        if is_num(v):
          record(it, "PMC13441557", "count_le_n", rr, cc, 0 <= v <= hn, "major", f"{v:.0f} vs n={hn}")

  # 30, 31: Prediction metrics in [0, 1] and F1 <= harmonic mean (fold-avg Jensen bound)
  for it in (30, 31):
    g = sheets[it][1]
    for rr in range(3, 8):
      vals = [g.get((rr, cc)) for cc in range(2, 7)]
      if all(is_num(v) for v in vals):
        acc, auc, prec, rec, f1 = vals
        hm = (2.0 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        ok = all(0.0 <= v <= 1.0 for v in vals) and f1 <= hm + 0.005
        record(it, "PMC13441557", "metric_bounds", rr, 6, ok, "major", f"P={prec:.4f}, R={rec:.4f}, F1={f1:.4f}, hm={hm:.4f}")

  # 34: Spearman correlations in [-1, 1]
  g34 = sheets[34][1]
  for (rr, cc), v in sorted(g34.items()):
    if rr >= 3 and cc in (2, 4) and is_num(v):
      record(34, "PMC13441560", "range_check", rr, cc, -1.0 <= v <= 1.0, "major", f"rho={v}")

  # 53: Model selection criteria finite, df > 0
  g53 = sheets[53][1]
  for rr in range(2, max(x[0] for x in g53) + 1):
    dfv, aic, bic = g53.get((rr, 3)), g53.get((rr, 4)), g53.get((rr, 5))
    if all(is_num(v) for v in (dfv, aic, bic)):
      record(53, "PMC13536594", "model_criteria", rr, 3, dfv > 0, "major", f"df={dfv}, aic={aic}, bic={bic}")

  # 187: Yokkaichi life table e >= 0, SE >= 0
  g187 = sheets[187][1]
  for (rr, cc), v in sorted(g187.items()):
    if rr >= 6 and cc >= 2 and is_num(v):
      record(187, "PMC2311286", "nonneg_finite", rr, cc, v >= 0, "major", f"v={v}")

  # 188: Correlation matrix in [-1, 1]
  g188 = sheets[188][1]
  for (rr, cc), v in sorted(g188.items()):
    if rr >= 3 and cc >= 2 and is_num(v):
      record(188, "PMC2669065", "range_check", rr, cc, -1.0 <= v <= 1.0, "major", f"r={v}")

  # 189, 239: finite numeric checks in addition to interval_bounds above
  for it, pmc in ((189, "PMC2669065"), (239, "PMC3489538")):
    g = sheets[it][1]
    for (rr, cc), v in sorted(g.items()):
      if rr >= 4 and is_num(v):
        record(it, pmc, "finite_numeric", rr, cc, math.isfinite(v), "major", f"v={v}")

  # 273: PMC4055937 vilanterol RCT country N sum & Female %
  g273 = sheets[273][1]
  country_ns = [int(re.search(r"N\s*=\s*(\d+)", norm(g273[4, cc])).group(1)) for cc in range(2, 7)]
  total_n = int(re.search(r"N\s*=\s*(\d+)", norm(g273[4, 7])).group(1))
  record(273, "PMC4055937", "sum_check", 4, 7, sum(country_ns) == total_n, "major", f"country_Ns={country_ns} sum={sum(country_ns)} vs total={total_n}")
  f_counts = []
  for cc, cn in zip(range(2, 7), country_ns):
    m = re.fullmatch(r"(\d+)\s*\((\d+)\)", norm(g273[6, cc]))
    cnt, pct = int(m.group(1)), int(m.group(2))
    f_counts.append(cnt)
    exp = 100.0 * cnt / cn
    record(273, "PMC4055937", "count_pct", 6, cc, abs(exp - pct) <= 0.6, "major", f"{norm(g273[6, cc])} vs {cnt}/{cn}={exp:.2f}%")
  tf_cnt, tf_pct = map(int, re.fullmatch(r"(\d+)\s*\((\d+)\)", norm(g273[6, 7])).groups())
  record(273, "PMC4055937", "sum_check", 6, 7, sum(f_counts) == tf_cnt, "major", f"female_sum={sum(f_counts)} vs total={tf_cnt}")
  record(273, "PMC4055937", "count_pct", 6, 7, abs(100.0 * tf_cnt / total_n - tf_pct) <= 0.6, "major", f"{tf_cnt}/{total_n}={100*tf_cnt/total_n:.2f}% vs {tf_pct}%")

  # 274: PMC4055937 PEF diff vs placebo = active - placebo
  g274 = sheets[274][1]
  for dr in (7, 14):
    pbo = float(g274[dr, 4])
    for cc in (2, 3):
      act = float(g274[dr, cc])
      diff_rep = float(g274[dr + 2, cc])
      record(274, "PMC4055937", "diff_check", dr + 2, cc, abs((act - pbo) - diff_rep) <= 0.2, "major", f"{act}-{pbo}={act-pbo:.1f} vs rep={diff_rep}")

  # 275: PMC4055937 GAC responders N == Resp + NonResp & %
  g275 = sheets[275][1]
  for nr in (6, 13, 21, 28):
    for cc in (2, 3, 4):
      nn = int(float(g275[nr, cc]))
      rn, rp = map(int, re.fullmatch(r"(\d+)\s*\((\d+)\)", norm(g275[nr + 1, cc])).groups())
      un, up = map(int, re.fullmatch(r"(\d+)\s*\((\d+)\)", norm(g275[nr + 2, cc])).groups())
      record(275, "PMC4055937", "sum_check", nr, cc, rn + un == nn, "major", f"{rn}+{un}={rn+un} vs N={nn}")
      record(275, "PMC4055937", "count_pct", nr + 1, cc, abs(100.0 * rn / nn - rp) <= 0.6, "major", f"{rn}/{nn}={100*rn/nn:.1f}% vs {rp}%")

  # 323, 324: PMC4797126 quilizumab 90% CI Wald P consistency
  for it in (323, 324):
    g = sheets[it][1]
    for rr in range(1, max(x[0] for x in g) + 1):
      for cc in (3, 4, 5):
        s = norm(g.get((rr, cc), ""))
        m = re.fullmatch(r"([+-]?\d+\.\d+)%?\s*\(\s*([+-]?\d+\.\d+)\s+to\s+([+-]?\d+\.\d+)\s*\)", s)
        if m:
          x, lo, hi = map(float, m.groups())
          pv = g.get((rr + 1, cc))
          if is_num(pv) and hi > lo:
            se = (hi - lo) / (2.0 * Z90)
            pw = math.erfc(abs(x / se) / math.sqrt(2.0))
            record(it, "PMC4797126", "ci90_p_wald", rr, cc, abs(pw - pv) <= 0.05, "major", f"{s} rep_p={pv} z90_p={pw:.4f}")

  # 476, 477: PMC6182203 non-negative finite
  for it in (476, 477):
    g = sheets[it][1]
    for (rr, cc), v in sorted(g.items()):
      if rr >= 3 and cc >= 2 and is_num(v):
        record(it, "PMC6182203", "nonneg_finite", rr, cc, v >= 0, "major", f"v={v}")

  # 478: PMC6182203 sputum sums & %
  g478 = sheets[478][1]
  for cc in range(2, 7):
    hn = int(re.search(r"n\s*=\s*(\d+)", norm(g478[2, cc])).group(1))
    s = 0
    for rr in range(3, 7):
      m = re.fullmatch(r"(\d+)\s*\(([\d.]+)\)", norm(g478[rr, cc]))
      cnt, pct = int(m.group(1)), float(m.group(2))
      s += cnt
      record(478, "PMC6182203", "count_pct", rr, cc, abs(100.0 * cnt / hn - pct) <= 0.11, "major", f"{cnt}/{hn}={100*cnt/hn:.2f}% vs {pct}%")
    record(478, "PMC6182203", "sum_check", 2, cc, s == hn, "major", f"sum={s} vs n={hn}")

  # 479: PMC6182203 trajectory n sum == 2645
  g479 = sheets[479][1]
  tns = [int(re.search(r"n\s*=\s*([\d,]+)", norm(g479[2, cc])).group(1).replace(",", "")) for cc in range(3, 8)]
  record(479, "PMC6182203", "sum_check", 2, 3, sum(tns) == 2645, "major", f"traj_ns={tns} sum={sum(tns)} vs 2645")

  # 484: PMC6221547 elife-35856-supp3.xlsx split-column OR/lower/upper/p_value
  wb484 = sheets[484]
  for sh in (1, 2, 3, 4):
    g = wb484[sh]
    for rr in range(2, max(x[0] for x in g) + 1):
      pred = norm(g.get((rr, 1), ""))
      o, lo, hi, pv = g.get((rr, 2)), g.get((rr, 3)), g.get((rr, 4)), g.get((rr, 5))
      if not all(is_num(z) for z in (o, lo, hi, pv)):
        continue
      if lo == 0.0 and hi == 0.0 and pv == 1.0:
        record(484, "PMC6221547", "degenerate_separation", rr, 2, False, "note", f"s{sh} {pred}: OR={o}, CI=[0,0], p=1 (complete separation)")
      else:
        record(484, "PMC6221547", "split_or_bounds", rr, 2, lo <= o <= hi, "major", f"s{sh} {pred}: OR={o}, CI=[{lo},{hi}]")
        if lo > 0 and hi > lo:
          se = (math.log(hi) - math.log(lo)) / (2.0 * Z95)
          pw = math.erfc(abs(math.log(o) / se) / math.sqrt(2.0))
          mismatch = abs(pw - pv) > 0.15 and ((pw < 0.05) != (pv < 0.05))
          record(484, "PMC6221547", "ci_p_wald", rr, 5, not mismatch, "major", f"s{sh} {pred}: p={pv} vs wald_p={pw:.4f}")

  # 512-517: PMC6340798 non-negative finite tables
  for it in (512, 513, 514, 515, 516, 517):
    g = sheets[it][1]
    for (rr, cc), v in sorted(g.items()):
      if rr >= 4 and cc >= 2 and is_num(v):
        record(it, "PMC6340798", "nonneg_finite", rr, cc, v >= 0, "major", f"v={v}")

  # 526: PMC6379931 VitD3 pilot RCT adverse events
  g526 = sheets[526][1]
  for rr in list(range(6, 20)) + [21]:
    for ec, pc, arm_n, arm in ((2, 3, 23, "VitD"), (5, 6, 24, "Pbo")):
      ev = int(float(g526[rr, ec]))
      m = re.fullmatch(r"(\d+)\s*\((\d+)\)", norm(g526[rr, pc]))
      pn, pp = int(m.group(1)), int(m.group(2))
      record(526, "PMC6379931", "ae_bounds", rr, pc, 0 <= pn <= ev and pn <= arm_n, "major", f"{arm}: patients={pn}, events={ev}, N={arm_n}")
      record(526, "PMC6379931", "count_pct", rr, pc, abs(100.0 * pn / arm_n - pp) <= 0.6, "major", f"{arm}: {pn}/{arm_n}={100*pn/arm_n:.1f}% vs {pp}%")

  # 540: PMC6439196 split-column OR inside 95% CI
  g540 = sheets[540][1]
  for rr in range(3, 12):
    o = float(g540[rr, 3])
    lo, hi = map(float, norm(g540[rr, 4]).split("-"))
    record(540, "PMC6439196", "split_or_bounds", rr, 3, lo <= o <= hi, "major", f"OR={o}, CI=[{lo},{hi}]")

  # 541: PMC6439196 finite clinical values + P-values already checked
  g541 = sheets[541][1]
  for (rr, cc), v in sorted(g541.items()):
    if rr >= 3 and cc >= 2 and is_num(v):
      record(541, "PMC6439196", "finite_numeric", rr, cc, math.isfinite(v), "major", f"v={v}")

  # Verify 100% coverage: every item in digests.csv has >= 1 check row
  checked_items = {it for (it, _, _) in counts}
  digest_items = {int(r["item"]) for r in digests}
  assert checked_items == digest_items, f"Missing checks for: {sorted(digest_items - checked_items)}"

  with (HERE / "checks.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["item", "pmcid", "rule", "comparisons", "flags"])
    for (it, pmcid, rule), n in sorted(counts.items()):
      nf = sum(1 for x in flags if x[0] == it and x[2] == rule)
      w.writerow([it, pmcid, rule, n, nf])

  with (HERE / "flags.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["item", "pmcid", "rule", "cell", "severity", "detail"])
    w.writerows(flags)

  print(f"CHECKS_ROWS={len(counts)} TOTAL_COMPARISONS={sum(counts.values())} CHECKED_FILES={len(checked_items)}/{len(digest_items)} TOTAL_FLAGS={len(flags)}")
  for x in flags:
    print("  FLAG:", x)


if __name__ == "__main__":
  main()
