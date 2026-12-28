"""Compare a public educational dataset with a fixed statistical simulation."""
import argparse
from bisect import bisect_right
import csv
from hashlib import sha256
import io
import math
from pathlib import Path
from random import Random
import sys
from urllib.request import urlopen
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'abstracts/probabilities'))
from distributions import tail

KAGGLE='https://www.kaggle.com/api/v1/datasets/download/lainguyn123/student-performance-factors'
COPIES=(
    'https://raw.githubusercontent.com/Louise726/DS-ML/6d687f74ad386c1e4d90ea5bcf26ed296854c839/StudentPerformanceFactors.csv',
    'https://raw.githubusercontent.com/Abdussamed-1/Hi-Kod-Workshops/16be6ede61858e8d13177cd47a41156c3d7bf16b/Data_analys/StudentPerformanceFactors.csv')
N=6607


def uniforms(seed):
    # Initialize the legacy single-integer MT19937 stream used by RandomState.
    words=[seed]
    for i in range(1,624):
        x=words[-1]
        words.append((1812433253*(x^(x>>30))+i)&0xffffffff)
    gen=Random(0)
    gen.setstate((3,tuple(words+[624]),None))
    return gen.random


def simulate(seed):
    draw=uniforms(seed)
    pair=[]
    def gaussian():
        if not pair:
            while True:
                a,b=2*draw()-1,2*draw()-1
                r=a*a+b*b
                if 0<r<1:
                    break
            factor=math.sqrt(-2*math.log(r)/r)
            pair.extend((a*factor,b*factor))
        return pair.pop()
    def groups(labels,*edges):
        return [labels[bisect_right(edges,draw())] for _ in range(N)]
    def poisson():
        product=draw()
        k=0
        while product>math.exp(-1.5):
            k+=1
            product*=draw()
        return str(k)
    lev=['Low','Medium','High']
    y=['Yes','No']
    # The order follows the public reconstruction, not spreadsheet column order.
    fields={}
    fields['Hours_Studied']=[str(max(1,round(20+6*gaussian()))) for _ in range(N)]
    fields['Attendance']=[str(round(60+40*draw())) for _ in range(N)]
    fields['Gender']=groups(['Male','Female'],.59)
    fields['Distance_from_Home']=groups(['Near','Moderate','Far'],.6,.9)
    fields['Parental_Involvement']=groups(lev,.2,.7)
    fields['Access_to_Resources']=groups(lev,.2,.7)
    fields['Extracurricular_Activities']=groups(y,.6)
    fields['Sleep_Hours']=[str(min(10,max(4,round(7+1.5*gaussian())))) for _ in range(N)]
    fields['Previous_Scores']=[str(round(50+50*draw())) for _ in range(N)]
    fields['Motivation_Level']=groups(lev,.3,.8)
    fields['Internet_Access']=groups(y,.92)
    fields['Tutoring_Sessions']=[poisson() for _ in range(N)]
    fields['Family_Income']=groups(lev,.4,.8)
    fields['Teacher_Quality']=groups(lev,.1,.7)
    fields['School_Type']=groups(['Public','Private'],.7)
    fields['Peer_Influence']=groups(['Positive','Neutral','Negative'],.4,.8)
    fields['Physical_Activity']=[str(min(6,max(0,round(3+gaussian())))) for _ in range(N)]
    fields['Learning_Disabilities']=groups(y,.1)
    fields['Parental_Education_Level']=groups(['High School','College','Postgraduate'],.5,.8)
    return fields


def statistic(groups,scores,label):
    a=[x for g,x in zip(groups,scores) if g==label]
    b=[x for g,x in zip(groups,scores) if g!=label]
    ma,mb=sum(a)/len(a),sum(b)/len(b)
    ss=math.fsum((x-ma)**2 for x in a)+math.fsum((x-mb)**2 for x in b)
    return (ma-mb)/math.sqrt(ss/(len(a)+len(b)-2)*(1/len(a)+1/len(b)))


def retrieve(url):
    with urlopen(url,timeout=30) as response:
        data=response.read(2_000_001)
    if len(data)>2_000_000:
        raise ValueError('Unexpected download size')
    return data


def run(folder):
    # Construct both predictions before reading the observations.
    simulated=simulate(42)
    control=simulate(43)
    def load(name,url):
        return (folder/name).read_bytes() if folder else retrieve(url)
    with ZipFile(io.BytesIO(load('kaggle.zip',KAGGLE))) as z:
        source=z.getinfo('StudentPerformanceFactors.csv')
        if source.file_size>2_000_000:
            raise ValueError('Unexpected CSV size')
        raw=z.read(source)
    copies=[load(n,url) for n,url in zip(['Oct10.csv','Oct19.csv'],COPIES)]
    normal=raw.replace(b'\r\n',b'\n')
    if any(b.replace(b'\r\n',b'\n')!=normal for b in copies):
        raise ValueError('Dated copies disagree')
    for data in [raw,*copies]:
        print(sha256(data).hexdigest(),len(data))
    records=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),strict=True))
    if len(records)!=N or set(records[0])!=set(simulated)|{'Exam_Score'}:
        raise ValueError('Source dimensions changed')
    totals=[0,0,0]
    results=[]
    for field in simulated:
        idx=[j for j,row in enumerate(records) if row[field]]
        count=[len(idx),*(sum(pred[field][i]==records[i][field] for i in idx) for pred in (simulated,control))]
        totals=[a+b for a,b in zip(totals,count)]
        results.append([field,*count])
    print('predictor cells, seed 42 and 43 matches',totals)
    print(next(v for v in results if v[0]=='Motivation_Level'))
    if totals[0]!=totals[1]:
        raise ValueError('Prediction mismatch')
    test_rows=[]
    for use_all in (True,False):
        ids=[i for i,row in enumerate(records) if use_all or all(row.values())]
        score=[float(records[i]['Exam_Score']) for i in ids]
        groups=lambda name:[simulated[name][i] for i in ids]
        t=statistic(groups('Internet_Access'),score,'Yes')
        f=statistic(groups('School_Type'),score,'Public')**2
        df=len(ids)-2
        test_rows.append([len(ids),t,tail('t',abs(t),df),f,tail('F',f,1,df)])
        print(test_rows[-1])
    n,t,pt,f,pf=test_rows[-1]
    if n!=6378 or abs(t-4.08756319841647)>1e-11 or abs(f-.7531963873423186)>1e-11:
        raise ValueError('Publication values not reproduced')
    for name,header,data in [('inputs','field present seed42 seed43',results),
                             ('comparisons','n internet_t internet_p school_f school_p',test_rows)]:
        with (HERE/(name+'.csv')).open('w',newline='') as out:
            w=csv.writer(out,lineterminator='\n')
            w.writerow(header.split())
            w.writerows(data)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--local',type=Path,help='Directory containing kaggle.zip, Oct10.csv and Oct19.csv')
    run(ap.parse_args().local)
