"""Retrieve archived versions linked from EUCTR results and compare public flow fields."""
from european import root, base, load, pairs, value, amendments
import csv
import time
import subprocess

def past(eu, ver):
  path=base/f'{eu}-version{ver}'
  if not path.exists():
    time.sleep(2)
    raw=subprocess.check_output(['curl','-fSsL','--max-time','45',root+eu+'/results/historical/version/'+str(ver)])
    assert eu.encode() in raw
    path.write_bytes(raw)
  return path.read_text(errors='replace')

def note(n,v):
  common={
    '00079937':'Endpoint definition excludes GCP sites from modified ITT. Worldwide total reflects safety. See early.',
    '00337675':'Primary and adverse event denominators sum to 1757. No site explanation located in structured results. Sponsor report in early.',
    '01197794':'Attachment 11428 p 5 documents post-unblinding discovery. See early.',
    '01199289':'Attachment 16538 PDF p 3. Ten at site 12002 out, including concern about refusal of source verification. Arm totals already net of ten.',
    '01479621':'Attachment 17438 pp 4–5. Analysis sequence and supportive checks. No explicit site restoration identified.',
    '01576718':'Primary analysis 504. No site explanation located in structured results. Medication noncompliance is a separate category.',
    '02054130':'Pre-assignment describes 584 randomized and 34 removed for GCP. Worldwide total is after removal.',
    '02258542':'Recruitment discloses 2133 entrants and 10 removed for GCP. Two untreated and 447 transfers separate.',
    '02452190':'Primary endpoint population describes GCP site exclusion. ITT 464 vs 468 randomized. Safety retains site.',
    '04157335':'Flow identifies 8 excluded for Japan GCP breach, leaving 144 and 143.',
    '04178967':'Pre-assignment already identifies 18 site exclusions and only induction results.' if v==1 else 'Maintenance added. Endpoint descriptions identify 18 site exclusions. Same 445 total.',
    '04250337':'Primary endpoint descriptions give 17 site exclusions. 228 worldwide, 211 analyzed.',
    '04570657':'Screening identifies 15 of 250 omitted for invalid data. Limitations describe the investigation.',
    '04609878':'Recruitment describes 2274 randomized less 125 for GCP and 5 untreated. Worldwide total 2144.',
    '04609904':'Recruitment describes 2187 randomized less 16 for GCP and 4 untreated. Efficacy 2160 after other exclusions.',
    '04718103':'Recruitment describes 397 randomized less 12 at two sites and 5 untreated, leaving 380.',
    '04719832':'Recruitment describes 395 randomized less 11 excluded and 2 untreated. '+('Worldwide total uses 382 analyzed.' if v==1 else 'Worldwide total uses 395 randomized.'),
    '05202262':'Pre-assignment gives 645 randomized less 60 across eleven sites and 4 untreated. Endpoint text distinguishes 6 repeat randomizations.',
    '05274750':'Recruitment identifies 4 excluded at one site and 1 untreated among 276.',
    '05274815':'Recruitment gives 382 enrolled and screening gives 298 starts, no seven-record removal stated.' if v==1 else 'Recruitment gives 305 enrolled. Screening identifies 305 starts and 7 excluded over potential data fraud. Same 298 analyzed.',
    '05281523':'Recruitment identifies 7 excluded at two sites among 264.',
    '05398263':'Recruitment explicitly omits one site. 122 randomized and treated after removal. No cause located here.',
    '05755906':'Pre-assignment gives 374 randomized less 17 across four sites and 4 untreated. Endpoint text distinguishes 7 repeat randomizations.'
  }
  return common[n[3:]]

def main():
  with open('eu-versions.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('NCT EudraCT version published worldwide_total amendment_entries disclosure_check URL'.split())
    for n,eu,country in sorted(pairs()):
      if n in ('NCT04718389','NCT05243680'):
        continue
      r=load(eu,'results')
      ver=value(r,'Results version number')
      if not ver:
        print(n,'missing summary',flush=True)
        continue
      for v in range(1,int(ver[1:ver.index('(')])+1):
        current=ver.startswith(f'v{v}(')
        url=root+eu+'/results'+('' if current else '/historical/version/'+str(v))
        try:
          s=r if current else past(eu,v)
          assert value(s,'Results version number').strip().startswith(f'v{v}')
          date=value(s,'This version publication date')
          total=value(s,'Worldwide total number of subjects')
          print(n,v,date,total,flush=True)
          w.writerow([n,eu,v,date,total,len(amendments(s)),note(n,v),url])
          f.flush()
        except (subprocess.SubprocessError,AssertionError) as e:
          print('check',url,e,flush=True)

if __name__=='__main__':
  main()
