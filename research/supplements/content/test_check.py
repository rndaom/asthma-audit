from fractions import Fraction
from io import BytesIO
import random
import unittest
from zipfile import ZipFile
from check import checks, scan, seeded
from fisher import exact
from static_cells import modern,legacy
from pathlib import Path


class TestAudit(unittest.TestCase):
    def test_formula_is_not_a_literal(self):
        data=BytesIO()
        with ZipFile(data,'w') as z:
            z.writestr('xl/worksheets/sheet1.xml','<worksheet><c r="A1"><v>8</v></c><c r="B1"><f>A1+1</f><v>9</v></c></worksheet>')
        self.assertEqual(modern(data.getvalue())[1],{(1,1):8})

    def test_breaks_and_seeds(self):
        rng=random.Random(55)
        values=[rng.random() for _ in range(30)]
        grid={(i,2):v for i,v in enumerate(values,1)}
        self.assertEqual(seeded(scan(grid)[0][2]),[55])
        grid.pop((5,2))
        self.assertFalse(any(seeded(v) for _,_,v in scan(grid)))

    def test_double_check_with_recurrence(self):
        # Derive successive probabilities by odds ratios instead of combinations.
        path=Path('scratch/apa-12-e13-s001.xls')
        if not path.exists():
            self.skipTest('Need the public aggregate comparison workbook')
        for row in checks(legacy(path.read_bytes())[1]):
            for i,j in [(0,1),(0,2),(1,2)]:
                n,m=(92,9,6)[i],(92,9,6)[j]
                a,b=row[2+i],row[2+j]
                k=a+b
                l=max(0,k-m)
                p={l:Fraction(1)}
                for t in range(l,min(k,n)):
                    p[t+1]=p[t]*Fraction((n-t)*(k-t),(t+1)*(m-k+t+1))
                self.assertEqual(exact(a,n,b,m),sum(x for x in p.values() if x<=p[a])/sum(p.values()))

    def test_neither_group_changed(self):
        self.assertAlmostEqual(float(exact(27,92,8,9)),0.000777645098)
        self.assertAlmostEqual(float(exact(27,92,1,9)),0.438032053)


if __name__=='__main__':
    unittest.main()
