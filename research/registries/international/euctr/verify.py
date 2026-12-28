from screen import *
from priority import targets

r=read('trials')
a=read('article45')
p=read('papers')
assert len(r)==len(set(x['eudract'] for x in r))==1247
assert len(a)==len(set(x['document'] for x in a))==767
assert len(read('priority'))==len(targets())==14
assert len([x for x in r if x['eu_results']=='True'])==935
for path in glob.glob('*.csv'):
  data=list(csv.reader(open(path)))
  assert all(len(row)==len(data[0]) for row in data)
  print(path,len(data)-1)
print('publication links',len(set(x['PMID'] for x in p)),len(set(x['eudract'] for x in p if x['eudract'])))
print('unmatched links',len(set(x['eudract'] for x in p if x['eudract'] and not x['US_match'])))
print('matches by category',collections.Counter(x['link_basis'] for x in r))
print('dispositions',collections.Counter(x['disposition'] for x in r))
print('legacy',len(set(x['title_group'] for x in a)),sum(bool(x['summary_link']) for x in a))
resolved=read('reconciled')
assert {x['eudract'] for x in resolved}=={x['eudract'] for x in r}
assert sum(not x['US_candidate'] and not x['separate_external_CT_ids'] for x in resolved)==501
assert sum(x['disposition']=='outside keyword results' for x in read('secondary-ids'))==17
