import unittest
from screen import clean, extract, evaluate

class TestIntervals(unittest.TestCase):
    def test_signs(self):
        for text, result in [
            ('MD = − 2 mL (95% CI −4 to −1 mL)', 'compatible'),
            ('SMD -0.43 [95% CI -0.58--0.32]', 'compatible'),
            ('mean change 1.25% (95% CI: −0.8%–+0.9%)', 'above'),
            ('β = -.49, 95% confidence interval [CI] −.4, −.2', 'below'),
            ('r = .45 (95% CI .51–.39)', 'reversed'),
            ('difference −0.04 (95% CI −0.03 to 0.28)', 'compatible'),
            ('slope 1.0 (95% CI 0.7−1.3)', 'compatible')]:
            self.assertEqual([m[-1] for m in extract(text)], [result], text)

    def test_exclusions(self):
        for s in ('OR 1 (95% CI 2–3)', 'HR 0.95 (95% CI 1–2)',
                  'change 12 mL (95% CI 1 to 2 L)', 'MD 0.5 (95% CrI .7–.9)',
                  'β 0.44 (95% PI −.22 to .22)', 'MD 4 (95% CI 1,5, 2,0)',
                  'MD 4 (95% CI 1.0 to 2.4e3)'):
            self.assertFalse(list(extract(s)), s)

    def test_precision(self):
        self.assertEqual(evaluate('1.10','0.2','1.09'), 'compatible')
        self.assertEqual(evaluate('1.10','0.2','1.08'), 'above')
        self.assertEqual(clean('a &lt; b <b>&minus;1</b>'), 'a < b −1')

if __name__ == '__main__':
    unittest.main()
