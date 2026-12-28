"""Find named effects or population definitions in two published results sections."""
from context import *
if __name__=='__main__':
    for i in [9,428,475,459]:
        pmc=items[i]['pmcid']
        path=scratch/(pmc+'.results')
        if path.exists(): continue
        t=ET.fromstring(get(pmc+'.1/'+pmc+'.1.xml',6500000))
        out=[]
        for tb in t.findall('.//table-wrap'):
            for row in tb.findall('.//tr'):
                if re.search(r'Cramer|Xiang|Feng|Ram,? 2005|Zhou|0\.21\W|56\.45|1\.84|−0\.25',text(row)):
                    out.append(tb.findtext('label','')+'|'+'|'.join(text(n) for n in row))
        for p in t.findall('./body//p'):
            for sentence in re.split('(?<=\\.) +',text(p)):
                if re.search(r'Cramer|Xiang|Feng|Zhou|yoga|56\.45|1\.84|forced vital|PEF|FEV1|ACQ|inequality|concentration index|ARIMA|2036|2035|MINORS|quality score|risk of bias|Selvi',sentence,re.I):
                    out.append(sentence[:490])
        path.write_text('\n'.join(out))
