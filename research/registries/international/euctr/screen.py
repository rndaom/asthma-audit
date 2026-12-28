import csv, html, re, collections, json, glob
from urllib.parse import quote
from fetch import root,cache

def squash(s):
  return ' '.join(html.unescape(re.sub(r'<[^>]*>',' ',s)).split())

def field(block,key):
  m=re.search('>'+key+r':</span>(.*?)</td>',block,re.S)
  return squash(m.group(1)) if m else ''

def code(s):
  return re.sub('[^a-z0-9]','',s.lower())

def read(name):
  return list(csv.DictReader(open(name+'.csv')))

def writer(name,header):
  w=csv.writer(open(name+'.csv','w',newline=''),lineterminator='\n')
  w.writerow(header.split())
  return w

def studies():
  for f in sorted(glob.glob('../../scratch/condition[0-9]*'))+['../../scratch/supplement0']:
    for s in json.load(open(f))['studies']:
      yield s

def ctlinks():
  exact,protocol,titles,gsk= [collections.defaultdict(set) for _ in range(4)]
  for s in studies():
    m=s['protocolSection']['identificationModule']
    n=m['nctId']
    for item in [m.get('orgStudyIdInfo',{})]+m.get('secondaryIdInfos',[]):
      k=item.get('id','')
      if 'glaxosmithkline' in code(m.get('organization',{}).get('fullName','')) and re.fullmatch(r'[a-z0-9]{0,3}\d{6}',code(k)):
        gsk[code(k)[-6:]].add(n)
      for e in re.findall(r'\b20\d\d-\d{6}-\d\d\b',k): exact[e].add(n)
      if len(code(k))>=5 and any(c.isdigit() for c in k):protocol[code(k)].add(n)
    for title in ('briefTitle','officialTitle'):
      k=code(m.get(title,''))
      if len(k)>=45:titles[k].add(n)
  return exact,protocol,titles,gsk

def mainrows():
  for page in list(range(1,64))+['recheck18','recheck19']:
    f=cache/('main'+str(page) if type(page)==int else page)
    if not f.exists():continue
    data=f.read_text()
    for position,b in enumerate(data.split('<table class="result">')[1:],1):
      b=b.split('Trial results:</span>',1)
      if len(b)!=2:raise ValueError((page,position))
      b,res=b[0],b[1].split('</td>')[0]
      e=field(b,'EudraCT Number')
      sponsor=field(b,'Sponsor Name')
      protocol=field(b,'Sponsor Protocol Number')
      title=field(b,'Full Title')
      condition=field(b,'Medical condition')
      meds=squash(b.split('<table class="meddra"')[-1].split('</table>')[0]) if 'meddra' in b else ''
      if re.search(r'\basthma',title,re.I): relevance='title'
      elif re.search(r'\basthma',condition,re.I):relevance='condition'
      elif re.search(r'\basthma',meds,re.I):relevance='MedDRA'
      else:relevance='other or ambiguous'
      protocols=re.findall(r'href="/ctr-search/trial/[^/]+/([^"]+)">[^<]+</a>\s*(?:<span class="status">\(([^)]*)\)</span>)?',b)
      yield page,position,e,protocol,sponsor,title,condition,relevance,protocols,'/results' in res

def main():
  exact,codes,titles,gsk=ctlinks()
  w=writer('trials','eudract page position relevance protocol sponsor title condition country_status eu_results link_basis nct us_status us_results disposition protocol_url results_url')
  lookup={r['NCT']:r for r in read('../../inventory')}
  filled=set()
  for page,pos,e,p,s,t,c,rel,countries,rr in mainrows():
    assert e,(page,pos)
    if e in filled:continue
    filled.add(e)
    n=exact.get(e) or codes.get(code(p)) or titles.get(code(t)) or set()
    basis='EudraCT' if e in exact else 'code candidate' if code(p) in codes else 'title candidate' if code(t) in titles else ''
    if not n and 'glaxosmithkline' in code(s) and code(p)[-6:] in gsk:
      n=gsk[code(p)[-6:]]
      basis='GSK numeric candidate'
    linked=sorted(n)
    us='|'.join(lookup[k]['has_results'] for k in linked)
    status='|'.join(lookup[k]['status'] for k in linked)
    if not linked:state='no deterministic link'
    elif len(linked)>1:state='multiple CT records'
    elif rr and us=='True':state='both list results'
    elif rr:state='EU only lists results'
    elif us=='True':state='US only lists results'
    else:state='neither lists results'
    if e=='2005-005557-22':state='reject identifier link, wrong trial'
    if e=='2005-005531-99':state='NAI03 verified, EU results only'
    if e=='2015-004867-35':state='reject header link, results match NCT00296530'
    if e=='2015-004883-12':state='ADA109057 verified, both list results'
    url=root+'trial/'+e+'/'
    w.writerow([e,page,pos,rel,p,s,t,c,'|'.join(cc+':'+st for cc,st in countries),rr,basis,'|'.join(linked),status,us,state,url+countries[0][0] if countries else root+'search?query='+e,url+'results' if rr else ''])
  print(len(filled),len(exact),len(exact.keys()-filled))

def articles():
  out=writer('article45','document page position title substance text_screen title_group record summary_link')
  seen={}
  done=set()
  for page in range(1,21):
    f=cache/('art'+str(page))
    if not f.exists():continue
    for pos,b in enumerate(f.read_text().split('<table class="art45Table940">')[1:],1):
      b=b.split('</table>')[0]
      k=field(b,'Document reference')
      if k in done:continue
      done.add(k)
      title=field(b,'Study title')
      drug=field(b,'Active substance')
      link=re.search('href="(https?://[^"]+)"',b)
      summary=quote(html.unescape(link.group(1)).strip(),safe=':/%?&=') if link else ''
      match=re.sub(r'ann(?:als)?[ .−-]+(?:of[ .−-]+)?allerg(?:y|ie)+[ .−-]+asthma','',title,flags=re.I)
      state='asthma stem' if re.search('asthma',match,re.I) else 'journal only or other'
      group=code(title)
      if group:seen.setdefault(group,k)
      out.writerow([k,page,pos,title,drug,state,seen.get(group),root+'viewArt45/'+k,summary])

if __name__=='__main__':
  main()
  articles()
