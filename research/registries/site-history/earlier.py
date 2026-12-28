"""Stream older TREC XML snapshots, retaining only selected registry records."""
from documents import base, cohort
from xml.etree import ElementTree as ET
import csv
import subprocess
import tarfile
import json
import time

sources = {
  '2017-04': ['https://bionlp.nlm.nih.gov/trec2017precisionmedicine/clinicaltrials_xml.tar.gz'],
  '2019-05': [f'https://www.trec-cds.org/clinical_trials.{k}.tar.gz' for k in range(3)],
}

def select(archive, url, ids):
  folder=base/'trec'/archive
  folder.mkdir(exist_ok=True,parents=True)
  done=folder/(url.split('/')[-1]+'.done')
  if done.exists():
    return
  time.sleep(1)
  curl=subprocess.Popen(['curl','-fsSL','--max-time','620','--limit-rate','3M',url],stdout=subprocess.PIPE)
  try:
    with tarfile.open(mode='r|gz',fileobj=curl.stdout,bufsize=128*1024,stream=True) as stream:
      for member in stream:
        if not member.isfile():
          continue
        name=member.name.rsplit('/',1)[-1]
        if name[:-4] not in ids or not name.endswith('.xml'):
          continue
        data=stream.extractfile(member).read()
        assert ET.fromstring(data).findtext('id_info/nct_id')==name[:-4]
        (folder/name).write_bytes(data)
        (folder/(name+'.source')).write_text(url+'\n'+member.name)
        print(archive,member.name,len(data),flush=True)
    curl.stdout.read(65536)
    assert curl.wait()==0
    done.touch()
  finally:
    if curl.poll() is None:
      curl.terminate()
      curl.wait()

def main():
  ids=[n for n in sorted(cohort()) if n<'NCT03000000']
  rows=[]
  for month,urls in sources.items():
    for url in urls:
      select(month,url,ids)
    for n in ids:
      path=base/'trec'/month/(n+'.xml')
      if not path.exists():
        print('missing',month,n)
        continue
      src,name=path.with_suffix('.xml.source').read_text().splitlines()
      x=ET.fromstring(path.read_bytes())
      e=x.find('enrollment')
      y=[' '.join(t.findtext('measure','').split()) for t in x.findall('primary_outcome')]
      change='last_update_posted' if x.findtext('last_update_posted') else 'lastchanged_date'
      results='results_first_posted' if month=='2019-05' else 'firstreceived_results_date'
      rows.append([n,month,change,x.findtext(change),x.findtext('overall_status'),e.text if e is not None else '',e.get('type') if e is not None else '',results,x.findtext(results),' | '.join(y),name,src])
    with open('earlier.csv','w',newline='') as out:
      w=csv.writer(out)
      w.writerow('NCT archive_month last_update_field last_update status enrollment basis results_date_field results_date primary_measures member source'.split())
      w.writerows(sorted(rows))

if __name__=='__main__':
  main()
