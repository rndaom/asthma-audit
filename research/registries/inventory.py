from fetch import studies,supplement
from literature import linked
from extra import extra
from reverse import reverse,extension
from outcomes import writer
import csv, re, itertools, collections, sys

def content(node,tag):
  return ' '.join(''.join(x.itertext()) for x in node.findall('.//'+tag))

def ids(text):
  return set(re.findall(r'NCT[0-9]{8}',text.upper().replace('NCT ','NCT')))

def publications():
  seen=set()
  for collection in (linked(),extra(),reverse(),extension(seen)):
    for pmid,p in collection:
      if pmid and pmid not in seen:
        seen.add(pmid)
        yield pmid,p

def main():
  aliases={r['identifier']:r['canonical'] for r in csv.DictReader(open('aliases.csv')) if r['status']=='listed alias'}
  def canonical(text):
    return {aliases.get(n,n) for n in ids(text)}
  records={}
  refs=collections.defaultdict(set)
  papers={}
  citations={}
  old={r['Trial']:r for r in csv.DictReader(open('../../data/stopped-studies.csv',encoding='utf-8-sig'))}
  for n,l,s in itertools.chain(studies(),supplement()):
    assert n not in records
    records[n]=(l,s)
    for i,r in enumerate(s['protocolSection'].get('referencesModule',{}).get('references',[]),1):
      key=(n,r.get('pmid') or 'ref-'+str(i))
      refs[key].add(r['type']+'#'+str(i))
      citations[key]=r.get('citation','')
  for r in csv.DictReader(open('../../data/nct-links.csv')):
    r['nct']=aliases.get(r['nct'],r['nct'])
    if r['nct'] in records:
      refs[r['nct'],r['pmid'] or r['source']+r['id']].add('EPMC-'+r['field'])
  for pmid,p in publications():
    title=content(p,'ArticleTitle') or content(p,'BookTitle')
    abstract=content(p,'AbstractText')
    si=content(p,'AccessionNumber')
    papers[pmid]=(title,abstract,si,content(p,'PublicationType'),p.findtext('.//ArticleId[@IdType="doi"]',''))
    for n in canonical(title+' '+abstract+' '+si)&records.keys():
      refs[n,pmid].add('PubMed')
  links=writer('links','NCT paper source title_or_citation DOI ID_evidence other_IDs disposition abstract numeric_primary_link notice URL')
  summary=collections.defaultdict(collections.Counter)
  compare=writer('abstract-checks','NCT PMID outcome analysis type estimate low high abstract_match URL')
  notice={r['Record'].split('/')[-1]:r['Index status'] for r in csv.DictReader(open('../../data/asthma-index.csv',encoding='utf-8-sig'))}
  for (n,pmid),sources in sorted(refs.items()):
    title,ab,si,pt,doi=papers.get(pmid,('','','','',''))
    tags='|'.join(sorted(sources))
    evidence=[]
    if n in canonical(title+' '+ab): evidence.append('text')
    if n in canonical(si): evidence.append('index')
    other=canonical(title+' '+ab+' '+si)-{n}
    if 'RESULT#' in tags: status='reported result link'
    elif 'DERIVED#' in tags or evidence or 'EPMC' in tags: status='candidate only'
    else: status='background only'
    if status!='background only':
      if re.search(r'\b(protocol for|study protocol|rationale and design|design and rationale|protocol of)\b',title,re.I): status='possible protocol'
      elif not title: status='citation only'
      elif not ab: status='no abstract'
      elif other and not evidence: status='different ID in PubMed'
      summary[n][status]+=1
    url='https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/' if pmid.isdigit() else ('https://europepmc.org/article/'+pmid[:3]+'/'+pmid if pmid.startswith(('PMC','PPR')) else '')
    hits=[]
    if ab and status!='background only':
      nums=re.findall(r'(?<![\w.])[-+]?\d+(?:\.\d+)?',ab.replace('−','-').replace('·','.').replace('–',' '))
      values=[float(x) for x in nums]
      for i,o in enumerate(records[n][1].get('resultsSection',{}).get('outcomeMeasuresModule',{}).get('outcomeMeasures',[]),1):
        for j,a in enumerate(o.get('analyses',[]),1):
          try: t=[float(a[k]) for k in ('paramValue','ciLowerLimit','ciUpperLimit')]
          except (ValueError,KeyError):continue
          if len(set(t))<3:continue
          match='absent or differently rounded'
          for k,v in enumerate(values):
            if abs(t[0]-v)>.00501:continue
            w=values[k+1:k+5]
            if len(w)>=2 and abs(w[0]-t[1])<=.00501 and abs(w[1]-t[2])<=.00501 or len(w)>=3 and w[0] in (90,95,99) and abs(w[1]-t[1])<=.00501 and abs(w[2]-t[2])<=.00501:
              match='numeric triplet'
              if o['type']=='PRIMARY':hits.append(str(i)+'.'+str(j))
              break
          compare.writerow([n,pmid,i,j,o['type'],*t,match,url])
    if hits:summary[n]['hit']+=1
    links.writerow([n,pmid,tags,title or citations.get((n,pmid)),doi,'+'.join(evidence),','.join(sorted(other)),status,'yes' if ab else 'no','|'.join(hits),notice.get(pmid,''),url])
  out=writer('inventory','NCT cohort status study_type phase enrollment basis title conditions sponsor start first_submitted primary_completion completion results_first_posted has_results primary_measures linked_candidates primary_triplet_papers disposition stopped_reason URL')
  stopped=writer('stopped-reconciliation','NCT old_status current_status old_type current_type title_match reason_match has_results linked_candidates URL')
  for n,(label,s) in sorted(records.items()):
    p=s['protocolSection']
    st=p['statusModule']
    d=p['designModule']
    e=d.get('enrollmentInfo',{})
    title=p['identificationModule']['briefTitle']
    dates=[st.get(k+'Struct',{}).get('date') for k in ['startDate','primaryCompletionDate','completionDate','resultsFirstPostDate']]
    dates.insert(1,st.get('studyFirstSubmitDate'))
    refs_n=summary[n].total()-summary[n]['hit']
    state=('posted' if s['hasResults'] else 'no posted results')+(' with possible links' if refs_n else ' without candidate')
    url='https://clinicaltrials.gov/study/'+n
    out.writerow([n,label,st['overallStatus'],d.get('studyType'),'|'.join(d.get('phases',[])),e.get('count'),e.get('type'),title,' | '.join(p.get('conditionsModule',{}).get('conditions',[])),p['sponsorCollaboratorsModule']['leadSponsor']['name'],*dates,s['hasResults'],len(p.get('outcomesModule',{}).get('primaryOutcomes',[])),refs_n,summary[n]['hit'],state,st.get('whyStopped'),url])
    if n in old or st['overallStatus'] in ['SUSPENDED','TERMINATED','WITHDRAWN']:
      r=old.pop(n,{})
      stopped.writerow([n,r.get('Status'),st['overallStatus'],r.get('Type'),d.get('studyType'),title==r.get('Title'),st.get('whyStopped','')==r.get('Reason as reported'),s['hasResults'],refs_n,url])
  assert not old

if __name__=='__main__': main()
