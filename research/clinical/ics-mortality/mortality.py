"""Aggregate 2x2 sensitivity checks for PMID 38075428. Python 3.10 or later."""
import csv
from math import erfc, exp, log, sqrt
from pathlib import Path

# Cell order: outcome, total among ICS users, outcome, total among comparators.
rows = {
    "sen_print": (37, 568, 34, 720),
    "uk_copd": (338, 105249, 91, 43308),
    "kr_copd": (7, 45, 51, 540),
    "kr_asthma": (2, 55, 4, 52),
    "uk_high": (105, 101077, 49, 108441),
    "wang_print": (28, 98, 568, 1729),
    "dk_print": (70, 649, 544, 5618),
    "kr_hospital": (9, 101, 209, 5809),
    "sen_hospital": (37, 201, 34, 170),
    "kr_full": (10, 114, 227-10, 7341-114),
    "uk_low_mid": (375, 608972, 49, 108441),
    "uk_any": (105+375, 101077+608972, 49, 108441),
    "wang_combined_if_disjoint": (13+15, 310+289, 98-13-15, 1827-310-289),
    "wang_ics_only_flag": (13, 310, 98-13, 1827-310),
    "wang_combo_flag": (15, 289, 98-15, 1827-289),
    "chhiba_icu_print": (13, 106, 6, 108),
    "chhiba_icu_hospital": (13, 61, 6, 54),
    "chhiba_icu": (13, 106, 6, 114),
    "kr_respiratory": (34, 114, 900, 7227),
    "dk_icu_print": (69, 644, 545, 1824),
    "dk_icu": (69, 644, 614-69, 6267-644),
    "sen_icu": (74, 201, 53, 170),
    "wang_icu_print": (13, 19, 48, 96),
    "wang_icu_if_disjoint": (29+41, 83+104, 236-29-41, 565-83-104),
    "chhiba_admit": (61, 106, 54, 114),
    "sen_admit": (201, 568, 170, 720),
    "wang_admit_print": (187, 599, 224, 842),
    "wang_admit_if_disjoint": (83+104, 310+289, 565-83-104, 1827-310-289),
}

def pool(cells):
    # Mantel-Haenszel center for Cochran's Q. Inverse variance random effects.
    yi, vi = [], []
    top = bottom = 0
    for a, n, c, m in cells:
        b, d = n-a, m-c
        assert min(a,b,c,d) > 0
        top += a*d/(n+m)
        bottom += b*c/(n+m)
        yi.append(log(a*d/(b*c)))
        vi.append(1/a+1/b+1/c+1/d)
    center = log(top/bottom)
    q = sum((y-center)**2/v for y,v in zip(yi,vi))
    df = len(yi)-1
    s = sum(1/v for v in vi)
    tau = max(0, (q-df)/(s-sum(1/v**2 for v in vi)/s)) if df else 0
    w = [1/(v+tau) for v in vi]
    mu = sum(y*x for y,x in zip(yi,w))/sum(w)
    se = sqrt(1/sum(w))
    return [exp(mu),exp(mu-1.96*se),exp(mu+1.96*se),erfc(abs(mu/se)/sqrt(2)),
            q,100*max(0,1-df/q) if df and q else 0,tau]

copd = "sen_print uk_copd kr_copd"
asthma = "kr_asthma uk_high"
other = "wang_print dk_print kr_hospital"
all8 = " ".join([copd, asthma, other])
icu = "chhiba_icu_print kr_respiratory dk_icu_print sen_icu wang_icu_print"
admit = "chhiba_admit sen_admit wang_admit_print"
scenarios = {
    "M0 printed mortality": all8,
    "M1 printed COPD": copd,
    "M2 printed asthma": asthma,
    "M3 printed all patients": other,
    "M4 retain Korea overall only": all8.replace("kr_copd kr_asthma", ""),
    "M5 retain Korea strata only": all8.replace("kr_hospital", ""),
    "M6 omit UK only": all8.replace("uk_copd","").replace("uk_high",""),
    "M7 substitute low-medium dose only": all8.replace("uk_high","uk_low_mid"),
    "M8 combine UK doses only": all8.replace("uk_high","uk_any"),
    "M9 ICU-free death ambiguity omit Denmark": all8.replace("dk_print",""),
    "M10 Sen hospitalized denominator only": all8.replace("sen_print","sen_hospital"),
    "M11 Wang conditional reconstruction only": all8.replace("wang_print","wang_combined_if_disjoint"),
    "M12 asthma both UK doses": "kr_asthma uk_any",
    "M13 asthma positive series conditional": "kr_asthma wang_combined_if_disjoint",
    "M14 hospitalized cohorts": "sen_hospital kr_hospital",
    "M15 hospitalized cohorts and asthma series conditional": "sen_hospital kr_hospital wang_combined_if_disjoint",
    "M16 full Korea and asthma series conditional": "kr_full wang_combined_if_disjoint",
    "M17 nonoverlap including UK conditional": "sen_hospital uk_copd uk_any kr_hospital wang_combined_if_disjoint",
    "M18 COPD hospitalized cohorts": "sen_hospital kr_copd",
    "I0 printed ICU": icu,
    "I1 printed ICU omit Denmark": icu.replace("dk_icu_print",""),
    "I2 Denmark denominator only": icu.replace("dk_icu_print","dk_icu"),
    "I3 ICU hospitalized Denmark Sen": "dk_icu sen_icu",
    "I4 ICU hospitalized": "dk_icu sen_icu chhiba_icu_hospital",
    "I5 ICU hospitalized conditional": "dk_icu sen_icu chhiba_icu_hospital wang_icu_if_disjoint",
    "H0 printed admission": admit,
    "H1 omit Wang": "chhiba_admit sen_admit",
    "H2 admission conditional": admit.replace("wang_admit_print","wang_admit_if_disjoint"),
}
if __name__ == "__main__":
    printed = {
        "M0": (1.45, 1.10, 1.91, 21.74),
        "M1": (1.52, 1.24, 1.86, 0.22),
        "M2": (1.29, 0.28, 5.93, 3.22),
        "M3": (1.24, 0.75, 2.06, 7.63),
        "I0": (1.37, 0.43, 4.36, 113.25),
        "I1": (2.06, 1.23, 3.45, 7.97),
        "H0": (1.49, 1.16, 1.91, 4.12),
    }
    for name, ids in scenarios.items():
        code = name.split()[0]
        if code in printed:
            result = pool([rows[i] for i in ids.split()])
            assert tuple(round(result[i],2) for i in (0,1,2,4)) == printed[code], name
    base = Path(__file__).parent
    with (base/"cells.csv").open("w",newline="") as f:
        w = csv.writer(f)
        w.writerow(["row","a","n1","c","n0","crude_OR","lower","upper"])
        for name,cells in rows.items():
            w.writerow([name,*cells,*[round(x,6) for x in pool([cells])[:3]]])
    with (base/"sensitivity.csv").open("w",newline="") as f:
        w = csv.writer(f)
        w.writerow(["scenario","rows","k","OR","lower","upper","p","Q","I2_percent","tau2"])
        for name,ids in scenarios.items():
            subset = [rows[i] for i in ids.split()]
            w.writerow([name," ".join(ids.split()),len(subset),*[round(x,7) for x in pool(subset)]])
