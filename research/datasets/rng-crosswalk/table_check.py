"""Check the printed aggregate statistics in PMC11937007, Tables 1, 2 and 4."""
from math import erfc, exp, sqrt

# Printed log-odds coefficients and SEs, exposure versus low.
for label, beta, se, p in [
    ("Asthma moderate", .62, .14, ".002"),
    ("Asthma high", .88, .16, "<.001"),
    ("COPD moderate", .74, .17, ".001"),
    ("COPD high", 1.16, .22, "<.001"),
    ("Bronchitis moderate", .65, .15, ".004"),
    ("Bronchitis high", .95, .18, "<.001"),
]:
    # Two-sided normal Wald reference only. Allow half a last digit either side.
    wald = erfc(beta / se / sqrt(2))
    pmax = erfc((beta - .005) / (se + .005) / sqrt(2))
    max_upper = exp(beta + .005 + 1.96 * (se + .005))
    print(f"{label}: printed {p}, Wald {wald:.8g}, max {pmax:.8g}, max upper CI {max_upper:.5f}")

# Moderate bronchitis in the same table provides a separate internal check.
print("Moderate bronchitis odds ratio, printed 1.75, implied range:", exp(.645), exp(.655))

age_exposure = [2.80, 2.60, 2.30, 2.60, 2.40, 2.10]
print("Minimum FEV1 gap, same observations and scale:", round(2.90 - .005 - max(age_exposure) - .005, 3))

# Low, moderate and high exposure counts from Table 1. Bound each column
# separately by the highest Table 4 mean for that exposure.
weights = [338, 611, 351]
for group, matrix in [
    ("age", [age_exposure[:3], age_exposure[3:]]),
    ("smoking", [[2.55, 2.38, 2.08], [2.62, 2.42, 2.12], [2.65, 2.50, 2.18]]),
]:
    bound = sum(n * (max(column) + .005) for n, column in zip(weights, zip(*matrix))) / sum(weights)
    print(f"{group} upper mean FEV1: {bound:.6f} L, minimum gap: {2.895 - bound:.6f} L")
