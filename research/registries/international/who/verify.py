"""Published aggregate table calculations, with source locators in README.md."""
import csv
from math import sqrt,erfc,log,ceil

def compare():
  with open('checks.csv','w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['ID','paper','locator','benchmark','value','reported','interpretation'])
    def row(item,v,original,note):out.writerow([nid,paper,where,item,round(v,5),original,note])
    nid='PACTR202407741896902'
    paper='https://pmc.ncbi.nlm.nih.gov/articles/PMC11910835/'
    for where,base_i,base_c,end_i,end_c,did,b in [('Tables 3–4',28,23,38,18,18.8,6.305),('Tables 5–6',3,2,22,3,23.6,13.338)]:
      row('control follow-up percentage',100*end_c/78,23.1 if base_i==28 else 2.7,'78 retained, Table 1')
      row('difference in differences, percentage points',100*((end_i/81-base_i/102)-(end_c/78-base_c/102)),did,'Crude change on available observations')
      row('crude final risk ratio',(end_i/81)/(end_c/78),b,'Reported additive coefficient is not a risk ratio')
      row('worst-case control of available baseline cohort, net change pp',100*((end_i-base_i)-(end_c+24-base_c))/102,'','All missing controls favorable, missing intervention unfavorable')
      row('best-case control of available baseline cohort, net change pp',100*((end_i+21-base_i)-(end_c-base_c))/102,'','Opposite attrition assignment')
    nid='PACTR202502547023775'
    paper='https://pmc.ncbi.nlm.nih.gov/articles/PMC12636877/'
    where='Sample size'
    row('expected completers',1038*.9,1142,'10% loss')
    row('target after simple inflation',1038*1.1,1142,'Likely planning arithmetic')
    row('minimum enrollments for 1038 expected completers',ceil(1038/.9),'','At 90% retention')
    nid='KCT0006374'
    paper='https://pmc.ncbi.nlm.nih.gov/articles/PMC12117481/'
    where='Figure 2'
    row('six months event free under homogeneous constant rate, %',100*sqrt(20/63),73,'Illustration of unequal observation windows, not an effect estimate')
    row('event free at six months, %',100*46/63,73,'Reconstructed denominator')
    where='Figure 4'
    row('FEV1 difference mL',2994-1980,1000,'Rounded discussion value, 28 contributors')
    nid='TCTR20201214001'
    paper='https://pubmed.ncbi.nlm.nih.gov/39694823/'
    where='Results, ED stay'
    row('Wald two-sided p',erfc(abs(-133.6)*3.92/(-24.8+242.4)/sqrt(2)),.016,'Normal approximation from 95% CI')
    nid='TCTR20230712002'
    paper='https://www.frontiersin.org/journals/medicine/articles/10.3389/fmed.2023.1308390/full'
    where='Methods sample size, Results'
    row('expected minimum n',ceil(.5*.5*1.96**2/.05**2),385,'385 was the planned precision floor. Actual 682.')
    nid='TCTR20261012004'
    paper='https://pmc.ncbi.nlm.nih.gov/articles/PMC13191843/'
    where='Methods sample size, Results'
    row('analysis vs target',151-160,'','186 invited')
if __name__=='__main__':compare()
