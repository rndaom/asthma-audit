"""SMART asthma mortality. Aggregate inputs and sources are listed in README.md."""

for group, deaths, rate, observed, mean_days in [
    ("Salmeterol", 13, 1.98, 12807, 176.4),
    ("Pooled", 16, 1.22, 25611, 175.0),
]:
    implied = 1000 * deaths / rate
    lower = 1000 * deaths / (rate + 0.005)
    upper = 1000 * deaths / (rate - 0.005)
    medication_years = observed * mean_days / 365
    print(group)
    print(f"  Implied years {implied:.1f}, rounding bounds {lower:.1f} to {upper:.1f}")
    print(f"  Approximate medication years {medication_years:.1f}")
    print(f"  Diagnostic ratio per 1000 medication years {1000 * deaths / medication_years:.2f}")
print(f"Crude difference per 10000 people {10000 * (13 / 13176 - 3 / 13179):.2f}")
