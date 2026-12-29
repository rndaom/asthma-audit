"""Conditional rank-sum bounds for Supplementary Table 1, comparison B."""
import argparse
from hashlib import sha256
from math import comb, erfc, sqrt
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
BOOK = 'dd70f439acdb7a15c3b7cf676d8ad205d20af032951c0168886b402f8c39e765'
ARTICLE = '9da0bfe0178a0e4b4b1b48eb9f290c7fdd02e86812512334bdec48ffc757923a'
GROUPS = (92, 9, 6)
EXACERBATIONS = (6, 7, 3)
ADMISSIONS = (1, 4, 3)


def normal(z):
    return erfc(z / sqrt(2))


def exacerbations(pool):
    n = GROUPS[0] + (GROUPS[1] if pool else 0)
    k = GROUPS[2]
    controls_high = EXACERBATIONS[0] + (EXACERBATIONS[1] if pool else 0)
    high = EXACERBATIONS[2]
    assert high * 2 == k
    total = n + k
    above = controls_high + high
    below = total - above
    mean = n * k / 2
    # Half the six-person group has zero events under the exact median assumption.
    zeros_min = GROUPS[0] // 2 + 1
    u_max = high * n + (k - high) * (n - controls_high) / 2
    u_min = high * (n - controls_high) + (k - high) * zeros_min / 2
    assert mean < u_min <= u_max
    sd = sqrt(n * k * below * above / (4 * (total - 1)))
    z = (u_max - mean) / sd
    p = normal(z)

    # Difference between four high ranks plus two zeros and the maximum
    # observed rank sum, at the largest possible zero midrank.
    zero_rank = (below + 1) / 2
    gap = 4 * (below + 1) - sum(range(total - 2, total + 1)) - zero_rank
    assert gap > 0
    count = sum(comb(above, j) * comb(below, k - j) for j in range(4, k + 1))
    ways = comb(total, k)
    upper = count / ways
    assert 1 - mean / u_min > upper  # Markov lower bound for the opposite tail
    assert min(upper, p) > 0.0001
    if not pool:
        assert p / 2 < 0.0001
        assert (count, ways, gap) == (504714, 1052618392, 24)
    print(f'F12, {n} controls, U {u_min:g} to {u_max:g}, SD >= {sd:.8f}')
    print(f'  Two-sided normal p floor {p:.10f}, exact upper tail floor {upper:.10f}')


def admissions():
    n, _, k = GROUPS
    a, _, b = ADMISSIONS
    total = n + k
    positive = a + b
    zeros = total - positive
    # All positive counts beat zeros. Allow the least favorable ordering
    # of positives and the largest variance (no ties among positives).
    u_min = b * (n - a) + (k - b) * (n - a) / 2
    center = (total + 1) / 2
    ss = zeros * ((zeros + 1) / 2 - center) ** 2
    ss += sum((rank - center) ** 2 for rank in range(zeros + 1, total + 1))
    sd_max = sqrt(n * k * ss / (total * (total - 1)))
    p_max = normal((u_min - n * k / 2 - 0.5) / sd_max)
    assert (positive, b) == (4, 3)
    upper = (comb(zeros, k - b) + comb(zeros, k - positive)) / comb(total, k)
    assert p_max < 0.0001 < upper
    print(f'F14, normal p ceiling with continuity correction {p_max:.10g}, exact upper tail floor {upper:.10f}')


def workbook(path):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == BOOK
    sys.path.insert(0, str(HERE.parent))
    from static_cells import legacy
    s = legacy(raw)[1]
    assert 'BT/Bio- and those in the BT+ (B)' in s[1, 1]
    assert [s[2, c] for c in (2, 3, 4, 6)] == [
        'Bio/BT- (n = 92)', 'Bio+ (n = 9)', 'BT+ (n = 6)', '(B) p values']
    assert [s[12, c] for c in (2, 3, 4)] == ['0 (0–0)', '4 (1–6)', '1 (0–7)']
    assert s[12, 6] == s[14, 6] == '<0.0001'
    assert 'median (range)' in s[22, 1]
    for row, counts in [(13, EXACERBATIONS), (15, ADMISSIONS)]:
        assert tuple(int(s[row, c].split()[0]) for c in (2, 3, 4)) == counts
    assert 'Exacerbations ≥2/yr' == s[13, 1] and '≥1/yr' in s[15, 1]
    print('Verified S1 labels, counts, medians and cutoffs')


def article(path):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == ARTICLE
    root = ET.fromstring(raw)
    assert root.findtext('./front/article-meta/article-id[@pub-id-type="pmcid-ver"]') == 'PMC9066086.1'
    text = ' '.join(''.join(p.itertext()) for p in root.findall('./body/sec/sec/p')
                    if p.find('.//table-wrap') is None)
    assert 'exacerbations and admissions within 1 year prior to evaluation' in text
    assert 'Wilcoxon rank-sum test' in text and 'median (interquartile range)' in text
    table = root.find('.//table-wrap[@id="T1"]')
    assert 'median (range)' in ''.join(table.find('table-wrap-foot').itertext())
    print('Verified article version, recall period, rank-sum test and spread labels')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', type=Path)
    parser.add_argument('--article', type=Path)
    if not __debug__:
        parser.error('Enable assertions')
    args = parser.parse_args()
    exacerbations(False)
    exacerbations(True)
    admissions()
    if args.workbook:
        workbook(args.workbook)
    if args.article:
        article(args.article)
