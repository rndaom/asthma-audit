"""Recheck the archived counts and specific printed cells in DOI 10.12932/AP0475."""
import math
import json
from datetime import date
from scan import HERE, partitions, csv

def chi_square(yes, no):
  assert len(yes)==len(no)==3
  totals=[a+b for a,b in zip(yes,no)]
  p=sum(yes)/sum(totals)
  x=sum((a-n*p)**2/(n*p*(1-p)) for a,n in zip(yes,totals))
  return x, math.exp(-x/2)  # Survival function for two degrees of freedom

def article():
  sizes=[366,213,41]
  assert sum(sizes)==620 and sum([360,213,41])==614
  try:
    date(2006,11,31)
  except ValueError:
    pass
  else:
    raise AssertionError
  for label,a,b in [
      ('Location',[129,67,14],[237,146,27]),
      ('Gender',[137,81,14],[229,132,27]),
      ('Phenotype',[167,140,33],[199,73,8])]:
    assert [x+y for x,y in zip(a,b)]==sizes
    x,p=chi_square(a,b)
    print(label,x,p)
    if label=='Location':
      assert round(p,6)==0.648829
    elif label=='Gender':
      assert round(p,3)==.895
    else:
      assert p<.001
  assert 620-340==199+73+8==103+177==280
  assert round(100*280/620,1)==45.2 and 320+340!=620
  assert 150+162+33==345 and 315-150-33==132
  assert round(100*132/213,1)==62.0 and round(100*162/213,1)==76.1
  assert 6+5+0==11 and round(100*11/620,1)==1.8 and round(100*10/620,1)==1.6

def tests():
  def parts(s):
    return [(label,t,p) for label,t,p,c in partitions(s)]
  assert parts('A total of 1,020 participants (500 cases and 520 controls).')==[('case_control',1020,[500,520])]
  assert parts('32 patients were randomized to A (n=14) or placebo (n=17).')==[('allocation_n',32,[14,17])]
  assert parts('32 patients were randomized to A (n=14%) or placebo (n=17%).')==[]
  assert parts('32 patients (14 women, 17 men).')==[('sex',32,[14,17])]
  assert parts('100 controls and 30 cases and 40 controls.')==[]
  assert parts('32 patients had symptoms A (n=14) and B (n=17).')==[]
  counts=json.loads((HERE/'counts.json').read_text())['totals']
  with (HERE/'checks.csv').open() as f:
    rows=list(csv.DictReader(f))
  with (HERE/'unequal.csv').open() as f:
    reviewed=list(csv.DictReader(f))
  assert len(rows)==counts['sets']
  assert len(reviewed)==counts['unequal_sets']
  assert len({r['record'] for r in reviewed})==counts['records_with_unequal_sets']
  for r in rows:
    total=sum(map(int,r['parts'].split('|')))
    assert total==int(r['sum_parts'])==int(r['total'])+int(r['difference'])
  assert all(r.pop('review') for r in reviewed)
  assert reviewed==[r for r in rows if int(r['difference'])]

if __name__=='__main__':
  tests()
  article()
