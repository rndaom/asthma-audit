import math
import unittest
from collections import Counter

from check import inspect, normalize
from distributions import tail


def flags(text):
  return [row[1] for row in inspect(normalize(text), Counter())]


class ProbabilityTests(unittest.TestCase):
  def test_known_probabilities(self):
    # Analytic tails for Cauchy, F(2,2), chi-square(1), and chi-square(4).
    self.assertAlmostEqual(tail('t', -1, 1), .5)
    self.assertAlmostEqual(tail('F', 3, 2, 2), .25)
    self.assertAlmostEqual(tail('chi2', 3.84145882, 1), .05)
    self.assertAlmostEqual(tail('chi2', 4, 4), 3*math.exp(-2))
    self.assertAlmostEqual(tail('F', 4.102821, 2, 10), .05, places=6)
    self.assertAlmostEqual(tail('t', 2.228139, 10), .05, places=6)

  def test_typographic_and_scientific_notation(self):
    self.assertFalse(flags('P < 0·05, p < 0,001, p < 0 .01, P = 5 × 10<sup>−7</sup>, P < 10-4, p = 8e-6, p < 5%, p<0.000 1, p<0 center dot 01, P<0, 01, P<10(-12), p<0/001.'))
    self.assertEqual(flags('P = −0.001; <i>P</i> &gt; 1; p &lt; 0.000.'), ['p_outside','empty_tail','empty_tail'])

  def test_scales(self):
    self.assertFalse(flags('OR = 1.23 (95% CI 1.05–1.33), HR = 4.1, 95% CI 2.0–6.0; r = -.4; p = 0.000.'))
    self.assertEqual(flags('r = 1.7, 95% CI 0.8–2.6'), ['r_outside','r_ci_outside'])
    self.assertEqual(flags('Sensitivity 99% (95% CI 94–104), specificity 0.98 (95% CI 0.91–1.05).'), ['percent_ci_outside','fraction_ci_outside'])
    self.assertFalse(flags('FEV1 101% (95% CI 98–104), prevalence 0.5 (95% CI 35%–65%).'))

  def test_rounding_and_types(self):
    self.assertFalse(flags('χ²(1) = 3.84, p < .05; F(2,10) = 4.1, p = .050; t(10) = -2.2, p = .05.'))
    self.assertEqual(flags('chi-square = 1.2, df=2, p=.02; F(2,10)=1.0, p < 0.001; t(10)=0.10, p < 0.01.'), ['df_mismatch']*3)
    self.assertFalse(flags('F(1234)=1.2, p=.77; t(1,2)=0.9, p=.04; chi2(0)=2.3, p=.5.'))


if __name__ == '__main__':
  unittest.main()
