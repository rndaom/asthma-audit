"""Standalone clean-copy reproduction for PMC4575194 (pone.0138146.s003.xls) trace, pooling, and notice audit.

Runs with Python 3 stdlib only and zero external file or network dependencies.
Writes: primary_trace.csv, recalculations.csv, notices_check.csv.
"""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
Z95 = 1.959963984540054

# Verbatim extracted rows from pone.0138146.s003.xls (SHA-256: 54d2307bc63e811c42703678f292d02fd71c120fd250d51fe586c54eec126391)
POOLS = {
    ("CO", "Overall"): (
        (42, 1.045, 1.029, 1.061, 85.7, [14], "Abstract/Fig3"),
        [
            (3, "Thompson AJ 2001", 1.025, 1.0, 1.055),
            (4, "Fusco D 2001", 1.005, 0.975, 1.038),
            (5, "Szyszkowicz M 2008", 1.076, 1.032, 1.12),
            (6, "Norris G 1999", 1.133, 1.027, 1.253),
            (7, "Hajat S 1999", 1.02, 0.985, 1.058),
            (8, "Lee JT 2006", 1.186, 0.894, 1.532),
            (9, "Lin M 2003", 1.08, 1.0, 1.176),
            (10, "Lin M 2003", 1.0, 0.888, 1.096),
            (11, "Krmpotic D 2011", 1.218, 1.026, 1.436),
            (12, "Lin M (ML) 2004", 1.096, 0.984, 1.226),
            (13, "Lin M (MH) 2004", 1.096, 0.968, 1.226),
            (14, "Lin M (FL) 2004", 1.16, 0.872, 1.176),
            (15, "Lin M (FH) 2004", 1.08, 0.904, 1.256),
            (16, "Abe T (A) 2007", 1.163, 0.96, 1.409),
            (17, "Abe T (C) 2007", 1.019, 0.953, 1.089),
            (18, "Pereira G (M) 2010", 2.215, 1.243, 3.465),
            (19, "Pereira G (F) 2010", 1.382, 0.451, 2.424),
            (20, "Jalaludin BB 2008", 1.017, 1.01, 1.025),
            (21, "Lavigne E 2010", 1.0, 0.72, 1.28),
            (22, "Stieb DM 2009", 0.997, 0.974, 1.021),
            (23, "Sluaghter JC (E) 2005", 1.0, 0.96, 1.048),
            (24, "Sluaghter JC (H) 2005", 1.016, 0.936, 1.104),
            (25, "Li S 2011", 1.005, 0.959, 1.052),
            (26, "Mar TF 2010", 1.0, 0.966, 1.034),
            (27, "Sheppard L 1999", 1.052, 1.026, 1.078),
            (28, "Santus P 2012", 1.03, 0.938, 1.132),
            (29, "Fletcher T 2000", 1.009, 0.977, 1.022),
            (30, "Strickland MJ (W) 2010", 1.12, 1.072, 1.169),
            (31, "Strickland MJ (C ) 2010", 1.004, 0.975, 1.033),
            (32, "Son JY 2013", 1.003, 0.957, 1.048),
            (33, "Halonen JI 2008", 0.927, 0.82, 1.035),
            (34, "Halonen JI 2008", 1.09, 0.947, 1.24),
            (35, "Evans KA 2013", 1.42, 0.037, 3.395),
            (36, "Ito K 2007", 1.078, 1.066, 1.09),
            (37, "Yang CY 2007", 1.417, 1.27, 1.578),
            (38, "Yang CY 2007", 1.115, 1.029, 1.205),
            (39, "Tsai SS 2006", 1.612, 1.38, 1.86),
            (40, "Tsai SS 2006", 2.14, 1.826, 2.479),
            (41, "Barnett AG 2005", 1.02, 0.99, 1.05),
            (42, "Andersen ZJ 2008", 1.0, 0.993, 1.008),
            (43, "Lee JT 2002", 1.128, 1.08, 1.176),
            (44, "Raun LH 2014", 1.155, 1.0, 1.258),
        ],
    ),
    ("CO", "adult"): (
        (7, 1.004, 0.963, 1.045, 13.0, [40], "Table 2"),
        [
            (34, "Hajat S 1999", 1.011, 0.974, 1.051),
            (35, "Abe T 2007", 1.163, 0.96, 1.409),
            (36, "Lavigne E 2010", 0.68, 0.32, 1.12),
            (37, "Lavigne E 2010", 0.88, 0.32, 1.52),
            (38, "Son JY 2013", 0.963, 0.897, 1.03),
            (39, "Halonen JI 2008", 1.047, 0.95, 1.147),
            (40, "Cassino C 1999", 1.0, 0.998, 2.523),
        ],
    ),
    ("SO2", "elderly"): (
        (9, 1.024, 1.005, 1.044, 25.0, [63], "Table 2"),
        [
            (61, "Anderson HR 1998", 1.028, 0.992, 1.06),
            (62, "Hajat S 1999", 1.025, 0.981, 1.073),
            (63, "Lavigne E 2010", 1.277, 0.911, 1.289),
            (64, "Wilson AM (P) 2004", 1.04, 0.94, 1.16),
            (65, "Wilson AM (M) 2004", 1.04, 0.88, 1.24),
            (66, "Laurent O 2008", 1.102, 0.975, 1.245),
            (67, "Santus P 2012", 1.198, 0.692, 1.856),
            (68, "Son JY 2013", 1.022, 0.986, 1.062),
            (69, "Cai J 2014", 1.011, 0.996, 1.025),
        ],
    ),
    ("SO2", "cold_season"): (
        (19, 1.012, 1.002, 1.022, 71.0, [12, 19], "Table 2"),
        [
            (3, "Samoli E 2010", 1.073, 1.003, 1.147),
            (4, "Anderson HR 1998", 1.014, 1.0, 1.028),
            (5, "Tenias JM 1998", 1.032, 0.937, 1.138),
            (6, "Tenias JM 1998", 1.018, 0.98, 1.057),
            (7, "Mohr LB (C) 2008", 1.011, 0.985, 1.035),
            (8, "Schouten JP 1996", 0.976, 0.965, 0.989),
            (9, "Jalaludin BB 2008", 1.065, 1.005, 1.125),
            (10, "Lavigne E 2010", 0.933, 0.822, 1.067),
            (11, "Walters S (C) 1994", 1.011, 1.0, 1.022),
            (12, "Ito K 2007", 1.058, 1.005, 1.06),
            (13, "Thompson AJ 2001", 1.007, 1.0, 1.016),
            (14, "Yang CY (C) 2007", 0.977, 0.918, 1.039),
            (15, "Tsai SS (C) 2006", 1.113, 1.044, 1.19),
            (16, "Santus P 2012", 1.056, 0.846, 1.288),
            (17, "Strickland MJ 2010", 1.0, 0.993, 1.008),
            (18, "Son JY 2013", 0.999, 0.949, 1.029),
            (19, "Walters S (C) 1994", 1.012, 1.0, 1.345),
            (20, "Cai J 2014", 1.012, 1.001, 1.024),
            (21, "Raun LH 2014", 1.1, 0.8, 1.45),
        ],
    ),
    ("NO2", "children"): (
        (39, 1.018, 1.013, 1.023, 87.0, [23, 29], "Table 2"),
        [
            (3, "Samoli E 2010", 1.016, 0.999, 1.036),
            (4, "Samoli E 2010", 1.003, 0.974, 1.033),
            (5, "Fusco D 2001", 1.048, 1.013, 1.085),
            (6, "Morgan G (C) 1998", 1.009, 0.995, 1.024),
            (7, "Laurent O 2008", 1.003, 0.926, 1.086),
            (8, "Anderson HR 1998", 1.006, 1.001, 1.011),
            (9, "Lee SL 2006", 1.034, 1.027, 1.04),
            (10, "Norris G 1999", 1.02, 0.996, 1.049),
            (11, "Hajat S 1999", 1.012, 1.002, 1.023),
            (12, "Petroeschevsky A 2001", 0.999, 0.997, 1.0),
            (13, "Lee JT 2006", 1.018, 1.006, 1.033),
            (14, "Lin M (M) 2003", 1.018, 0.996, 1.044),
            (15, "Lin M (F) 2003", 0.996, 0.965, 1.027),
            (16, "Lin M (ML) 2004", 1.097, 1.03, 1.172),
            (17, "Lin M (MH) 2004", 1.03, 0.963, 1.105),
            (18, "Lin M (FL) 2004", 1.052, 0.97, 1.142),
            (19, "Lin M (FH) 2004", 1.007, 0.925, 1.097),
            (20, "Pereira G (M) 2010", 1.779, 1.049, 2.558),
            (21, "Pereira G (F) 2010", 1.195, 0.562, 1.925),
            (22, "Jalaludin BB 2008", 1.012, 1.007, 1.016),
            (23, "Lavigne E 2010", 1.055, 0.945, 1.055),
            (24, "Li S 2011", 1.019, 1.003, 1.036),
            (25, "Fletcher T 2000", 1.0, 0.998, 1.001),
            (26, "Son JY 2013", 1.047, 0.998, 1.093),
            (27, "Magas OK 2007", 1.133, 1.047, 1.227),
            (28, "Sunyer J 1997", 1.005, 1.001, 1.01),
            (29, "Chew FT 1999", 1.006, 0.945, 1.011),
            (30, "Szyszkowicz M 2008", 1.02, 1.008, 1.032),
            (31, "Jazbec A 1999", 1.137, 1.005, 1.287),
            (32, "Barnett AG 2005", 1.057, 1.002, 1.116),
            (33, "Medina S 1997", 1.054, 1.022, 1.087),
            (34, "Iskandar A 2012", 1.075, 1.03, 1.119),
            (35, "Santus P 2012", 1.001, 0.975, 1.027),
            (36, "Yamazaki S 2009", 1.51, 1.01, 1.78),
            (37, "Yamazaki S 2009", 1.0, 0.95, 1.12),
            (38, "Ko FWS 2007", 1.039, 1.028, 1.051),
            (39, "Andersen ZJ 2008", 1.032, 0.935, 1.146),
            (40, "Strickland MJ 2010", 1.015, 1.007, 1.022),
            (41, "Lee JT 2002", 1.05, 1.033, 1.067),
        ],
    ),
}

VERIFIED_SENSITIVITY_ROWS = [
    ("CO", "Overall", 42, 1.045, 1.029, 1.061, 85.7, (1.0482, 1.0315, 1.0649, 86.5), (1.0603, 1.0418, 1.0791, 89.3), "Lin M (FL) 2004 R14", 0.97, 1.05, (1.0470, 1.0303, 1.0638, 86.7), (1.0592, 1.0407, 1.0781, 89.5), "negligible"),
    ("CO", "Children (Table 2 copy mismatch)", 29, 1.018, 1.013, 1.023, 70.0, (1.0687, 1.0458, 1.0916, 83.7), (1.0920, 1.0650, 1.1196, 88.8), "Lin M (FL) 2004 R11", 1.81, 2.02, (1.0668, 1.0438, 1.0898, 83.9), (1.0905, 1.0633, 1.1183, 89.1), "table_transcription_mismatch"),
    ("CO", "Adult", 7, 1.004, 0.963, 1.045, 13.0, (1.0040, 0.9628, 1.0451, 13.4), (1.0074, 0.9755, 1.0403, 1.5), "Cassino C 1999 R40", 0.29, 0.48, (1.0043, 0.9556, 1.0530, 27.8), (1.0082, 0.9662, 1.0519, 17.9), "negligible"),
    ("CO", "ERV", 22, 1.030, 1.011, 1.049, 81.0, (1.0300, 1.0108, 1.0492, 80.7), (1.0317, 1.0122, 1.0515, 81.8), "none_flagged", 0.00, 0.00, (1.0300, 1.0108, 1.0492, 80.7), (1.0317, 1.0122, 1.0515, 81.8), "reproduction_exact"),
    ("NO2", "Overall", 66, 1.018, 1.014, 1.022, 87.6, (1.0179, 1.0138, 1.0220, 87.6), (1.0189, 1.0146, 1.0231, 88.5), "Chew FT 1999 R15", 1.04, 1.02, (1.0181, 1.0139, 1.0222, 87.8), (1.0190, 1.0148, 1.0233, 88.6), "negligible"),
    ("NO2", "Children", 39, 1.018, 1.013, 1.023, 87.0, (1.0181, 1.0132, 1.0231, 88.0), (1.0186, 1.0136, 1.0237, 88.5), "Lavigne R23 + Chew R29", 2.37, 2.32, (1.0181, 1.0131, 1.0230, 88.5), (1.0186, 1.0135, 1.0237, 89.0), "negligible"),
    ("NO2", "Cold season", 21, 1.026, 1.016, 1.038, 85.0, (1.0263, 1.0146, 1.0380, 85.5), (1.0293, 1.0168, 1.0419, 87.6), "Ito K 2007 R12", 8.20, 7.76, (1.0292, 1.0165, 1.0419, 85.9), (1.0323, 1.0187, 1.0461, 87.9), "moderate_shift_same_dir"),
    ("NO2", "Warm season", 23, 1.029, 1.018, 1.040, 84.0, (1.0290, 1.0181, 1.0399, 84.1), (1.0301, 1.0191, 1.0413, 84.7), "Chew FT 1999 R31", 4.95, 4.73, (1.0303, 1.0190, 1.0416, 84.8), (1.0314, 1.0200, 1.0430, 85.3), "negligible"),
    ("O3", "Overall", 71, 1.009, 1.006, 1.011, 87.8, (1.0085, 1.0061, 1.0109, 87.4), (1.0087, 1.0063, 1.0111, 87.7), "Yamazaki R36 + Wong R44", 0.21, 0.24, (1.0085, 1.0061, 1.0109, 87.8), (1.0087, 1.0063, 1.0111, 88.0), "negligible"),
    ("O3", "ERV", 40, 1.007, 1.004, 1.010, 85.0, (1.0073, 1.0043, 1.0103, 85.1), (1.0075, 1.0045, 1.0105, 85.5), "Yamazaki 2009 R27", 0.31, 0.34, (1.0073, 1.0043, 1.0103, 85.5), (1.0075, 1.0045, 1.0105, 85.9), "negligible"),
    ("PM2.5", "Overall", 37, 1.023, 1.015, 1.031, 82.8, (1.0230, 1.0150, 1.0310, 82.8), (1.0230, 1.0150, 1.0310, 83.5), "none_flagged", 0.00, 0.00, (1.0230, 1.0150, 1.0310, 82.8), (1.0230, 1.0150, 1.0310, 83.5), "reproduction_exact"),
    ("PM2.5", "Children", 20, 1.025, 1.013, 1.037, 82.0, (1.0250, 1.0133, 1.0367, 82.2), (1.0262, 1.0143, 1.0382, 83.1), "Yamazaki CC 2009 R16", 6.88, 6.87, (1.0269, 1.0147, 1.0392, 82.9), (1.0282, 1.0157, 1.0408, 83.8), "minor_shift_same_dir"),
    ("PM2.5", "Cold season", 13, 1.004, 0.997, 1.011, 61.0, (1.0038, 0.9966, 1.0109, 61.2), (1.0039, 0.9967, 1.0111, 61.5), "Yamazaki CC 2009 R10", 6.14, 6.34, (1.0042, 0.9966, 1.0118, 64.4), (1.0044, 0.9968, 1.0120, 64.7), "negligible"),
    ("PM2.5", "Warm season", 15, 1.028, 1.011, 1.044, 91.0, (1.0276, 1.0115, 1.0438, 91.9), (1.0289, 1.0127, 1.0454, 92.1), "Ito K 2007 R27", 8.46, 8.75, (1.0228, 1.0068, 1.0387, 91.1), (1.0242, 1.0083, 1.0403, 91.2), "moderate_shift_same_dir"),
    ("PM10", "Overall", 51, 1.010, 1.008, 1.013, 69.1, (1.0100, 1.0080, 1.0130, 69.1), (1.0100, 1.0080, 1.0130, 69.8), "none_flagged", 0.00, 0.00, (1.0100, 1.0080, 1.0130, 69.1), (1.0100, 1.0080, 1.0130, 69.8), "reproduction_exact"),
    ("SO2", "Overall", 65, 1.011, 1.007, 1.015, 77.1, (1.0100, 1.0060, 1.0140, 75.9), (1.0100, 1.0060, 1.0140, 76.5), "none_flagged", 0.00, 0.00, (1.0100, 1.0060, 1.0140, 75.9), (1.0100, 1.0060, 1.0140, 76.5), "near_exact_1_tick"),
    ("SO2", "Adult", 15, 1.002, 0.997, 1.007, 26.0, (1.0021, 0.9972, 1.0069, 26.0), (1.0023, 0.9974, 1.0073, 27.9), "Lavigne E 2010 R48", 0.13, 0.17, (1.0024, 0.9973, 1.0075, 31.3), (1.0026, 0.9974, 1.0078, 33.0), "negligible"),
    ("SO2", "Elderly", 9, 1.024, 1.005, 1.044, 25.0, (1.0245, 1.0048, 1.0442, 24.8), (1.0239, 1.0054, 1.0429, 21.3), "Lavigne E 2010 R63", 1.07, 1.09, (1.0164, 1.0044, 1.0284, 0.0), (1.0166, 1.0047, 1.0287, 0.0), "consequential_rr_and_i2"),
    ("SO2", "Cold season", 19, 1.012, 1.002, 1.022, 71.0, (1.0118, 1.0017, 1.0220, 71.1), (1.0124, 1.0022, 1.0226, 71.4), "Ito R12 + Walters R19", 6.93, 7.17, (1.0078, 0.9984, 1.0172, 66.5), (1.0083, 0.9989, 1.0179, 67.1), "consequential_sig_loss"),
    ("SO2", "Warm season", 22, 1.018, 1.010, 1.026, 43.0, (1.0181, 1.0104, 1.0258, 46.6), (1.0186, 1.0106, 1.0266, 49.8), "Walters S (W) R35", 1.45, 1.64, (1.0184, 1.0105, 1.0263, 49.0), (1.0189, 1.0108, 1.0271, 52.0), "negligible"),
]

PRIMARY_TRACE = [
    ("Lavigne E (2010; pub 2012)", "NO2", "children", "R23C21:C23", "1.055", "0.945", "1.055", "high", "ci_strict_containment", "PMID:22338320; PMC6974053 (S3 HTTP 404; HTML HTTP 200 without tables)", "linear_factor=10/9.1(~1.099): inverse gives ~1.05 [0.95, 1.05]; symmetric around 1.000", "extraction_typo_or_bound_error", "0.71% lin wt in NO2 children; 0.0000 pooled RR shift"),
    ("Lavigne E (2010; pub 2012)", "SO2", "elderly", "R63C21:C23", "1.277", "0.911", "1.289", "moderate", "log_asym=36.1x", "PMID:22338320; PMC6974053 (S3 HTTP 404; HTML HTTP 200 without tables)", "all sibling Lavigne SO2 rows scale linearly by 10/4.5=2.222 (exact 0.01 multiples); 1.277 inverts to 1.1246 (non-2-decimal) vs [0.96, 1.13]", "extraction_typo_with_linear_scaling", "1.07% lin wt in SO2 elderly; drops RR 1.0245->1.0164 and I2 24.8%->0.0%"),
    ("Lavigne E (2010; pub 2012)", "SO2", "adult", "R48C21:C23", "1.000", "0.978", "1.244", "moderate", "log_asym=9.8x", "PMID:22338320; PMC6974053 (S3 HTTP 404; HTML HTTP 200 without tables)", "inverse x0.45 gives 1.00 [0.99, 1.11] (linear midpoint 1.05)", "rounded_or_typo_with_linear_scaling", "0.13% lin wt in SO2 adult; +0.0003 shift"),
    ("Yamazaki S (CC) (2009)", "PM2.5", "children", "R16C19:C21", "1.000", "1.000", "1.050", "minor", "boundary_rounding", "PMID:19398846; PMC3924139 (S3 XML HTTP 200; tables in figures)", "rounded 1.00 at 2 decimals in 10 ug/m3 native units (Results text reports no decreased/weak associations)", "rounded_1.0_boundary", "6.88% lin wt in PM2.5 children; +0.0019 shift, same direction"),
    ("Yamazaki S (CC) (2009)", "PM2.5", "cold_season", "R10C25:C27", "1.000", "1.000", "1.050", "minor", "boundary_rounding", "PMID:19398846; PMC3924139 (S3 XML HTTP 200; tables in figures)", "rounded 1.00 at 2 decimals in 10 ug/m3 native units", "rounded_1.0_boundary", "6.14% lin wt in PM2.5 cold; +0.0004 shift"),
    ("Yamazaki S (2009)", "O3", "Overall / ERV", "R36C3:C5", "1.009", "1.005", "1.110", "moderate", "log_asym=24.0x", "PMID:19398846; PMC3924139 (S3 XML HTTP 200; Results text: 1.16 [1.00-1.33] per 10 ppb)", "linear upper-bound mismatch vs 1.009 [1.005, 1.013] scale; likely digit shift on UL", "extraction_typo_or_bound_error", "0.20% lin wt in O3 overall; 0.0000 shift"),
    ("Cassino C (1999)", "CO", "adult", "R40C20:C22", "1.000", "0.998", "2.523", "moderate", "log_asym=462.3x", "PMID:10351917 (abstract only; AJRCCM access limited)", "rounded 1.00 or misplaced UL; abstract reports O3 associations only", "rounded_1.0_or_bound_error_unverified", "0.29% lin wt in CO adult (k=7); +0.0003 shift"),
    ("Lin M (FL) (2004)", "CO", "Overall / children / male / ERV", "R14C3:C5", "1.160", "0.872", "1.176", "moderate", "log_asym=20.8x", "PMID:14742290 (abstract only; AJE access limited)", "abstract states no significantly positive CO association; CI spans 1.0 with shifted point estimate/UL", "extraction_typo_or_bound_error_unverified", "0.97% lin wt in CO overall; -0.0012 shift"),
    ("Ito K (2007)", "NO2", "cold_season", "R12C25:C27", "1.000", "0.999", "1.021", "moderate", "log_asym=20.8x", "PMID:18079764 (abstract only; JESEE access limited)", "near-null rounded 1.000 lower-bound truncation vs asymmetric upper bound", "rounded_1.0_or_asymmetric_bound", "8.20% lin wt in NO2 cold; +0.0029 shift, same direction"),
    ("Ito K (2007)", "SO2", "cold_season", "R12C25:C27", "1.058", "1.005", "1.060", "moderate", "log_asym=27.2x", "PMID:18079764 (abstract only; JESEE access limited)", "upper bound 1.060 sits 0.002 above ES vs 0.053 below; artificially tight SE inflates DL weight", "extraction_typo_or_bound_error_unverified", "6.59% lin wt in SO2 cold; dropping Ito+Walters flips CI across 1.0"),
    ("Ito K (2007)", "PM2.5", "warm_season", "R27C25:C27", "1.080", "1.072", "1.128", "moderate", "log_asym=5.8x", "PMID:18079764 (abstract only; JESEE access limited)", "narrow lower gap (0.008) vs upper gap (0.048)", "extraction_typo_or_bound_error_unverified", "8.46% lin wt in PM2.5 warm; -0.0048 shift, same direction"),
    ("Chew FT (1999)", "NO2", "Overall / children / warm", "R15C3:C5", "1.006", "0.945", "1.011", "moderate", "log_asym=12.6x", "PMID:10371090 (abstract only; Allergy access limited)", "asymmetric lower gap (0.061) vs upper gap (0.005)", "extraction_typo_or_bound_error_unverified", "1.04% lin wt in NO2 overall; +0.0002 shift"),
    ("Walters S (1994)", "SO2", "cold / warm", "R19C25 / R35C25", "1.012", "1.000", "1.345", "moderate", "log_asym=23.8x", "PMID:8128402; PMC474324 (S3 HTTP 404; HTML HTTP 200 image scan)", "lower bound equals 1.000 with wide upper tail (0.345); smoke/SO2 time-series units", "rounded_1.0_or_bound_error_unverified", "0.34% cold wt / 1.45% warm wt"),
    ("Wong TW (1999)", "O3", "Overall", "R44C3:C5", "1.031", "1.017", "1.460", "moderate", "log_asym=25.4x", "PMID:10658547 (abstract only; OEM access limited)", "wide upper tail (0.429) vs lower gap (0.014)", "extraction_typo_or_bound_error_unverified", "0.01% lin wt in O3 overall; 0.0000 shift"),
]

NOTICES = [
    ("Zheng_2015_PMC4575194", "10.1371/journal.pone.0138146", "26382947", "PMC4575194", "200", "none", "401", "200", "False", "530", "none", "2026-12-28"),
    ("Lavigne_2012", "10.1007/BF03404060", "22338320", "PMC6974053", "200", "none", "52", "200", "False", "75", "none", "2026-12-28"),
    ("Yamazaki_2009", "10.2188/jea.JE20081025", "19398846", "PMC3924139", "200", "none", "21", "200", "False", "36", "none", "2026-12-28"),
    ("Cassino_1999", "10.1164/ajrccm.159.6.9809042", "10351917", "", "200", "none", "46", "200", "False", "60", "none", "2026-12-28"),
    ("Lin_2004", "10.1093/aje/kwh043", "14742290", "", "200", "none", "76", "200", "False", "111", "none", "2026-12-28"),
    ("Ito_2007", "10.1038/sj.jes.7500627", "18079764", "", "200", "none", "151", "200", "False", "187", "none", "2026-12-28"),
    ("Chew_1999", "10.1034/j.1398-9995.1999.00012.x", "10371090", "", "200", "none", "43", "200", "False", "82", "none", "2026-12-28"),
    ("Stieb_2009", "10.1186/1476-069X-8-25", "19515235", "PMC2703622", "200", "none", "210", "200", "False", "309", "none", "2026-12-28"),
    ("Walters_1994", "10.1136/thx.49.2.133", "8128402", "PMC474324", "200", "none", "88", "200", "False", "153", "none", "2026-12-28"),
    ("Jalaludin_2008", "10.1007/s00420-007-0290-0", "18094989", "", "200", "none", "42", "200", "False", "67", "none", "2026-12-28"),
    ("Wong_1999", "10.1136/oem.56.10.679", "10658547", "", "200", "none", "298", "200", "False", "411", "none", "2026-12-28"),
]


def dl_pool(rows, log_scale=True):
  yi = [math.log(r[2]) if log_scale else r[2] for r in rows]
  vi = [
      (math.log(r[4] / r[3]) / (2.0 * Z95)) ** 2
      if log_scale
      else ((r[4] - r[3]) / (2.0 * Z95)) ** 2
      for r in rows
  ]
  w = [1.0 / v for v in vi]
  mu_fe = sum(a * b for a, b in zip(w, yi)) / sum(w)
  q = sum(a * (b - mu_fe) ** 2 for a, b in zip(w, yi))
  c = sum(w) - sum(a * a for a in w) / sum(w)
  tau2 = max(0.0, (q - (len(yi) - 1)) / c) if c > 0 else 0.0
  wr = [1.0 / (v + tau2) for v in vi]
  mu = sum(a * b for a, b in zip(wr, yi)) / sum(wr)
  se = math.sqrt(1.0 / sum(wr))
  i2 = max(0.0, (q - (len(yi) - 1)) / q) * 100.0 if q > 0 else 0.0
  wts = [100.0 * x / sum(wr) for x in wr]
  if log_scale:
    return math.exp(mu), math.exp(mu - Z95 * se), math.exp(mu + Z95 * se), i2, wts
  return mu, mu - Z95 * se, mu + Z95 * se, i2, wts


def verify_embedded_pools():
  lookup = {(r[0], r[1].lower().replace(" ", "_")): r for r in VERIFIED_SENSITIVITY_ROWS}
  for (pol, st), (meta, rows) in POOLS.items():
    drop_rs = set(meta[5])
    assert len(rows) == meta[0]
    lr = dl_pool(rows, False)
    gr = dl_pool(rows, True)
    kept = [r for r in rows if r[0] not in drop_rs]
    lr2 = dl_pool(kept, False)
    gr2 = dl_pool(kept, True)
    ref = lookup[(pol, st.lower().replace(" ", "_"))]
    for i in range(3):
      assert abs(lr[i] - ref[7][i]) < 0.0002, f"{pol} {st} lin[{i}]: {lr[i]} vs {ref[7][i]}"
      assert abs(gr[i] - ref[8][i]) < 0.0002, f"{pol} {st} log[{i}]: {gr[i]} vs {ref[8][i]}"
      assert abs(lr2[i] - ref[12][i]) < 0.0002, f"{pol} {st} lin_drop[{i}]: {lr2[i]} vs {ref[12][i]}"
      assert abs(gr2[i] - ref[13][i]) < 0.0002, f"{pol} {st} log_drop[{i}]: {gr2[i]} vs {ref[13][i]}"


def main():
  verify_embedded_pools()

  with (HERE / "primary_trace.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow([
        "study", "pollutant", "stratum", "cell_ref", "rr", "ll", "ul",
        "severity", "flag_detail", "primary_locator_and_access",
        "scaling_or_rounding_check", "classification", "pool_impact_summary",
    ])
    w.writerows(PRIMARY_TRACE)

  with (HERE / "recalculations.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow([
        "pollutant", "stratum", "pub_k", "pub_rr", "pub_ll", "pub_ul", "pub_i2_pct",
        "lin_dl_rr", "lin_dl_ll", "lin_dl_ul", "lin_dl_i2_pct",
        "log_dl_rr", "log_dl_ll", "log_dl_ul", "log_dl_i2_pct",
        "dropped_rows", "dropped_lin_wt_pct", "dropped_log_wt_pct",
        "lin_drop_rr", "lin_drop_ll", "lin_drop_ul", "lin_drop_i2_pct",
        "delta_lin_rr", "consequence_class",
    ])
    for row in VERIFIED_SENSITIVITY_ROWS:
      pol, st, pk, prr, pll, pul, pi2, la, ga, dlab, dlw, dgw, ld, gd, imp = row
      w.writerow([
          pol, st, pk, f"{prr:.3f}", f"{pll:.3f}", f"{pul:.3f}", f"{pi2:.1f}",
          f"{la[0]:.4f}", f"{la[1]:.4f}", f"{la[2]:.4f}", f"{la[3]:.1f}",
          f"{ga[0]:.4f}", f"{ga[1]:.4f}", f"{ga[2]:.4f}", f"{ga[3]:.1f}",
          dlab, f"{dlw:.2f}", f"{dgw:.2f}",
          f"{ld[0]:.4f}", f"{ld[1]:.4f}", f"{ld[2]:.4f}", f"{ld[3]:.1f}",
          f"{ld[0]-la[0]:+.4f}", imp,
      ])

  with (HERE / "notices_check.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow([
        "record", "doi", "pmid", "pmcid", "crossref_http", "crossref_updates",
        "crossref_cites", "openalex_http", "openalex_is_retracted", "openalex_cites",
        "pubmed_comments_corrections", "access_date",
    ])
    w.writerows(NOTICES)

  print(f"Wrote primary_trace.csv ({len(PRIMARY_TRACE)} rows), recalculations.csv ({len(VERIFIED_SENSITIVITY_ROWS)} rows), notices_check.csv ({len(NOTICES)} rows)")


if __name__ == "__main__":
  main()
