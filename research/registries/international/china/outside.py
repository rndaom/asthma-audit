"""Check individual WHO records for paper codes outside the asthma search."""
import csv,re,time,html,subprocess
from pathlib import Path
from audit import read,normalize

def run(source='../who/inventory.csv',output='outside.csv',bridges=False):
  known={normalize(r['id']) for r in read(source)}
  ids={}
  for name in ('../reverse-papers.csv','../paper-ids.csv'):
    for r in read(name):
      i=r['identifier']
      if i.upper().startswith('CHICTR') and normalize(i) not in known:
        ids[normalize(i)]=i
  if bridges:
    ids={k:k.replace('CHICTR','ChiCTR') for x in read('registrations.csv') for k in x['external_secondary'].split('|') if k}
  with open(output,'w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('identifier returned_ID title condition primary status URL'.split())
    for k,i in ids.items():
      url='https://trialsearch.who.int/Trial2.aspx?TrialID='+i
      path=Path('scratch')/(k+'.html')
      if not path.exists():
        time.sleep(5 if bridges else 3)
        try:
          res=subprocess.run(['curl','-sSL','--max-time','16','-w','%{http_code}',url],capture_output=True)
          raw,status=res.stdout[:-3],res.stdout[-3:].decode()
          if res.returncode or status!='200':raise OSError(res.stderr.decode() or 'HTTP '+status)
          path.write_bytes(raw)
        except OSError as e:
          out.writerow([i,'','','','',str(e),url])
          continue
      body=path.read_text(errors='replace')
      def value(label):
        m=re.search(r'id="DataList\d+_ctl01_'+label+'Label">(.*?)</span>',body,re.S)
        return ' '.join(html.unescape(re.sub('<[^>]+>',' ',m[1])).split()) if m else ''
      resolved=value('TrialID')
      out.writerow([i,resolved,value('Public_title'),value('Condition_FreeText'),value('Outcome_Name'),'retrieved' if resolved else 'no structured ID returned',url])
      print(i,resolved,flush=True)
if __name__=='__main__':
  run()
  run(output='missing-bridges.csv',bridges=True)
