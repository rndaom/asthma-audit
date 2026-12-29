"""Check the asthma counts and two illustrative conditional odds ratios."""
from math import exp, sqrt


def interval(odds, se):
    return tuple(odds * exp(z * se) for z in (0, -1.96, 1.96))


def conditional(sets, exposed_cases):
    # Index m counts members with prior asthma in a set of five.
    assert len(sets) == len(exposed_cases) == 6
    assert exposed_cases[0] == 0 and exposed_cases[5] == sets[5]
    assert all(0 <= k <= n for k, n in zip(exposed_cases, sets))
    assert sum(sets) == 3087 and sum(exposed_cases) == 116
    assert sum(m * n for m, n in enumerate(sets)) - sum(exposed_cases) == 252

    def moments(beta):
        t = exp(beta)
        probabilities = [m * t / (5 - m + m * t) for m in range(6)]
        score = sum(k - n * p for k, n, p in zip(exposed_cases, sets, probabilities))
        information = sum(n * p * (1 - p) for n, p in zip(sets, probabilities))
        return score, information

    low, high = -8.0, 8.0
    assert moments(low)[0] > 0 > moments(high)[0]
    for _ in range(64):
        beta = (low + high) / 2
        if moments(beta)[0] > 0:
            low = beta
        else:
            high = beta
    score, information = moments(beta)
    assert abs(score) < 1e-10 and information > 0
    return interval(exp(beta), 1 / sqrt(information))


def main():
    assert 3697 - 96 - 15 - 6 == 3580
    assert 219649 - 114 - 20 == 219515
    assert 3087 * 4 == 12348 and 3087 + 12348 == 15435
    for stage, group, n, k, pct in [
        ("Before", "Vasospastic", 3580, 133, 3.7),
        ("Before", "Control", 219515, 3939, 1.8),
        ("After", "Vasospastic", 3087, 116, 3.8),
        ("After", "Control", 12348, 252, 2.0),
    ]:
        assert round(100 * k / n, 1) == pct
        print(stage, group, k, n - k, n, f"{100*k/n:.1f}%")

    a, b, c, d = 116, 3087 - 116, 252, 12348 - 252
    marginal = a * d / (b * c)
    assert round(marginal, 6) == 1.874116
    print(f"Marginal odds ratio {marginal:.6f}")
    examples = [
        ("A", (2747, 315, 22, 3, 0, 0), (0, 102, 12, 2, 0, 0)),
        ("B", (2742, 332, 3, 10, 0, 0), (0, 106, 2, 8, 0, 0)),
    ]
    for label, counts, cases in examples:
        result = conditional(counts, cases)
        assert tuple(round(x, 2) for x in result) == (1.90, 1.52, 2.38)
        print("Hypothetical", label, *(f"{x:.6f}" for x in result))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
