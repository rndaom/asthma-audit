"""Rebuild the aggregate comparison rows using the PMC version 1 files."""
from pathlib import Path
from hashlib import sha256
import csv
import re
import sys
from time import sleep
from urllib.request import urlopen
from xml.etree import ElementTree as ET

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'supplements'/'content'))
from static_cells import legacy

BASE='https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/'
FILES={
 'PMC11331189.1.xml':'a8d5680c40c3ebaa05f3fabaea461e2fd3e4d20ac3b1d5a5b3caa54c5a595b3d',
 'aair-16-434-s002.xls':'54a6b902fc7d2a66fdbf9088d9260e9a3edf602fe4fcb37e0570e4f39a3a8c3d',
 'aair-16-434-s003.xls':'129d30a4fadd64fcd0b1ba726c86dbef9e9a21381918954b922f51702f74bd65',
 'aair-16-434-s004.xls':'828b2185b7a0adb983d515bc380b1615b1f0b32f64e9eedf888686e40ed3eba3'
}
LABELS={3:'total',5:'20s',6:'30s',7:'40s',9:'2012',10:'2013',11:'2014',12:'2015',
        14:'spring',15:'summer',16:'autumn',17:'winter',19:'multi',20:'first',
        22:'single',23:'multiple',25:'rhinitis',26:'under1',27:'1to2',28:'2to3',
        29:'3plus',30:'urticaria',31:'GERD',32:'NP'}
S3={i:v for i,v in LABELS.items() if i<18}
S3.update({19:'under1',20:'1to2',21:'2plus',23:'multi',24:'first',26:'single',27:'multiple',29:'urticaria',30:'GERD',31:'NP'})
T2={2:'total',3:'preterm',4:'previa',5:'preeclampsia',6:'gestational_DM',7:'cesarean'}


def load(key):
    with urlopen(BASE+key,timeout=35) as res:
        data=res.read(1500000)
    if sha256(data).hexdigest()!=FILES[key]:
        raise ValueError('Source changed: '+key)
    return data


def count(cell):
    value=cell.strip().replace(',','').split('(')[0].strip()
    if not re.fullmatch(r'\d+(?:\.0)?',value):
        raise ValueError(cell)
    return int(float(value))


def estimate(cell):
    v=re.findall(r'\d+(?:\.\d+)?',cell)
    if len(v)==1 and float(v[0])==1:
        return ['1','','']
    if len(v) not in (0,3):
        raise ValueError(cell)
    return v or ['','','']


def extract(key,rows,labels,c,ratio,adj=None):
    for pos,tag in labels.items():
        row=rows[pos-1]
        if key=='T1':
            row = row[2:] if pos in (25,26,27,28) else row[1:] if row[0]=='' else row
            if len(row)==6:
                row.insert(4,'')
            assert len(row)==7, (pos,row)
        all_n=count(row[c-1]) if key not in ('S2','S3') else ''
        cases,controls=map(count,row[c:c+2])
        p=row[c+2].strip()
        if tag in ('20s','2012','spring','multi','single','under1') and not p:
            p=rows[pos-2][c+2].strip()
        fields=estimate(row[ratio]) if ratio is not None else ['','','']
        adjusted=estimate(row[adj]) if adj is not None else ['','','']
        yield [key,pos,tag,all_n,cases,controls,p,*fields,*adjusted]


def build():
    docs=ET.fromstring(load('PMC11331189.1.xml'))
    def data(t):
        return [[' '.join(''.join(c.itertext()).split()) for c in tr] for tr in t.findall('.//tr')]
    first,second=map(data,docs.findall('.//table-wrap'))
    rows=list(extract('T1',first,{k-1:v for k,v in LABELS.items()},2,5,6))
    rows.extend(extract('T2',second,T2,2,5))
    for n,labels,i in [(2,LABELS,3),(3,S3,2),(4,LABELS,4)]:
        sleep(1.5)
        content=legacy(load(f'aair-16-434-s00{n}.xls'))
        if len(content)!=1:
            raise ValueError('Unexpected sheets')
        grid=content[1]
        matrix=[[str(grid.get((r,c),'')) for c in range(1,12)] for r in range(1,34)]
        if n==4:
            rows.extend(extract('S4',matrix,labels,i,7,9))
        else:
            rows.extend(extract(f'S{n}',matrix,labels,i,None))
    with (HERE/'input.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('table row group listed_total cases controls p_group or lo hi adj adj_lo adj_hi'.split())
        out.writerows(rows)
    print('Extracted',len(rows),'aggregate rows from four pinned sources')


if __name__=='__main__':
    build()
