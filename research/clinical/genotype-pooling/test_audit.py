import math
import unittest
from audit import read, chi2_tail, profile, pool, group, effect


class Checks(unittest.TestCase):
  def test_extraction(self):
    t = read('table1.csv')
    self.assertEqual((len(t),len(read('studies.csv')),len(read('table2.csv'))),(53,45,45))
    self.assertEqual(len(set(r['line'] for r in t)),53)
    self.assertEqual([int(r['line']) for r in read('row-checks.csv') if any(int(v) for k,v in r.items() if k.startswith('delta'))],[192,200])
    self.assertEqual([int(r['imbalance']) for r in read('totals.csv')],[148,0,147,-148])

  def test_tails(self):
    self.assertAlmostEqual(chi2_tail(3.84145882,1),.05)
    self.assertAlmostEqual(chi2_tail(5.99146455,2),.05)
    self.assertAlmostEqual(chi2_tail(11.07049769,5),.05)
    self.assertAlmostEqual(chi2_tail(12.59158724,6),.05)

  def test_asthma_fixed(self):
    # Carrier and noncarrier counts per arm transcribed separately.
    tables=[(9,40,10,40),(82,59,200,145),(57,57,27,62),
            (13,14,12,15),(55,92,56,136),(24,29,13,17)]
    weights=[1/sum(1/n for n in t) for t in tables]
    target=math.prod((a*d/(b*c))**(w/sum(weights)) for w,(a,b,c,d) in zip(weights,tables))
    rows=group(read('table1.csv'),'Asthma')
    result=pool(rows,'DOM','log','omit')
    self.assertAlmostEqual(result[0],target)
    self.assertEqual(result[5],0)
    self.assertEqual(pool(rows,'HOM','log','omit')[-1],5)
    self.assertEqual(pool(rows,'HOM','log','half')[-1],6)

  def test_reml(self):
    # Independently compare restricted log-likelihood at the estimate and across a grid.
    for sec in ['AT','CPD','AUD','CT','Glioma']:
      rows=group(read('table1.csv'),sec)
      data=[effect(r,'ALL','log','omit') for r in rows]
      def loss(t):
        w=[1/(v+t) for _,v in data]
        m=sum(x*a for (x,_),a in zip(data,w))/sum(w)
        return math.log(sum(w))+sum((x-m)**2*a-math.log(a) for (x,_),a in zip(data,w))
      value=pool(rows,'ALL','log','omit')[5]
      self.assertGreater(value,0)
      self.assertAlmostEqual(profile(data,value)[3],0)
      self.assertLessEqual(loss(value),min(loss(i/1000) for i in range(2001))+1e-10)

  def test_scenarios(self):
    p=read('pools.csv')
    self.assertEqual(len(p),len({tuple(r[k] for k in ('group','contrast','scenario','method','zero')) for r in p}))
    for r in p:
      if r['method'] in ('log','width'):
        self.assertEqual(float(r['low'])<=1<=float(r['high']),float(r['p'])>=.05)


if __name__ == '__main__':
  unittest.main()
