"""Enumerate partitions of nine rows of the Fig. 6B workbook into three nonempty bins."""
from itertools import product
import statistics as st
rows = {11:(8,15),12:(9,20),13:(16,20),15:(22,23),16:(23,25),18:(18,24),19:(7,9),20:(8,9),22:(9,19)}
target = [(424-y)*100/193 for y in (244,269,333)]
for method in ('mean','pooled'):
 def estimate(group):
  a,b=zip(*(rows[r] for r in group))
  if method=='mean':
   return st.mean(100*x/y for x,y in zip(a,b))
  return 100*sum(a)/sum(b)
 fits=[]
 for assignment in product(range(3),repeat=9):
  if len(set(assignment)) != 3: continue
  groups=[[r for r,g in zip(rows,assignment) if g==j] for j in range(3)]
  preds=[estimate(group) for group in groups]
  err=max(abs(x-y) for x,y in zip(preds,target))
  fits.append((err,groups,preds))
 print(method, len(fits),target, min(fits))
 print("Best fit preserving the MH/WT labels", min(item for item in fits if all(max(g)<=13 or min(g)>=15 for g in item[1])))
