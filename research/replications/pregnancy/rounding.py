"""Check the resolution of published percentages and bound Table 2 tests."""
from decimal import Decimal
from math import ceil, floor, sqrt
import csv
from audit import HERE, GROUPS, read, tail, write, Z, odds


def grid(data):
    for t,d in data.items():
        for category,r in d.items():
            if category=='total':
                continue
            ref='rhinitis' if category in GROUPS['visits'] and 'rhinitis' in d else 'total'
            for field in ('cases','controls'):
                n,total=r[field],d[ref][field]
                # Compare the observed count to the nearest grid point at 0.1 percent resolution.
                tenth=round(Decimal(1000)*n/total)
                difference=Decimal(n)-Decimal(total)*tenth/1000
                yield [t,r['row'],category,field,n,total,tenth/10,difference,
                       int(abs(difference)<=Decimal('0.5')),int(abs(difference)<=1)]


def count_limits(total,percent):
    printed=Decimal(percent)
    # Allow both endpoints. This covers either convention on ties.
    return ceil((printed-Decimal('.05'))*total/100),floor((printed+Decimal('.05'))*total/100)


def bounds(n1,n0,pct1,pct0):
    a,b=count_limits(n1,pct1)
    c,d=count_limits(n0,pct0)
    gap=max(0,a/n1-d/n0,c/n0-b/n1)
    q=min((b+d)/(n1+n0),max(.5,(a+c)/(n1+n0)))
    diff=max(0,gap-.5*(1/n1+1/n0))
    lower=diff**2/(q*(1-q)*(1/n1+1/n0))
    return a,b,c,d,odds(a,d,n1-a,n0-d)[0],odds(b,c,n1-b,n0-c)[0],lower


def robustness(data):
    d=data['T2']
    # Transcribed from the journal PDF, page 439, in Table 2 order.
    displayed={'preterm':('2.6','2.2'),'previa':('18.8','19.9'),'preeclampsia':('0.5','0.2'),
               'gestational_DM':('12.4','10.3'),'cesarean':('47.3','40.6')}
    for name,(pct1,pct0) in displayed.items():
        x,y=d['total']['cases'],d['total']['controls']
        a,b,c,e,lo,hi,lower=bounds(x,y,pct1,pct0)
        if not (a<=d[name]['cases']<=b and c<=d[name]['controls']<=e):
            raise ValueError('Count and printed percentage conflict')
        upper=tail(lower,1)
        yield [name,pct1,pct0,a,b,c,e,round(lo,7),round(hi,7),round(lower,6),
               format(upper,'.8g') if upper>1e-300 else '<1e-300',round(lower/(Z**2),4)]


if __name__=='__main__':
    data=read()
    write('grid','table row group column observed denominator nearest_tenth_percent difference within_half_count within_one_count',grid(data))
    write('bounds','outcome case_pct control_pct case_min case_max control_min control_max OR_min OR_max chi_lower_with_continuity p_upper_with_continuity variance_factor_threshold',robustness(data))
