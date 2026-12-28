import unittest
import collect

def article(body, name='Study', pmc='PMC90210'):
    root = f"""<article><front><article-meta>
      <article-id pub-id-type="pmcid">{pmc}</article-id>
      <title-group><article-title>{name}</article-title></title-group>
      </article-meta></front>{body}</article>"""
    return root.encode()

TABLE = """<body><table-wrap><table><tr><th>t</th><th>p</th></tr>
           <tr><td>1.00</td><td>0.001</td></tr></table></table-wrap></body>"""

class Integration(unittest.TestCase):
    def test_source_identity(self):
        self.assertEqual(collect.analyze("PMC23", article(TABLE))['status'],'id_conflict')
        self.assertEqual(collect.analyze("PMC23", b'<article/>')['status'],'missing_id')
        self.assertEqual(collect.analyze("PMC23", b'<!ENTITY x "test">')['status'],'xml_entity')

    def test_context(self):
        ref = '<back><ref-list><ref>Asthma research</ref></ref-list></back>'
        row = collect.analyze('PMC90210', article(TABLE+ref))
        self.assertEqual(row['mentions'], ['reference'])
        self.assertEqual(row['pairs'], collect.tests.summarize(article(TABLE))[1])
        self.assertEqual(row['pairs'][0][-1],1)
        self.assertNotIn('errors',row)

    def test_case_report(self):
        row = collect.analyze('PMC90210', article(TABLE,'Unusual asthma case report'))
        self.assertEqual(row['status'],'case_report_skipped')
        self.assertFalse(row['flags'])
        self.assertNotIn('pairs',row)

    def test_journal_tag_is_separate_from_mentions(self):
        data = article('<body/>').replace(b'<article>', b'<article article-type="correction">')
        row = collect.analyze('PMC90210', data)
        self.assertEqual(row['article_type'], 'correction')
        self.assertEqual(row['mentions'], [])

    def test_unsafe_fields(self):
        flag = dict(table=1,row=2,col=1,rule='interval',numbers=[1.2])
        for invalid in (dict(detail='text from an article'),dict(text='extra'),
                        dict(numbers=[float('nan')]),dict(table=3)):
            with self.assertRaises(ValueError):
                collect.verify_flags(1,[dict(flag, **invalid)],1)
