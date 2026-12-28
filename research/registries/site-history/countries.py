"""Compare EudraCT national fields for the matched studies, including closed and transitioned filings."""
from european import repo, pairs, root, load, protocol, clean
import re
import csv

def countries(n,eu):
  for r in csv.DictReader(open(repo/'trials.csv')):
    if r['nct']==n and r['eudract']==eu:
      return [z.split(':',1) for z in r['country_status'].split('|')]
  # Secondary ID match for dermatitis trial from the EU registry's national links.
  assert n=='NCT04178967'
  return [('DE','Completed'),('BG','Completed'),('IT','Prematurely Ended')]

def field(s,pattern):
  m=re.search(pattern+r'\s*(\d{4}-\d\d-\d\d)',s,re.I)
  return m[1] if m else ''

def main():
  with open('countries.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('NCT EudraCT country search_status database_entry authority_decision ethics_decision protocol US_ID planned_global primary_endpoint primary_timeframe URL retrieval'.split())
    for n,eu,_ in sorted(pairs()):
      for c,status in countries(n,eu):
        p=load(eu,c)
        text=clean(p)
        dates=[field(text,k) for k in ('first entered in the EudraCT database:','Date of Competent Authority Decision','Date of Ethics Committee Opinion')]
        fields=[protocol(p,k) for k in ('A.4.1','A.5.2','F.4.2.2','E.5.1','E.5.1.1')]
        check='protocol' if fields[0] else 'no protocol extracted'
        print(n,eu,c,fields[0],fields[2],dates[0],check,flush=True)
        w.writerow([n,eu,c,status,*dates,*fields,root+eu+'/'+c,check])
        f.flush()
if __name__=='__main__':
  main()
