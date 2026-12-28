"""Check table references before deciding if uninformative captions can be resolved."""
from context import *
def citations(i):
    pmc=items[i]['pmcid']
    path=scratch/(pmc+'.refs')
    if path.exists():return
    raw=get(pmc+'.1/'+pmc+'.1.xml',15000000)
    if b'<!ENTITY' in raw:raise ValueError('entity')
    t=ET.fromstring(raw)
    pub=t.find('body')
    if pub is None:return
    out={}
    for p in pub.iter('p'):
        sentences=re.split(r'(?<=\.) +',text(p))
        for sentence in sentences:
            if re.search(r'supplemen|additional file|table s[0-9]|appendix|online material',sentence,re.I):
                out[sentence[:700]]=None
    path.write_text('\n'.join(out)[:18000])
if __name__=='__main__':
    collect()
    for i in [67,404,142,457,325,481,9,150,201,412,309,331,112]:
        try:citations(i)
        except Exception as e:print(i,type(e).__name__)
