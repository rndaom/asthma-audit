"""Check denominator alternatives in selected manuscript tables."""
from fractions import Fraction
from math import comb


def matches(count, total, printed, digits):
    return abs(100 * Fraction(count, total) - Fraction(str(printed))) <= Fraction(1, 2 * 10 ** digits)


def matching_totals(counts, percentages, cap, digits):
    return [n for n in range(max(counts), cap + 1)
            if all(matches(c, n, p, digits) for c, p in zip(counts, percentages, strict=True))]


def nebulizer():
    # PMC5117360, Table 1. The group sizes in the heading are upper bounds.
    n = 115
    possible = []
    for positive in range(n + 1):
        if not matches(positive, n, 94.8, 1):
            continue
        for size in range(n - 95, 55 + 1):
            # The first group reports 100%. Even one negative response
            # would move this below 99% for any feasible group size.
            if matches(positive - size, n - size, 92.2, 1):
                possible.append((size, positive - size, n - positive))
    assert len(possible) == 1
    users, other_users, other_nonusers = possible[0]
    # Condition on both margins and count nonusers in the first group.
    weights = [comb(users, k) * comb(n - users, other_nonusers - k)
               for k in range(other_nonusers + 1)]
    total = comb(n, other_nonusers)
    assert sum(weights) == total
    print(f'Nebulizer use: {users}/{users} and {other_users}/{n - users}')
    print(f'One-sided Fisher: {weights[0] / total:.6f}')
    print(f'Two-sided Fisher: {sum(w for w in weights if w <= weights[0]) / total:.6f}')


if __name__ == '__main__':
    # PMC6943943, Table 3. Check all control categories together.
    scores = (325, 132, 83)
    observed = matching_totals(scores, (60.2, 24.4, 15.4), 543, 1)
    print(f'Control score count sum: {sum(scores)}, compatible totals: {observed}')
    # PMC5860938, Table 1. Test the explicit arm counts and combined N.
    counts, arms, printed = (6, 5, 3), (28, 22, 20), (9, 7, 4)
    for c, n, pct in zip(counts, arms, printed, strict=True):
        assert matches(c, sum(arms), pct, 0) and not matches(c, n, pct, 0)
        print(f'Multiple gestation: {c}/{n} = {100*c/n:.2f}%, {c}/{sum(arms)} = {100*c/sum(arms):.2f}%')
    nebulizer()
