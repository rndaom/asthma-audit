import unittest
from counts import triples,check,normalize


class CountChecks(unittest.TestCase):
    def test_forms_and_offsets(self):
        for form in ['40·0% (12/30)', '12/30 (40.0%)', '12 of the 30 patients [40,0%]', '40.0% (12 out of 30)',
                     '12 (40.0%) of 30 cases', '(40.0%, 12/30)']:
            with self.subTest(form=form):
                body = normalize('Observed <b>'+form+'</b>')
                values = list(triples(body))
                self.assertEqual(len(values),1)
                self.assertEqual(body[values[0][0]:],form)
                self.assertEqual(values[0][2:],(12,30,'40.0'))

    def test_grouping_and_multiple(self):
        values = list(triples('1,200/3,000 (40%) and 55.00% (n=11/20).'))
        self.assertEqual([x[2:] for x in values],[(1200,3000,'40'),(11,20,'55.00')])

    def test_precision_boundary(self):
        self.assertEqual(check(1,8,'13'),'fits')
        self.assertEqual(check(1,8,'12'),'fits')
        self.assertEqual(check(1,8,'12.0'),'small_gap')
        self.assertEqual(check(1,8,'11'),'review')
        self.assertEqual(check(1,3,'33.33'),'fits')

    def test_reject_ambiguous(self):
        for form in ['HLA-DRB1*1201/1202 (24.32%)','compound 48/80 (0.1%)','median (percentiles) 52% (10/95)', '12 (63%) of 19 and 23', '2/0 (13%)','3/2 (40%)','5/10 (102%)','1.2/30 (10%)','2019/12/14 (20%)',
                     '1 234/500 (10%)','1:3 (9%)','2/8 vs 9/20','10% of 125','OR 1.22 (95% CI 1.1–1.8)',
                     '10/14 (99% CI)','2-5/10 (20%)','5 (40%) of 20.5','30% (3/10 mg)']:
            with self.subTest(form=form):
                self.assertEqual(list(triples(form)),[])


if __name__ == '__main__':
    unittest.main()
