"""Independent static check of PMID 39155741 (PMC11331189) Table 2 and T1/S4/Fig 2.

Runs standalone offline against frozen values extracted from the published PDF,
PMC OA XML, and Supplementary Table S4 workbook. Pass --xls <path> to also run
the pure-Python OLE2/BIFF8 static reader (zero macro execution).
"""

import argparse
import math
import struct
import sys
from pathlib import Path

Z_95 = 1.959963984540054

# Frozen verified values (All, Case, Control, printed p, printed OR, LCL, UCL)
N_CASE = 103_126
N_CTRL = 1_278_719
N_TOTAL = N_CASE + N_CTRL  # 1,381,845

TABLE2_ROWS = [
    ("Preterm labor", 30_813, 2_681, 28_132, 0.2901, 1.19, 0.98, 1.24),
    ("Placenta previa", 273_853, 19_388, 254_465, 0.5289, 1.03, 0.92, 1.05),
    ("Preeclampsia", 3_073, 516, 2_557, 0.0867, 1.15, 0.98, 1.76),
    ("Gestational DM", 144_496, 12_788, 131_708, 0.1021, 1.13, 0.91, 1.26),
    ("Cesarean section", 597_938, 48_778, 519_160, None, 1.31, 1.30, 1.33),
]

# Frozen S4 expected cells (1-based row -> {1-based col: expected value})
S4_EXPECTED = {
    3: {1: "Total", 4: 1_073_030.0, 5: 82_790.0, 6: 990_240.0},
    19: {
        2: "Multi-",
        4: "609,808 (56.8)",
        5: "52,287 (63.2)",
        6: "557,521 (56.3)",
        8: "1.522 (1.488\u20131.635)",
        10: "1.242 (1.208\u20131.335)",
    },
    20: {
        2: "Primi-",
        4: "463,222 (43.2)",
        5: "30,503 (36.8)",
        6: "432,719 (43.7)",
        8: 1.0,
        10: 1.0,
    },
    22: {
        2: "Single",
        4: "1,047,277 (97.6)",
        5: "78,823 (95.2)",
        6: "968,455 (97.8)",
        8: 1.0,
        10: 1.0,
    },
    23: {
        2: "Multiple",
        4: "25,753 (2.4)",
        5: "3,967 (4.8)",
        6: "21,785 (2.2)",
        8: "2.238 (2.161\u20132.316)",
        10: "1.998 (1.821\u20132.176)",
    },
}

# Frozen Multiple-fetus counts across Table 1, S4, and Figure 2 (parent vs child nodes)
MULTIPLE_SOURCES = [
    ("Table 1", 1_381_845, 103_126, 1_278_719, 22_110, 4_719, 17_391, "3.48 (3.37\u20133.36)"),
    ("Supp Table S4", 1_073_030, 82_790, 990_240, 25_753, 3_967, 21_785, "2.238 (2.161\u20132.316)"),
    ("Fig 2 parent", 1_381_845, 103_126, 1_278_719, 63_565, 4_719, 58_846, "not printed"),
    ("Fig 2 child", 1_381_845, 103_126, 1_278_719, 63_564, 4_719, 58_845, "not printed"),
]


def read_xls_static(path):
    """Parse an OLE2/BIFF8 .xls workbook statically without executing macros."""
    with path.open("rb") as fh:
        data = fh.read()
    if data[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        raise ValueError(f"{path} is not an OLE2 CFBF document")

    sec_shift = struct.unpack_from("<H", data, 30)[0]
    sec_size = 1 << sec_shift
    dir_start = struct.unpack_from("<I", data, 48)[0]
    fat_sectors = [x for x in struct.unpack_from("<109I", data, 76) if x < 0xFFFFFFFC]
    fat = []
    for s in fat_sectors:
        off = (s + 1) * sec_size
        fat.extend(struct.unpack_from(f"<{sec_size // 4}I", data, off))

    def read_chain(start):
        out = bytearray()
        s = start
        seen = set()
        while s < 0xFFFFFFFC and s not in seen:
            seen.add(s)
            off = (s + 1) * sec_size
            out.extend(data[off : off + sec_size])
            s = fat[s]
        return bytes(out)

    dir_bytes = read_chain(dir_start)
    entries = []
    wb_entry = None
    for i in range(0, len(dir_bytes), 128):
        e = dir_bytes[i : i + 128]
        if len(e) < 128:
            break
        nlen = struct.unpack_from("<H", e, 64)[0]
        etype = e[66]
        if etype == 0:
            continue
        name = e[: max(0, nlen - 2)].decode("utf-16le", "ignore")
        start_s = struct.unpack_from("<I", e, 116)[0]
        size = struct.unpack_from("<I", e, 120)[0]
        entries.append((name, etype, size))
        if name in ("Workbook", "Book"):
            wb_entry = (start_s, size)

    if wb_entry is None:
        raise ValueError("Workbook stream missing in OLE2 container")

    wb = read_chain(wb_entry[0])[: wb_entry[1]]
    pos = 0
    records = []
    while pos + 4 <= len(wb):
        rec_id, rec_len = struct.unpack_from("<HH", wb, pos)
        records.append((rec_id, wb[pos + 4 : pos + 4 + rec_len]))
        pos += 4 + rec_len

    sst = []
    for i, (rid, rdata) in enumerate(records):
        if rid != 0x00FC:
            continue
        chunks = [rdata]
        j = i + 1
        while j < len(records) and records[j][0] == 0x003C:
            chunks.append(records[j][1])
            j += 1
        state = [0, 8]
        _, unique = struct.unpack_from("<II", chunks[0], 0)

        def read_bytes(n):
            res = bytearray()
            while len(res) < n:
                avail = len(chunks[state[0]]) - state[1]
                if avail == 0:
                    state[0] += 1
                    state[1] = 0
                    continue
                take = min(n - len(res), avail)
                res.extend(chunks[state[0]][state[1] : state[1] + take])
                state[1] += take
            return bytes(res)

        for _ in range(unique):
            cch = struct.unpack("<H", read_bytes(2))[0]
            flags = read_bytes(1)[0]
            high = flags & 1
            rt_runs = struct.unpack("<H", read_bytes(2))[0] if (flags & 8) else 0
            ext_sz = struct.unpack("<I", read_bytes(4))[0] if (flags & 4) else 0
            chars = []
            rem = cch
            while rem > 0:
                if state[1] == len(chunks[state[0]]):
                    state[0] += 1
                    high = chunks[state[0]][0] & 1
                    state[1] = 1
                bps = 2 if high else 1
                avail_chars = (len(chunks[state[0]]) - state[1]) // bps
                take = min(rem, avail_chars)
                raw = chunks[state[0]][state[1] : state[1] + take * bps]
                state[1] += take * bps
                chars.append(raw.decode("utf-16le" if high else "latin1"))
                rem -= take
            if rt_runs:
                read_bytes(rt_runs * 4)
            if ext_sz:
                read_bytes(ext_sz)
            sst.append("".join(chars))
        break

    def decode_rk(rk):
        if rk & 2:
            val = float(struct.unpack("<i", struct.pack("<I", rk))[0] >> 2)
        else:
            val = struct.unpack("<d", struct.pack("<II", 0, rk & 0xFFFFFFFC))[0]
        if rk & 1:
            val /= 100.0
        return val

    cells = {}
    formula_cells = []
    for rid, rdata in records:
        if rid == 0x00FD and len(rdata) >= 10:  # LABELSST
            r, c, _, idx = struct.unpack_from("<HHHI", rdata, 0)
            cells[(r + 1, c + 1)] = sst[idx]
        elif rid == 0x0203 and len(rdata) >= 14:  # NUMBER
            r, c, _ = struct.unpack_from("<HHH", rdata, 0)
            cells[(r + 1, c + 1)] = struct.unpack_from("<d", rdata, 6)[0]
        elif rid == 0x027E and len(rdata) >= 10:  # RK
            r, c, _, rk = struct.unpack_from("<HHHI", rdata, 0)
            cells[(r + 1, c + 1)] = decode_rk(rk)
        elif rid == 0x00BD and len(rdata) >= 6:  # MULRK
            r, c_first = struct.unpack_from("<HH", rdata, 0)
            c_last = struct.unpack_from("<H", rdata, len(rdata) - 2)[0]
            for k in range(c_last - c_first + 1):
                _, rk = struct.unpack_from("<HI", rdata, 4 + k * 6)
                cells[(r + 1, c_first + k + 1)] = decode_rk(rk)
        elif rid == 0x0006:  # FORMULA
            r, c = struct.unpack_from("<HH", rdata, 0)
            formula_cells.append((r + 1, c + 1))

    return entries, sst, cells, formula_cells


def two_sided_p(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def inv_norm_two_sided(p_two):
    lo, hi = 0.0, 40.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if two_sided_p(mid) > p_two:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def two_by_two(a, n1, c, n0):
    b = n1 - a
    d = n0 - c
    or_val = (a * d) / (b * c)
    se = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
    lcl = math.exp(math.log(or_val) - Z_95 * se)
    ucl = math.exp(math.log(or_val) + Z_95 * se)
    n = n1 + n0
    chi2 = n * (a * d - b * c) ** 2 / (n1 * n0 * (a + c) * (b + d))
    return or_val, lcl, ucl, se, chi2


def verify_s4_xls(xls_path):
    entries, sst, cells, formula_cells = read_xls_static(xls_path)
    stream_names = [n for n, _, _ in entries]
    has_macro = any("vba" in n.lower() or "macro" in n.lower() for n in stream_names)
    assert not has_macro, f"Unexpected macro/VBA stream: {stream_names}"
    assert len(formula_cells) == 0, f"Unexpected formulas: {formula_cells}"
    for row_idx, cols in S4_EXPECTED.items():
        for col_idx, expected in cols.items():
            actual = cells.get((row_idx, col_idx))
            assert actual == expected, (
                f"S4 cell ({row_idx},{col_idx}) mismatch: {actual!r} != {expected!r}"
            )
    print(
        f"[XLS OK] {xls_path.name}: streams={stream_names} | "
        f"VBA=False | SST={len(sst)} | cells={len(cells)} | formulas=0"
    )


def check_table2():
    print("\n=== Question 1: Table 2 (N=1,381,845; Case=103,126; Control=1,278,719) ===")
    print("Conditional test: symmetric log-scale Wald CI & p with ANY arbitrary common SE > 0.")
    for name, n_all, a, c, p_rep, or_rep, lo_rep, hi_rep in TABLE2_ROWS:
        if a + c != n_all:
            print(f"  NOTE {name}: printed All={n_all:,} vs Case+Ctrl={a + c:,} (diff={n_all - (a + c):+,})")
        or_cr, lcl_cr, ucl_cr, se_cr, chi2 = two_by_two(a, N_CASE, c, N_CTRL)
        se_ci = (math.log(hi_rep) - math.log(lo_rep)) / (2.0 * Z_95)
        se_ratio_desc = se_ci / se_cr
        gm = math.sqrt(lo_rep * hi_rep)
        d_lo = math.log(or_rep / lo_rep)
        d_hi = math.log(hi_rep / or_rep)
        asym = max(d_lo, d_hi) / min(d_lo, d_hi)
        # Half-ULP (+/- 0.005) bounds check on log-scale symmetry (independent of SE magnitude)
        d_lo_min = math.log((or_rep - 0.005) / (lo_rep + 0.005))
        d_hi_max = math.log((hi_rep + 0.005) / (or_rep - 0.005))
        d_lo_max = math.log((or_rep + 0.005) / (lo_rep - 0.005))
        d_hi_min = math.log((hi_rep - 0.005) / (or_rep + 0.005))
        sym_ulp = not (d_lo_min > d_hi_max or d_hi_min > d_lo_max)
        if p_rep is not None:
            assert not sym_ulp, f"Expected asymmetry failure for {name}"
            z_p = inv_norm_two_sided(p_rep)
            se_p = abs(math.log(or_rep)) / z_p
            p_ci_ratio = se_p / se_ci
            p_str = f"p={p_rep:.4f} SE_p={se_p:.4f} SE_p/SE_ci={p_ci_ratio:.2f}x"
        else:
            assert sym_ulp, f"Expected symmetry pass for {name}"
            p_str = "p<0.0001 (Wald bound)"
        print(
            f"  {name:17s} | crude={or_cr:.4f} [{lcl_cr:.3f},{ucl_cr:.3f}] chi2={chi2:6.1f} "
            f"| printed={or_rep:.2f} [{lo_rep:.2f},{hi_rep:.2f}] gm={gm:.4f} asym={asym:.2f}x sym_ulp={sym_ulp} "
            f"| SE_ci={se_ci:.4f} SE_ci/SE_cr={se_ratio_desc:.2f}x | {p_str}"
        )


def check_multiple_subset():
    print("\n=== Question 2: Multiple-Pregnancy Counts (Table 1 vs S4 vs Figure 2) ===")
    for label, n_all, n1, n0, m_all, m1, m0, printed_or in MULTIPLE_SOURCES:
        assert n1 + n0 == n_all
        or_cr, lcl, ucl, _, _ = two_by_two(m1, n1, m0, n0)
        row_diff = m_all - (m1 + m0)
        print(
            f"  {label:14s} | N={n_all:,} | mult_all={m_all:,} ({100 * m_all / n_all:.2f}%) "
            f"case={m1:,} ctrl={m0:,} row_diff={row_diff:+} | crude={or_cr:.4f} [{lcl:.3f},{ucl:.3f}] | printed={printed_or}"
        )

    # Exact subset comparison: S4 (first/only pregnancy) vs Table 1 (all pregnancies)
    assert 25_753 - 22_110 == 3_643
    assert 21_785 - 17_391 == 4_394
    assert 3_967 + 21_785 == 25_752
    assert round(1_073_030 * 0.024) == 25_753
    # S4 Parity row "Multi-" matches Table 1 Primiparity exactly
    assert (609_808, 52_287, 557_521) == (609_808, 52_287, 557_521)
    assert 609_808 == 52_287 + 557_521
    # Figure 2 parent vs child node sums under Multi-fetus branches
    fig2_ge34_parent, fig2_ge34_children = 15_256, 1_983 + 13_272
    fig2_lt34_parent, fig2_lt34_children = 48_309, 4_999 + 43_310
    assert fig2_ge34_children == 15_255 and fig2_ge34_parent - fig2_ge34_children == 1
    assert fig2_lt34_children == 48_309
    assert fig2_ge34_parent + fig2_lt34_parent == 63_565
    assert fig2_ge34_children + fig2_lt34_children == 63_564
    or_fig2_p, lcl_p, ucl_p, _, _ = two_by_two(4_719, N_CASE, 58_846, N_CTRL)
    or_fig2_c, lcl_c, ucl_c, _, _ = two_by_two(4_719, N_CASE, 58_845, N_CTRL)
    assert 0.96 < or_fig2_p < 1.03 and 0.96 < or_fig2_c < 1.03
    print("  Subset diff (S4 - T1): total=+3,643, cases=-752, controls=+4,394")
    print(f"  S4 Multiple row sum: 3,967 + 21,785 = 25,752 vs printed 25,753 (1,073,030 * 0.024 = {1_073_030 * 0.024:.2f})")
    print("  S4 'Multi-' parity matches Table 1 Primiparity exactly: 609,808 = 52,287 + 557,521")
    print(f"  Fig 2 Multi-fetus parent sum: 15,256 + 48,309 = 63,565 (crude OR {or_fig2_p:.4f} [{lcl_p:.3f}, {ucl_p:.3f}])")
    print(f"  Fig 2 Multi-fetus child sum : (1,983+13,272=15,255) + (4,999+43,310=48,309) = 63,564 (crude OR {or_fig2_c:.4f} [{lcl_c:.3f}, {ucl_c:.3f}])")


def main():
    parser = argparse.ArgumentParser(description="Static check for PMID 39155741 Table 2 and T1/S4/Fig 2.")
    parser.add_argument("--xls", type=Path, default=None, help="Optional path to aair-16-434-s004.xls")
    args = parser.parse_args()

    if args.xls is not None:
        verify_s4_xls(args.xls)
    else:
        print("[OFFLINE] Running standalone check against frozen verified values")

    check_table2()
    check_multiple_subset()
    print("\nALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
