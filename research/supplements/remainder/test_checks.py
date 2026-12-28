import unittest
from unittest.mock import patch
from checks import Checks, triple, num
import review

class TestChecks(unittest.TestCase):
    def test_signs(self):
        self.assertEqual(triple('−2.8 (−3.2–−2.4)'),(-2.8,-3.2,-2.4))
        self.assertEqual(triple('1.04 [.97 to 1.11]'), (1.04,.97,1.11))
        self.assertEqual(triple('1.04 (1.1-1.3)*'), (1.04,1.1,1.3))
        self.assertIsNone(triple('1.9 (2%)'))
        self.assertIsNone(triple('29 (2.2, 3.5) people'))
        self.assertIsNone(num('1*'))
        self.assertIsNone(num(float('nan')))

    def test_continued_string(self):
        from continued import unpack_strings
        from struct import pack
        first=pack('<IIHB',1,1,4,0)+b'ab'
        self.assertEqual(list(unpack_strings([first,b'\x01'+'cd'.encode('utf-16le')])),['abcd'])

    def test_inputs(self):
        self.assertEqual(len(review.items),446)
        self.assertEqual(len(review.groups),183)
        with patch.object(review,'get',side_effect=AssertionError):
            for i in [24,122,209,289]:
                with self.assertRaises(ValueError):review.inspect(i)

    def test_exact_bounds(self):
        x=Checks()
        x.i=x.s=1
        for i,v in enumerate([.01,.02,.04,.05,None]):
            x.between('p',i+1,1,v,.02,.04)
        self.assertEqual(sum(x.n.values()),4)
        self.assertEqual([f[3] for f in x.flags],[1,4])

if __name__=='__main__':unittest.main()
