"""Audit the displayed precision and Z thresholds in PMC9378510, Table II."""
import argparse
import csv
from fractions import Fraction
import hashlib
import io
import math
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
SOURCE = '603ae11b1a621d198ed47110a0de48a10113a89c2a2a8804bd4c1ea6a7c46259'
# XML row, analysis, term, coefficient, standard error, Z, probability threshold.
ROWS = [
    (5, 'clinical', 'Pre-ESS MLM', '0.07', '0.03', '2.46', '<.05'),
    (6, 'clinical', 'Asthma', '1.80', '0.60', '3.15', '<.01'),
    (8, 'biomarker', 'Log (ECP)', '0.72', '0.23', '3.10', '<.01'),
    (9, 'biomarker', 'Log (anti-dsDNA IgG)', '0.44', '0.27', '1.63', '<.05'),
    (10, 'biomarker', 'Log (IL-5)', '0.17', '0.19', '0.93', '<.05'),
    (12, 'combined', 'Pre-ESS MLM', '0.08', '0.03', '2.29', '<.05'),
    (13, 'combined', 'Asthma', '2.36', '0.74', '3.20', '<.05'),
    (14, 'combined', 'Log (ECP)', '0.44', '0.27', '1.60', '<.05'),
    (15, 'combined', 'Log (anti-dsDNA IgG)', '0.59', '0.33', '1.80', '<.05'),
    (16, 'combined', 'Log (IL-5)', '0.54', '0.25', '2.16', '<.05'),
]


def check_xml(path):
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != SOURCE:
        raise ValueError("Different source bytes. Check this version separately.")
    root = ET.fromstring(payload)
    table = root.find('.//table-wrap[@id="T2"]')
    cells = [[' '.join(''.join(c.itertext()).split()) for c in tr] for tr in table.iter('tr')]
    for row, _, *values in ROWS:
        if values != cells[row-1][:5]:
            raise ValueError(f"Mismatch with Table II at XML row {row}")


def rounded(s):
    half = Fraction(1, 2 * 10**len(s.split('.')[1]))
    return Fraction(s)-half, Fraction(s)+half


def probability(z):
    return math.erfc(float(z) / math.sqrt(2))


def compatibility(low, high, threshold):
    if low >= threshold:
        return 'incompatible'
    if high < threshold:
        return 'compatible'
    return 'rounding_dependent'


def analyze():
    buf = io.StringIO(newline='')
    table = csv.writer(buf, lineterminator='\n')
    table.writerow('xml_row analysis term coefficient se z p_printed ratio ratio_min ratio_max z_possible '
                   'two_sided_p p_min p_max two_sided_threshold one_sided_threshold'.split())
    for row, analysis, term, b, se, z, printed in ROWS:
        # All ten reported coefficients and all standard errors remain positive after rounding.
        b0, b1 = rounded(b)
        s0, s1 = rounded(se)
        z0, z1 = rounded(z)
        if min(b0, s0, z0) <= 0 or not printed.startswith('<'):
            raise ValueError("Unexpected inputs")
        low, high = b0/s1, b1/s0
        possible = max(z0, low) <= min(z1, high)
        p_low, p_high = probability(z1), probability(z0)
        alpha = float(printed[1:])
        table.writerow([row, analysis, term, b, se, z, printed,
                        *(f'{float(x):.7f}' for x in (Fraction(b)/Fraction(se), low, high)),
                        'yes' if possible else 'no',
                        *(f'{x:.7f}' for x in (probability(z), p_low, p_high)),
                        compatibility(p_low, p_high, alpha),
                        compatibility(p_low/2, p_high/2, alpha)])
    return buf.getvalue().encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--xml', type=Path, help='Check the exact archived XML when available')
    parser.add_argument('--write', action='store_true', help='Regenerate table-ii.csv')
    args = parser.parse_args()
    if args.xml:
        check_xml(args.xml)
    data = analyze()
    path = HERE / 'table-ii.csv'
    if args.write:
        path.write_bytes(data)
    elif data != path.read_bytes():
        raise ValueError("Recomputed table differs from the saved result")
    print('Verified', len(ROWS), 'Table II terms')
