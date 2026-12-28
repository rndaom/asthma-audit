"""Map abstract-level reading to each unequal set in this snapshot."""
from scan import HERE, csv, Counter

groups = {
    'unresolved_groups': '11263346 21821338',
    'abstract_resolved_by_article': '27001656',
    'resolved_by_registry': '26632627',
    'demographic_gap': '39998780 27729160 21679103 19484671 15631964 12125503 11926041 12174698 1380784 3453724',
    'missing_information_stated': '11951157',
    'different_stage_or_subset': '''42733757 41895345 41802606 41678191 41520676 41073307 40824573
    39412952 39408035 38570145 37255277 37003278 36225264 36176639 35123357 34886880
    32918892 32916135 32592022 32562877 31522849 31232684 29792288 29755346 29410479 28903864
    27809421 26118755 25736990 24936108 21324520 19824054 18297195 11759189 10632281 10220073 9041974 8810605 8087328''',
    'mixed_stages_or_studies': '19910033 36963417 33010810 32066536 20377320 33503610',
    'partial_arm_capture': '39877791 38464561 27574788',
    'other_cohort_or_wrong_total': '''33445828 20420722 12494803 37703081 37085538 36883511 27686544 27499820 26840703 20737113
    19210143 17012630 15772681 12357478 12510415 11929424 11961426 11871364 11549530 11307758 11307756 11243947
    10452763 9648961 7809495''',
}
def review():
  labels={pid:label for label,ids in groups.items() for pid in ids.split()}
  assert len(labels)==sum(len(ids.split()) for ids in groups.values())
  with (HERE/'checks.csv').open() as f:
    rows=[r for r in csv.DictReader(f) if int(r['difference'])]
  for row in rows:
    row['review']=labels.get(row['record'].split(':')[1],'')
    if not row['review']:
      print(row['record'], row['total'],row['parts'])
  assert set(labels)=={r["record"].split(":")[1] for r in rows}
  assert all(r['review'] for r in rows)
  with (HERE/'unequal.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
  print(Counter(r['review'] for r in rows))
  print(Counter({r['record']:r['review'] for r in rows}.values()))
  print(Counter((r['asthma_title'],r['trial']) for r in rows))
if __name__=='__main__':
  review()
