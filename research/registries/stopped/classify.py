"""Reapply manual stop-reason coding to the frozen source."""
from pathlib import Path
import csv, hashlib, collections, sys

source = Path(sys.argv[1] if len(sys.argv)>1 else '../../../data/stopped-studies.csv')
assert hashlib.sha256(source.read_bytes()).hexdigest() == '5fc8d6b42b64ac6f92993bc6b8bf727ea92c2eb480025f286e4542393a271354'
with source.open(encoding='utf-8-sig',newline='') as f:
  rows = list(csv.DictReader(f))

# One-based data rows. Blank reasons are separate from nonspecific reasons.
groups = {
  'enrollment': [2,5,19,21,25,28,34,49,53,55,73,75,77,84,85,86,92,95,99,104,113,114,121,127,130,131,132,136,143,149,158,168,172,177,185,186,195,203,206,208,215,217,225,229,233,241,248,250,258,262,266,269,270,272,274,288,291,294,296,299,300,301,304,305,311,317,320,321,325,326,327,328,329,336,339,343,347,353,354,356,371,373,374,390,391,394,398,399,400,406,407,410,411,426,428,434,437,439,445,446,447,453,457],
  'funding': [12,24,41,50,62,91,101,120,128,129,160,171,182,198,200,218,237,249,256,278,280,285,302,303,319,338,369,370,375,381,387,403,409,422,432,442,444,450,458,459,460],
  'pandemic': [1,30,36,59,61,71,80,81,97,124,134,137,145,147,183,197,205,212,245,283,298,314,333,344,361,383],
  'staff_or_site': [14,40,43,52,56,105,107,118,122,139,141,142,152,166,178,210,221,223,224,257,265,289,315,341,348,355,360,363,388,427,448,449],
  'technical_supply_feasibility': [13,16,32,42,68,100,106,111,176,180,193,216,244,263,264,284,312,313,345,349,367,379,405,424,443],
  'design_or_replacement': [4,8,17,63,103,135,154,174,190,228,243,253,267,292,350,418,421,431,461],
  'program_or_business': [18,60,69,72,82,83,89,93,96,108,155,159,161,167,181,184,191,209,222,286,372,376,385,389,392,435,454],
  'sponsor_unspecified': [46,57,87,125,148,169,170,175,192,220,226,232,246,259,271,273,323,324,332,334,351,366,378,382,393,412,419,451],
  'governance_or_regulatory': [20,44,67,70,79,110,156,199,204,227,268,277,279,308],
  'not_trial_or_scope_unclear': [230,309,335,368],
  'no_start_or_no_dose_unspecified': [45,189,316,358,359,397,433,438,456],
  'sufficient_or_complete_claim': [90,98,102,157,165,202,261,282,297,318],
  'early_benefit_claim': [15,109],
  'efficacy_or_futility': [7,23,26,33,94,119,123,126,173,188,213,236,247,255,287,440],
  'other_study_evidence': [6,37,39,48,64,112,164,201],
  'interim_or_data_unclear': [54,115,162,293,380,404,413,452],
  'nonspecific': [3,11,116,133,150,219,260,430],
  'see_description': [27],
  'clinical_signal': [214,384,401],
  'drug_concern_origin_unspecified': [38,402],
  'external_clinical_signal': [290],
  'toxicology': [47,163,238,416,429],
  'pandemic_risk': [276,330],
  'program_benefit_risk': [65,140,179],
  'oversight_reason_unspecified': [144,187],
  'pk_stop': [436],
  'explicit_protocol_or_data_issue': [207,396],
  'empty': [i for i,r in enumerate(rows,1) if not r['Reason as reported'].strip()]
}
assigned = {i:k for k,ids in groups.items() for i in ids}
assert len(assigned)==sum(map(len,groups.values()))
assert set(assigned)==set(range(1,len(rows)+1)),set(range(1,len(rows)+1))-assigned.keys()
denials = [2,3,83,184,191,202,209,286,385,410,451]
with open('reasons.csv','w',newline='') as f:
  w = csv.writer(f)
  w.writerow(['data_row','nct','status','study_type','primary_code','safety_or_risk_denied_as_cause','source','reason_as_reported'])
  for i,r in enumerate(rows,1):
    w.writerow([i,r['Trial'],r['Status'],r['Type'],assigned[i],int(i in denials),r['Registry'],r['Reason as reported']])
print(len(rows),len({r['Trial'] for r in rows}),collections.Counter(r['Status'] for r in rows))
print(collections.Counter(assigned.values()))
