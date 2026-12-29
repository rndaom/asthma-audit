"""Recalculate aggregate diagnostic comparisons for DOI 10.1186/cc10140."""
from math import comb, erfc, sqrt


def product_interval(x, y, margin):
    def odds(v):
        return v / (100 - v)
    return tuple(odds(x + d) * odds(y + d) for d in (-margin, margin))


def pearson(a, b, c, d):
    n = a + b + c + d
    denominator = (a + b) * (a + c) * (c + d) * (b + d)
    return erfc(abs(a * d - b * c) * sqrt(n / (2 * denominator)))


def main():
    # Abstract Results and Table 4, NT-proBNP at 1,000 pg/mL.
    for margin in (0.5, 1.0):
        a, b = product_interval(92, 89, margin)
        c, d = product_interval(90, 86, margin)
        assert a > d
        print(f"±{margin} pp  sensitivity/specificity [{a:.2f}, {b:.2f}]"
              f"  predictive values [{c:.2f}, {d:.2f}]")

    # Use inclusive ties to give each percentage its widest rounding window.
    hf, pulmonary = 129, 89
    possible = [(tp, tn) for tp in range(hf + 1) for tn in range(pulmonary + 1)
                if abs(200 * tp - 2 * 92 * hf) <= hf
                and abs(200 * tn - 2 * 89 * pulmonary) <= pulmonary]
    assert possible == [(119, 79)]
    tp, tn = possible[0]
    print(f"NT-proBNP TP {tp} TN {tn}  PPV {100*tp/(tp+pulmonary-tn):.2f}%"
          f"  NPV {100*tn/(tn+hf-tp):.2f}%")

    # Corrected Table 2 and Results paragraph on false positives.
    k = 11
    between = k * pulmonary / (pulmonary - k) * (1563.5 - 598.25)**2
    minimum_ss = (k - 1) * 651.25**2 + between
    assert minimum_ss > pulmonary * 361.85**2
    print(f"NT-proBNP minimum SD  sample {sqrt(minimum_ss/(pulmonary-1)):.2f}"
          f"  population {sqrt(minimum_ss/pulmonary):.2f}")

    # Ultrasound alone compared with the combination in Table 4, note c.
    fp = 5
    print(f"Ultrasound specificity {100*(pulmonary-fp)/pulmonary:.2f}%"
          f"  LR+ {pulmonary/fp:.1f}")
    print(f"Specificity P  paired exact {2/2**fp:.5f}"
          f"  McNemar {erfc(sqrt(fp/2)):.5f}"
          f"  independent Pearson {pearson(pulmonary-fp, fp, pulmonary, 0):.5f}")

    for label, counts in (
        ("Asthma/COPD medications", (78, 11, 13, 116)),
        ("Previous asthma/COPD", (70, 19, 27, 102)),
        ("Endotracheal intubation", (3, 86, 10, 119)),
        ("Murmur", (8, 81, 29, 100)),
    ):
        assert sum(counts[:2]) == pulmonary and sum(counts[2:]) == hf
        print(f"{label}  Pearson P {pearson(*counts):.6g}")

    # Central Student t probability at even df via the finite beta series.
    df = pulmonary + hf - 2
    for label, x, sx, y, sy in (
        ("Pulse", 115.7, 14.1, 106.3, 12.8),
        ("Oxygen saturation", 75.7, 10.1, 67.9, 12.8),
    ):
        variance = ((pulmonary - 1)*sx**2 + (hf - 1)*sy**2) / df
        t = (x - y) / sqrt(variance * (1/pulmonary + 1/hf))
        w = t / sqrt(t*t + df)
        central = w * sum(comb(2*j, j)*((1-w*w)/4)**j for j in range(df//2))
        print(f"{label}  pooled t({df}) {t:.4f}  two-sided P {1-central:.6g}")


if __name__ == "__main__":
    main()
