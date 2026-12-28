"""Exhaust all circular pairings within each prespecified 15-year forecast series."""
from decimal import Decimal as D
from checks import inspect, TRIPLE, csvout

def rotations():
    out=[]
    for s,g in inspect(475)[1].items():
        for start in range(36,max(r for r,c in g),47):
            for col in [3,4,5,6]:
                triples=[]
                for j in range(15):
                    r=start+j
                    assert g[r,2]==2022+j and g[r,1]==g[start,1]
                    parsed=TRIPLE.fullmatch(g[r,col].replace('，',',').replace('−','-'))
                    triples.append(tuple(map(D,parsed.groups())))
                for shift in range(15):
                    inside=close=0
                    worst=D('0')
                    for j,(x,_,_) in enumerate(triples):
                        _,a,b=triples[(j-shift)%15]
                        inside+=min(a,b)<=x<=max(a,b)
                        residual=abs(x-(a+b)/2)
                        tol=D('0.005' if col in (3,5) else '0.00005')
                        close+=residual<=tol
                        worst=max(worst,residual)
                    out.append([s,start,col,shift,inside,close,str(worst)])
    return out

def main():
    rows=rotations()
    csvout('alignment.csv','sheet first_row col shift contained midpoint_matches maximum_error',rows)
    for group in [(5,6),(3,4)]:
        selected=[r for r in rows if r[2] in group]
        print(group,'contained, midpoint matches')
        print([(k,sum(r[4] for r in selected if r[3]==k),sum(r[5] for r in selected if r[3]==k)) for k in range(15)])
if __name__=='__main__':main()
