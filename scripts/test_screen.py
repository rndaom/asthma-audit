import unittest
from screen import screen
from link_trials import extract
class Checks(unittest.TestCase):
    def test_intervals(self):
        cases=[
            ('OR 482.8, 95% CI 57.18-4 077.78','in_range_or_rounding'),
            ('OR 3725.954, 95% CI 3.795 to 3,658,399.580','in_range_or_rounding'),
            ('OR 0.38 (95% CI 0.004–0.341)','above'),
            ('OR 0.038 (95% CI 0.004–0.341)','in_range_or_rounding'),
            ('aHR = 1.1, 95% CI 1.12 to 1.21','in_range_or_rounding'),
            ('risk ratio 0.53 (95% confidence interval 0.87, 1.21)','below'),
            ('IRR 3.2 (95% CI 3.8-2.0)','reversed')]
        for s,expected in cases:
            self.assertEqual([m[-1] for m in screen(s)],[expected])
        for s in ['5 or 10 (95% CI 2-3)','OR 1.2 (95% CI -0.6, 0.5)','OR 1.2 (95% CI 2%-3%)']:
            self.assertFalse(list(screen(s)))
    def test_identifiers(self):
        r={'source':'MED','id':'7','abstractText':'NCT-01231234 and NCT01231234, NCT012312345'}
        self.assertEqual(list(extract([r])),[('NCT01231234','MED','7','','','abstractText')])
if __name__=='__main__':unittest.main()
