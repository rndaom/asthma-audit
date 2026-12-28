"""Aggregate inputs from Darabi Table 1, PLOS S2 and the 12 rows of Figure 4D."""
from math import log,exp,sqrt,erfc

# https://www.all-imm.com/index.php/aei/article/download/105/595#page=3
for name,a,n in [('Rhinitis',5,64), ('Any allergy',16,158), ('Asthma',2,29)]:
    b,m=68-a,400-n
    rr=(a/n)/(b/m)
    s=sqrt(1/a-1/n+1/b-1/m)
    chi=400*(a*m-b*n)**2/(n*m*68*332)
    print(name,rr,rr*exp(-1.96*s),rr*exp(1.96*s),erfc(sqrt(chi/2)))

# https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0253322.s002
a,b,c,d=5,195-5,137,1912-137
odds=a*d/(b*c)
s=sqrt(1/a+1/b+1/c+1/d)
print('Farm unadjusted',odds,odds*exp(-1.96*s),odds*exp(1.96*s))
print('Farm implied lower, conditional on a symmetric log interval',.26**2/.84)

# https://pmc.ncbi.nlm.nih.gov/articles/PMC8022341/#F0004
# Asthma events, asthma nonevents, no-asthma events, no-asthma nonevents, published weight (%).
studies=[
('Argenziano',29,59,207,555,12.66),
('Borobia',4,111,71,2040,3.05),
('Mexico',73,844,3735,35038,15.64),
('Goyal',17,32,113,231,10.17),
('Grasselli',26,3,885,129,18.37),
('HIRA',107,1389,186,3490,15.39),
('Li',3,2,266,277,5.06),
('Mahdavinia',23,218,56,638,9.03),
('Rentsch',11,34,111,429,7.54),
('Sun',0,2,9,52,.51),
('Wichmann',2,0,2,8,2.17),
('Yasukawa',0,2,1,7,.40)]
print('Figure 4D total',sum(sum(row[1:5]) for row in studies))
data=[]
for name,a,b,c,d,weight in studies:
    if min(a,b,c,d)==0:
        a,b,c,d=(x+.5 for x in (a,b,c,d))
    data.append((log((a/(a+b))/(c/(c+d))),1/a-1/(a+b)+1/c-1/(c+d)))
k=len(data)
mean=sum(y for y,v in data)/k
tau0=sum((y-mean)**2 for y,v in data)/k
def pool(t):
    weights=[1/(t+v) for y,v in data]
    return sum(w*y for w,(y,v) in zip(weights,data))/sum(weights),weights
mean,w=pool(tau0)
tau2=sum(ww*tau0*(y-mean)**2 for ww,(y,v) in zip(w,data))/(k-1)
mean,w=pool(tau2)
for study,ww in zip(studies,w):
    assert round(100*ww/sum(w),2)==study[-1],study[0]
se=1/sqrt(sum(w))
print('Pooled RR, lower, upper, p, tau squared',exp(mean),exp(mean-1.96*se),exp(mean+1.96*se),erfc(abs(mean/se)/sqrt(2)),tau2)
