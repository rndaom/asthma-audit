"""Recalculate the 14 antibody cells in Table 2 of PMC9293125."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.request import urlopen
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
XML = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC9293125.1/PMC9293125.1.xml'
RESULTS = ('https://clinicaltrials.gov/api/v2/studies/NCT01691859'
           '?fields=NCTId,ResultsFirstPostDateStruct,LastUpdatePostDateStruct,OutcomeMeasuresModule')
# Trial, arm, header N, printed cell, comparator positive count and tested denominator.
CELLS = [
    ('COSMOS', '100 mg', 651, '31 (5)', None, None),
    ('COLUMBA', '100 mg', 347, '1/346 (8)', 27, 346),
    ('COSMEX', '100 mg', 339, '6/335 (2)', None, None),
    ('MIRRA', '300 mg', 68, '0', None, None),
    ('MIRRA', 'placebo', 68, '0', None, None),
    ('200622', '300 mg', 54, '1 (<1)', 1, 53),
    ('200622', 'placebo', 54, '0', None, None),
    ('SYNAPSE', '100 mg', 206, '6 (3)', 6, 196),
    ('SYNAPSE', 'placebo', 201, '3 (<1)', 4, 187),
    ('METREX', '100 mg', 233, '14/395 (4)', 14, 395),
    ('METREX', 'placebo', 229, '2/395 (2)', 2, 395),
    ('METREO', '100 mg', 223, '13/220 (6)', 13, 220),
    ('METREO', '300 mg', 225, '4/220 (2)', 4, 220),
    ('METREO', 'placebo', 226, '3/217 (1)', 3, 217),
]


def verify(raw, registry):
    with (HERE.parents[1] / 'fulltext/direct/files.csv').open() as source:
        digest, = [r['sha256'] for r in csv.DictReader(source) if r['pmcid'] == 'PMC9293125']
    if sha256(raw).hexdigest() != digest or b'<!ENTITY' in raw:
        raise ValueError('Review XML differs from the screened version')
    rows = ET.fromstring(raw).findall('.//table-wrap')[1].findall('.//tr')
    headers, data = [[' '.join(''.join(cell.itertext()).split()) for cell in rows[i]]
                     for i in (1, 11)]
    if len(headers) != 14 or len(data) != 15 or 'Immunogenicity' not in data[0]:
        raise ValueError('Table 2 layout changed')
    for i, (_, arm, n, cell, _, _) in enumerate(CELLS):
        if (cell != data[i+1] or f'N = {n})' not in headers[i]
                or arm not in headers[i].lower()):
            raise ValueError(f'Column {i+2} differs from transcription')
    if registry['protocolSection']['identificationModule']['nctId'] != 'NCT01691859':
        raise ValueError('Unexpected trial')
    outcome = registry['resultsSection']['outcomeMeasuresModule']['outcomeMeasures'][12]
    for group, label, count, total in zip(outcome['classes'], ['ADA', 'NAb'], [27, 0],
                                          [346, 27], strict=True):
        if (label not in group['title'] or int(group['denoms'][0]['counts'][0]['value']) != total
                or int(group['categories'][0]['measurements'][0]['value']) != count):
            raise ValueError('Check outcome 13 against the current record')


def checks():
    for col, (trial, arm, n, cell, pos, tested) in enumerate(CELLS, 2):
        count, denom, pct = re.fullmatch(r'(\d+)(?:/(\d+))?(?: \((<?\d+)\))?', cell).groups()
        base = int(denom or n)
        value = Fraction(100 * int(count), base)
        if pct is None:
            status = 'no percentage'
        elif pct == '<1':
            status = 'compatible' if value < 1 else 'conflict'
        else:
            status = 'compatible' if int(value + Fraction(1, 2)) == int(pct) else 'conflict'
        yield [col, trial, arm, n, cell, 'printed' if denom else 'header bound', base,
               f'{float(value):.3f}' if pct else '', status, int(base > n), pos, tested,
               f'{100 * pos / tested:.3f}' if tested else '']


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--online', action='store_true', help='check review XML and registry counts')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.online:
        with urlopen(XML, timeout=30) as source:
            raw = source.read(12_000_001)
        with urlopen(RESULTS, timeout=30) as source:
            verify(raw, json.load(source))
    with args.out.open('w', newline='') as output:
        writer = csv.writer(output, lineterminator='\n')
        writer.writerow('column trial arm header_n printed denominator_basis denominator '
                        'percent_or_minimum arithmetic exceeds_header comparator_count '
                        'comparator_tested comparator_percent'.split())
        writer.writerows(checks())
