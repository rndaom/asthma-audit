import unittest
from math import log
from figure import aggregate, headlines, records, risks
from audit import chi, contrasts, matches, read, tail
from rounding import bounds, count_limits


class Checks(unittest.TestCase):
    def test_odds_direction_and_yates_bound(self):
        # Independent enumeration on smaller groups with several admissible cell counts.
        for pct1,pct0 in [('12.4','10.3'),('18.8','19.9'),('18.8','18.8')]:
            n,m=7403,5384
            a,b,c,d,lo,hi,lb=bounds(n,m,pct1,pct0)
            valid=lambda t,p:[i for i in range(t+1) if abs(i*100/t-float(p))<=.05+1e-9]
            self.assertEqual(valid(n,pct1),list(range(a,b+1)))
            self.assertEqual(valid(m,pct0),list(range(c,d+1)))
            for u in range(a,b+1):
                for v in range(c,d+1):
                    q=(u+v)/(n+m)
                    chi2=(max(0,abs(u/n-v/m)-.5*(1/n+1/m)))**2/(q*(1-q)*(1/n+1/m))
                    self.assertLessEqual(lb,chi2+1e-9)
                    z=log(u)-log(n-u)-log(v)+log(m-v)
                    self.assertTrue(log(lo)-1e-10 <= z <= log(hi)+1e-10)

    def test_pearson_departures(self):
        for t,d in read().items():
            for k,r in d.items():
                if k=='total':
                    continue
                x,y=r['cases'],r['controls']
                n,m=d['total']['cases'],d['total']['controls']
                q=(x+y)/(n+m)
                val=chi([(x,y),(n-x,m-y)])
                self.assertAlmostEqual(val,(x/n-y/m)**2/(q*(1-q)*(1/n+1/m)),places=7)
        for df,x in [(1,3.841458820694124),(2,5.991464547107979),(3,7.814727903251179)]:
            self.assertAlmostEqual(tail(x,df),.05,places=10)

    def test_age_reference(self):
        a={r[2]:r for r in contrasts(read()) if r[0]=='S4'}
        for key in ('30s','40s'):
            row=a[key]
            self.assertEqual(row[3],'20s')
            self.assertTrue(row[18] and not row[17])
            self.assertLess(row[11],1)
            self.assertGreater(row[14],1)
        self.assertEqual(a['multi'][3],'first')
        self.assertEqual(a['3plus'][3],'under1')

    def test_rounding_ties(self):
        self.assertEqual(count_limits(2000,'10.0'),(199,201))
        self.assertTrue(matches(1.2364,'1.236'))
        self.assertFalse(matches(1.2366,'1.236'))
        self.assertFalse(matches(.05,'< 0.05'))
        self.assertNotEqual(count_limits(10000,'0.5'),count_limits(10000,'5.0'))

    def test_multiple_denominators(self):
        nodes=records()
        t=read()['T1']
        self.assertEqual(aggregate(nodes,'....'),(t['total']['cases'],t['total']['listed_total']))
        cases,at_parent=aggregate(nodes,'.M')
        leaf_cases,at_leaves=aggregate(nodes,'.M..')
        self.assertEqual(cases,leaf_cases)
        self.assertEqual(at_parent-at_leaves,1)
        self.assertGreater(at_leaves,t['multiple']['listed_total'])
        minimum=sum(v[-1] for v in headlines(nodes) if 'multiple' in v[0])
        self.assertGreater(minimum,t['multiple']['listed_total'])
        for _,a,b,c,d,_,_,q,lower,upper in risks(nodes,t):
            by_rates=(a/(b-a))/(c/(d-c))
            self.assertAlmostEqual(q,by_rates,places=7)
            self.assertTrue(lower<by_rates<upper)

    def test_group_total_bound(self):
        d=read()
        subset=d['S4']['multiple']
        full=d['T1']['multiple']
        self.assertGreater(subset['controls'],full['controls'])
        a,b=count_limits(d['S4']['total']['listed_total'],'2.4')
        c,e=count_limits(d['T1']['total']['listed_total'],'1.6')
        self.assertGreater(a,e)
        self.assertGreater(d['S2']['total']['controls'],3*d['S2']['total']['cases'])
        self.assertEqual(d['S3']['total']['controls'],3*d['S3']['total']['cases'])


if __name__=='__main__':
    unittest.main()
