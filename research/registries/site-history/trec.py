"""Read only ZIP directories and requested registry XML records from the 27 April 2021 release."""
import csv
import struct
import subprocess
import time
from xml.etree import ElementTree as ET
import zlib
from documents import cohort,base

cache=base/'trec'
root='https://www.trec-cds.org/2021_data/ClinicalTrials.2021-04-27.part'

def part(url,pos,name,limit):
  dest=cache/name
  if not dest.exists():
    time.sleep(1.5)
    data=subprocess.check_output(['curl','-sfSL','--max-time','80','--max-filesize',str(limit),'--range',pos,url])
    dest.write_bytes(data)
    print(name,len(data),flush=True)
  return dest.read_bytes()

def directory(i):
  url=root+str(i)+'.zip'
  tail=part(url,'-200',f'part{i}.tail',200)
  offset=tail.rindex(b'PK\x05\x06')
  size, start=struct.unpack_from('<II',tail,offset+12)
  assert 0 < size < 15000000
  raw=part(url,f'{start}-{start+size-1}',f'part{i}.index',size)
  assert len(raw)==size
  pos=0
  while pos<len(raw):
    assert raw[pos:pos+4]==b'PK\x01\x02'
    crc,compressed,count,namelen,extralen,notelen=struct.unpack_from('<IIIHHH',raw,pos+16)
    loc,=struct.unpack_from('<I',raw,pos+42)
    key=raw[pos+46:pos+46+namelen].decode()
    yield key,loc,compressed,count,crc
    pos+=46+namelen+extralen+notelen

def record(i,key,loc,size,length,crc):
  n=key.split('/')[-1].split('.')[0]
  url=root+str(i)+'.zip'
  raw=part(url,f'{loc}-{loc+size+512}',n+'.entry',size+513)
  assert raw[:4]==b'PK\x03\x04'
  method,=struct.unpack_from('<H',raw,8)
  k,b=struct.unpack_from('<HH',raw,26)
  assert raw[30:30+k].decode()==key
  data=raw[30+k+b:30+k+b+size]
  if method==8:
    data=zlib.decompress(data,-15)
  assert len(data)==length and zlib.crc32(data)==crc
  x=ET.fromstring(data)
  assert x.findtext('id_info/nct_id')==n
  (cache/(n+'.xml')).write_bytes(data)
  e=x.find('enrollment')
  titles=[a.findtext('measure','') for a in x.findall('primary_outcome')]
  return [n,x.findtext('last_update_posted'),x.findtext('overall_status'),e.text if e is not None else '',e.get('type') if e is not None else '',x.findtext('results_first_posted'),' | '.join(' '.join(t.split()) for t in titles),key,url]

def main():
  cache.mkdir(parents=True,exist_ok=True)
  ns=cohort()
  found={}
  for i in range(1,6):
    for key,*args in directory(i):
      n=key.rsplit('/',1)[-1].split('.')[0]
      if n in ns and key.lower().endswith('.xml'):
        assert n not in found
        found[n]=record(i,key,*args)
  print('records',len(found),'outside archive',sorted(ns.keys()-found.keys()))
  with open('trec.csv','w',newline='') as out:
    w=csv.writer(out)
    w.writerow('NCT last_update_posted status enrollment basis results_first_posted primary_measures member source'.split())
    w.writerows(found[n] for n in sorted(found))
if __name__=='__main__':
  main()
