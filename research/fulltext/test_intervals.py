import json
import unittest
from xml.etree import ElementTree as ET
from intervals import scan


def table(headings, data, caption='', note=''):
    return ('<table-wrap><caption>'+caption+'</caption><table><thead><tr><th>'+
            '</th><th>'.join(headings)+'</th></tr></thead><tbody><tr><td>'+
            '</td><td>'.join(data)+'</td></tr></tbody></table><table-wrap-foot>'+
            note+'</table-wrap-foot></table-wrap>')


def scan_xml(*tables):
    return scan(ET.fromstring('<article>'+''.join(tables)+'</article>'))


class TestIntervals(unittest.TestCase):
    def test_combined(self):
        n,f = scan_xml('<table-wrap/>',table(['Predictor','OR (95% CI)','Adjusted HR [95% CI]','P value'],
            ['Asthma','1.83 (1.20–1.65)','0.54 [.43, .79]','0.88']))
        self.assertEqual(n,2)
        self.assertEqual(f,[dict(table=2,row=2,col=2,rule='ci_outside',numbers=[1.83,1.2,1.65])])
        self.assertNotIn('Asthma',json.dumps(f,allow_nan=False))

    def test_signed_and_precision(self):
        for v,rule in [('−3.28 (−0.37 to 6.94)','ci_outside'),
                       ('-5.07 (-1.51, -8.62)','ci_reversed'),
                       ('− 0.20 (−0.34–−0.05)',None),
                       ('-0.34 (-0.33--0.16)',None),
                       ('0.30 (.31, .41)',None)]:
            n,f=scan_xml(table(['Factor','β (95% CI)'],['Group',v]))
            self.assertEqual(n,1)
            self.assertEqual([x['rule'] for x in f],[rule] if rule else [])

    def test_p_comparisons(self):
        for effect, value, p, rule in [
            ('RR','1.1 (0.70-1.60)','&lt;0.001','ci_includes_null'),
            ('OR','0.5 (0.20-0.70)','0.53','ci_excludes_null'),
            ('Mean difference','1.1 (0.70-1.60)','0.002',None),
            ('SMD','0.1 (-0.30,0.60)','0.002','ci_includes_null'),
            ('HR','1.1 (0.99,1.60)','0.001',None),
            ('RR','1.1 (0.70-1.60)','0.048',None),
            ('HR','1.1 (0.70-1.60)','&gt;0.001',None),
            ('HR','1.1 (0.70-1.60)','0.24',None)]:
            n,f=scan_xml(table(['Factor',effect+' (95% CI)','P-value'],['A',value,p]))
            self.assertEqual(n,1)
            self.assertEqual([x['rule'] for x in f],[rule] if rule else [])
            if rule:
                self.assertEqual(len(f[0]['numbers']),4)
                self.assertIn(f[0]['detail'],('equal','lt'))

    def test_signed_split(self):
        n,f=scan_xml(table(['Factor','Regression coefficient','95% confidence interval','P'],
                           ['Group A','−.34','[-.65 to −.13]','0.25']))
        self.assertEqual(n,1)
        self.assertEqual(f[0]['rule'],'ci_excludes_null')

    def test_skip_other_tests(self):
        for heading,caption,note,stub in [
            ('P for trend','','','A'),('P','Heterogeneity across groups','','A'),
            ('P','','Interaction test','A'),('P','','','P trend'),
            ('P','','FDR-adjusted p','A'),('P','','','Subgroup 2')]:
            self.assertEqual(scan_xml(table(['Factor','HR (95% CI)',heading],
                            [stub,'1.1 (0.70-1.60)','0.001'],caption,note)), (1,[]))

    def test_unsafe(self):
        for h,v in [('OR (90% CI)','1.5 (1-1.1)'),('OR (95% CrI)','1.5 (1-1.1)'),
                    ('OR (95% CI)','1.5 (1-1.1) <sup>2</sup>'),('OR (95% CI)','NaN (1-1.1)'),
                    ('OR (95% CI)','4.9 (0.3–1.0) / 3.7 (2.1–5.4)')]:
            self.assertEqual(scan_xml(table(['Factor',h],['Group',v])),(0,[]))
        for stub, label,caption in [('Subject ID','1',''),('Variable','Patient 1',''),('Row','1','Case series')]:
            self.assertEqual(scan_xml(table([stub,'OR (95% CI)'],[label,'5 (1–2)'],caption)),(0,[]))

    def test_model_columns_and_leading_span(self):
        t=table(['Variable','Category','SLR: β (95% CI)','MLR: β (95% CI)','P value'],
                ['Exposure','Yes','1.2 (-0.5 to 2.9)','−3.28 (−0.37 to 6.94)','0.01'])
        t=t.replace('<td>Exposure','<td rowspan="2">Exposure').replace('</tbody>',
                    '<tr><td>No</td><td>1</td><td>1</td><td/></tr></tbody>')
        n,f=scan_xml(t)
        self.assertEqual((n,len(f),f[0]['col'],f[0]['rule']),(2,1,4,'ci_outside'))

    def test_structural(self):
        t=table(['Factor','OR (95% CI)'],['X','1.5 (1–1.2)'])
        for changed in (t.replace('<td>', '<td rowspan="bad">'),t.replace('<th>', '<th colspan="2">')):
            self.assertEqual(scan_xml(changed),(0,[]))
        self.assertEqual(scan_xml(t.replace('<thead>','').replace('</thead>',''))[0],1)


if __name__ == '__main__':
    unittest.main()
