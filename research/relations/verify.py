"""Check the link orientation, control set and totals against the saved tables."""
from pathlib import Path
from collections import Counter
import csv
import json

HERE = Path(__file__).resolve().parent


def table(name):
  with (HERE / (name + '.csv')).open() as f:
    return list(csv.DictReader(f))


snapshot = json.loads((HERE / 'snapshot.json').read_text())
all_pairs = table('actions') + table('versions')
assert Counter(row['event'] for row in all_pairs) == snapshot['pairs']
assert len(set((r['event'],r['target'],r['linked_record']) for r in all_pairs)) == len(all_pairs)
assert len(table('withdrawn_updates')) == snapshot['withdrawal_updates']
assert len(table('unresolved')) == snapshot['missing_link_id']
assert sum(int(r['pairs']) for r in table('summary')) == len(table('actions'))
expected = {
  'MED:30688986': 'retraction_republication=MED:33464281',
  'MED:32065213': 'concern=MED:39501750',
  'MED:24988374': 'concern=MED:33258681',
  'MED:23251336': 'concern=MED:39423182',
  'MED:33550651': ''
}
assert {r['record']:r['action_links'] for r in table('watch') if r['original_flag']=='0'} == expected
for target, link in expected.items():
  if link:
    assert any(row['target']==target and 'target' in row['cached_link_from']
               and row['event']+'='+row['linked_record']==link for row in all_pairs)
assert not any(row['record']=='MED:33550651' for row in table('unresolved'))
assert sum(int(r['count']) for r in table('types') if r['event']!='excluded') == (
  len(table('unresolved')) + sum(len(r['cached_link_from'].split('|')) for r in all_pairs))
print('Verified five controls, unique pairs and reference totals.')
