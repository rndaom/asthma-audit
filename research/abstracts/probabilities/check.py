"""Screen explicit aggregate statistics in cached Europe PMC abstracts."""
import csv
import gzip
import html
import json
from distributions import tail
from pathlib import Path
import re
from collections import Counter

HERE = Path(__file__).resolve().parent
DIRECT = HERE.parents[2] / '.local' / 'direct'
NUM = r'[+−-]?(?:[0-9]{1,8}(?:\.[0-9]+)?|\.[0-9]+)'
END = r'(?![\w%]|\s*(?:,\d|[.·]\s*\d|[%×✕✖^⁻⋅．’]|\d|,\s+0\d|/\d|[xX]\s*0|center dot|\(\s*[-−]|\\ast|10\(-|mmHg\b|kU/L|[-−–]\s*\d|[xX*·]\s*10|[eE][+−-]?\d))'
P = r'\bp(?:[- ]?value)?\s*(?:was\s*)?(?P<op>[<>=≤≥])\s*(?P<p>' + NUM + ')' + END
PROB = re.compile(P, re.I)
R = r"(?:[rρ]|r[_ ]?s|(?:pearson|spearman)(?:['’]s)?\s+(?:r|rho|correlation(?: coefficient)?))"
CORR = re.compile(r'(?<![\w/.])(?<![ac]O )' + R + r'\s*=\s*(?P<r>' + NUM + ')' + END, re.I)
LABEL = (r'\b(?:prevalence|seroprevalence|proportion|sensitivity|specificity|'
         r'positive predictive value|negative predictive value|PPV|NPV|response rate)\b'
         r'\s*(?:(?:was|of|is|at|=|:)\s*)?')
INTERVAL = re.compile(
  r'(?:(?<![\w/.])(?<![ac]O )' + R + r'\s*=\s*(?P<r>' + NUM + r')|'+LABEL+r'(?P<pct>' + NUM + r')(?P<unit>\s*%)?)'
  r'[ ,;(\[]+95\s*%\s*(?:CI\b|confidence interval(?:\s*\[CI\])?)\s*[:=,(\[]*\s*'
  r'(?P<lo>' + NUM + r')\s*%?\s*(?:to|[-–—−,;])\s*(?P<hi>' + NUM + r')(?![\w]|\.\s*\d)', re.I)
TEST = re.compile(
  r'(?<!\w)(?P<test>t|f|(?:χ|chi|x)\s*(?:\^?2|²)|chi[- ]square[d]?)\s*'
  r'(?:[\[(]\s*(?P<df>\d{1,7})(?:\s*[,;]\s*(?P<df2>\d{1,7}))?\s*[\])]\s*=\s*(?P<stat>'+NUM+r')|'
  r'=\s*(?P<stat2>'+NUM+r')\s*[,;(]\s*d\.?f\.?\s*=?\s*(?P<dfalt>\d{1,7})\s*\)?)'
  r'\s*[,;:]?\s*'+P, re.I)
TAGS = re.compile(r'</?[a-zA-Z][^<>]{0,100}>')


def normalize(s):
  return ' '.join(html.unescape(TAGS.sub('', s or '')).split())


def number(s):
  return float(s.replace('−', '-'))


def probability_issue(op, p):
  if p < 0 or p > 1:
    return 'p_outside'
  if (op == '<' and p == 0) or (op == '>' and p == 1):
    return 'empty_tail'


def inspect(s, counts):
  for m in PROB.finditer(s):
    counts['p'] += 1
    issue = probability_issue(m['op'], number(m['p']))
    if issue:
      yield m, issue, '', '', '', '', m['op'], m['p'], '', ''
  for m in CORR.finditer(s) if '=' in s else ():
    counts['r'] += 1
    if abs(number(m['r'])) > 1:
      yield m, 'r_outside', m['r'], '', '', '', '', '', '', ''
  for m in INTERVAL.finditer(s) if '95' in s and '%' in s else ():
    is_r = m['r'] is not None
    prefix = 'r' if is_r else 'percent' if m['unit'] else 'fraction'
    if prefix == 'fraction' and (not 0 <= number(m['pct']) <= 1 or '%' in m.string[m.start('lo'):m.end()+1]):
      continue
    counts[prefix + '_ci'] += 1
    a, b = number(m['lo']), number(m['hi'])
    if min(a,b) < (-1 if is_r else 0) or max(a,b) > (100 if prefix == 'percent' else 1):
      yield m, prefix+'_ci_outside', m['r'] or m['pct'], '', '', '', '', '', m['lo'], m['hi']
  for m in TEST.finditer(s) if '=' in s else ():
    counts['df_pattern'] += 1
    yield from check_test(m, counts)


def run():
  counts = Counter()
  seen = set()
  pages = sorted(DIRECT.glob('*.json.gz'))
  assert len(pages) == int((DIRECT/'complete').read_text()) + 1
  with (HERE/'flags.csv').open('w', newline='') as out:
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['source','id','page','offset','check','value','test','df1','df2','op','reported_p','lower','upper'])
    for i, file in enumerate(pages):
      assert int(file.name.split('.')[0]) == i
      with gzip.open(file) as stream:
        records = json.load(stream)
      for rec in records:
        key = rec['source'], rec['id']
        if key in seen:
          continue
        seen.add(key)
        s = normalize(rec.get('abstractText'))
        if not s:
          continue
        counts['abstracts'] += 1
        if rec['source'] == 'PAT':
          counts['patent_abstracts_excluded'] += 1
          continue
        flagged = False
        for match, check, *fields in inspect(s, counts):
          writer.writerow([*key, i, match.start(), check, *fields])
          counts['flags_'+check] += 1
          flagged = True
        counts['records_flagged'] += int(flagged)
  counts.update(pages=len(pages), records=len(seen))
  (HERE/'summary.json').write_text(json.dumps(counts, sort_keys=True, indent=2)+'\n')


def half_unit(x):
  return 0.5 * 10**(-len(x.partition('.')[2]))


def check_test(m, counts):
  test = {'t':'t','f':'F'}.get(m['test'].lower(), 'chi2')
  df1 = int(m['df'] or m['dfalt'])
  df2 = int(m['df2'] or 0)
  stat = m['stat'] or m['stat2']
  x = number(stat)
  if (not df1 or df1 > 100000 or df2 > 100000 or (test == 'F') != bool(df2)
      or (x < 0 and test != 't')):
    counts['df_excluded'] += 1
    return
  op, p = m['op'], number(m['p'])
  if p < 0 or p > 1:
    counts['df_invalid_p'] += 1
    return
  counts['checked_'+test] += 1
  half = half_unit(stat)
  lo = tail(test, abs(x)+half, df1, df2)
  hi = tail(test, max(0.,abs(x)-half), df1, df2)
  if op == '=':
    tol = half_unit(m['p'])
    mismatch = p+tol < lo or p-tol > hi
  elif op in ('<','≤'):
    mismatch = lo > p
  else:
    mismatch = hi < p
  if mismatch:
    yield (m, 'df_mismatch', stat, test, df1, df2 or '', op, m['p'],
           format(lo, '.9g'), format(hi, '.9g'))


if __name__ == '__main__':
  run()
