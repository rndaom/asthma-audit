import unittest
from recount import four_cells
from check import clean, pairs, CONTEXT

class Significance(unittest.TestCase):
    def outcomes(self, text):
        return [v[-1] for v in pairs(clean(text))]

    def test_straddling_and_excluding(self):
        self.assertEqual(self.outcomes(
            'aOR 1.14 (95% CI: 0.96 to 1.50), <i>P</i>&lt;0.05. '
            'HR 0.50 [95% CI 0.28–0.77]; P = .23.'),
            ['includes_one_low_p','excludes_one_high_p'])

    def test_counts(self):
        data = four_cells(1,9,11,3)
        swapped = four_cells(11,3,1,9)
        self.assertAlmostEqual(data[-1], .0027594561852200836)
        self.assertAlmostEqual(data[0]*swapped[0], 1)
        for x,y in zip(data[3:],swapped[3:]):
            self.assertAlmostEqual(x,y)

    def test_sabry(self):
        from recount import checks
        from fractions import Fraction
        for label, values in checks():
            if not label.startswith('20153575 ') or label.endswith('severe'):
                continue
            # Independent check using successive conditional probability ratios.
            a, c = {'AR': (40,240), 'P': (21,110), 'DA': (16,95), 'AD': (30,186),
                    'FHA': (34,236), 'FHA by severity': (34,266), 'CU': (30,217),
                    'FA/I': (26,161)}[label.split(' ',1)[1]]
            m = a+c
            weights = [Fraction(1)]
            for k in range(46):
                weights.append(weights[-1]*Fraction((46-k)*(m-k),(k+1)*(320-m+k)))
            p = sum(w for w in weights if w <= weights[a])/sum(weights)
            self.assertAlmostEqual(float(p), values[-1])
            self.assertGreater(min(values[3:]), .05)

    def test_boundaries(self):
        for lower,p in [('1.00','=.23'),('1.07','=.05'),('0.87','≤0.05'),
                        ('0.70','<0.1'),('1.12','=.050'),('0.70','=0.0')]:
            self.assertEqual(self.outcomes(f'RR 1.22, 95% CI {lower}–1.55; p{p}'),
                             ['boundary_or_indeterminate'])

    def test_context(self):
        pre = 'OR 1.2 (95% CI 0.7-1.5), '
        for suffix in ['p for trend <.001','I²=67%, p=.005','adjusted p=.004',
                       'difference by age p<.001','p=.12e-5','P=1.0 x 10(-5)','p<.05 for interaction']:
            self.assertEqual(self.outcomes(pre+suffix),[])
        for s in ['one-sided','Pooled estimates','P for heterogeneity','meta-analysis',
                  'Multiple comparisons','P-trend','Interaction term','Bonferroni']:
            self.assertTrue(CONTEXT.search(s))

    def test_invalid_and_controls(self):
        self.assertEqual(self.outcomes('OR 3.11, 95% CI 1.51–2.44, p>.05'),
                         ['invalid_or_unordered'])
        for text in ['RR 1.2 95% CI 1.06-1.30 p <0.05',
                     'HR .81 (95% CI .70-1.13), P >0.05']:
            self.assertEqual(self.outcomes(text),['same_side'])

if __name__ == '__main__':
    unittest.main()
