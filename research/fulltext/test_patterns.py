import unittest
from xml.etree import ElementTree as ET
import patterns


def doc(values, stub='Outcome', title='Results', attr=''):
    rows=''.join('<tr><td>'+stub+' '+str(i)+'</td>'+''.join('<td>'+str(j)+'</td>' for j in values[i:i+6])+'</tr>'
                 for i in range(0,len(values),6))
    return ET.fromstring('<article xmlns:xlink="http://www.w3.org/1999/xlink"><front><article-meta><title-group>'+title+
                          '</title-group></article-meta></front><body><table-wrap><caption>Asthma outcomes</caption>'+
                          '<table><tbody>'+rows+'</tbody></table></table-wrap>'+attr+'</body></article>')


class Patterns(unittest.TestCase):
    def setUp(self):
        self.values=[str(i)+'.50' for i in range(24)]

    def test_formatting_and_order(self):
        def one(seq):
            return patterns.scan(doc(seq),True)['signatures'][0]
        base=one(self.values)
        self.assertEqual(base,one([v[:-1] for v in self.values]))
        rev=one(self.values[::-1])
        self.assertNotEqual(base[-2],rev[-2])
        self.assertEqual(base[-1],rev[-1])
        self.assertNotEqual(base[-1],one(['-0.50',*self.values[1:]])[-1])
        self.assertNotEqual(base[-1],one(['1.50',*self.values[1:]])[-1])

    def test_low_information_or_personal_rows(self):
        for source in (doc(self.values,'Patient'),doc(['1.25']*24),doc(self.values[:20]),doc(list(range(24)))):
            result=patterns.scan(source,True)
            self.assertEqual(result['signatures'],[])
            self.assertEqual(sum(result['omitted'].values()),1)
        self.assertEqual(patterns.scan(doc(self.values),False)['screened'],0)

    def test_sheet_names_and_text_are_not_persisted(self):
        extra='<supplementary-material xlink:href="one.xlsx">pooled regression</supplementary-material>'+\
              '<media xlink:href="two.csv">individual patient data</media><media xlink:href="three.pdf"/>'
        result=patterns.scan(doc(self.values,title='Correction to: a study',attr=extra),True)
        self.assertEqual(result['table_terms'],[1])
        self.assertTrue(result['editorial_title'])
        self.assertEqual(result['sheet_links'],{'aggregate_cue':1,'excluded_cue':1})
        for s in ('one.xlsx','patient data','Outcome','Correction to:'):
            self.assertNotIn(s,str(result))

    def test_signs(self):
        self.assertEqual([patterns.number(x) for x in ('-.250','+.000','-0','007.50')],['-0.25','0','0','7.5'])

    def test_non_ascii_digits_ignored(self):
        base = patterns.scan(doc(self.values), True)['signatures'][0]
        mixed = list(self.values)
        mixed[0] = mixed[0] + ' ١٢.٥ １.５'
        self.assertEqual(patterns.scan(doc(mixed), True)['signatures'][0], base)


class CrossDocument(unittest.TestCase):
    def test_grouping_ignores_repeated_versions_without_second_document(self):
        import sqlite3
        from contextlib import closing
        from find_patterns import groups
        with closing(sqlite3.connect(':memory:')) as db:
            db.execute('CREATE TABLE hits(bag,seq,scope,pmc,version,pos,lines,total,diversity,term)')
            for pmc, version, bag, seq in [('A',1,'x','a'), ('A',2,'x','a'),
                                           ('A',1,'y','b'), ('B',1,'y','b'), ('C',1,'y','c')]:
                db.execute('INSERT INTO hits VALUES (?,?,?,?,?,?,?,?,?,?)',
                           (bag,seq,'direct',pmc,version,1,10,40,30,0))
            matches = list(groups(db))
            self.assertEqual([(r[0],r[1],r[-2]) for r in matches], [('y',3,2),('y',3,2),('y',3,1)])

    def test_retrieval_backfill_is_bound_to_the_original_file(self):
        from find_patterns import validated
        row = dict(pmcid='PMC1', version='1', sha256='old', status='parsed', tables='0')
        original = dict(row, version=1)
        recovered = {('PMC1',1):dict(sha256='new',source_hash='old',status='version_content_changed')}
        self.assertEqual(validated(row,original,recovered),('version_content_changed',None))
        recovered['PMC1',1]['status'] = 'matched'
        with self.assertRaises(ValueError):
            validated(row,original,recovered)
        recovered['PMC1',1].update(sha256='old',patterns=patterns.scan(ET.fromstring('<article/>'),True))
        self.assertEqual(validated(row,original,recovered)[0],'checked')
        row['tables'] = '1'
        with self.assertRaises(ValueError):
            validated(row,original,recovered)
