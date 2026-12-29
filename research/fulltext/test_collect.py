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

    def test_invalid_span_is_local_to_the_row(self):
        malformed = """<table-wrap><table>
          <tr><td colspan="NaN"/></tr>
          <tr><th colspan="NaN">t</th><th>p</th></tr>
          <tr><td>3.20</td><td>0.04</td></tr>
          <tr><th>t</th><td>2.00</td></tr>
          <tr><th>p</th><td colspan="0">0.03</td></tr>
          <tr><th colspan="2">t</th><td>1.20</td></tr>
          <tr><th>p</th><td colspan="2">0.18</td></tr>
          <tr><th colspan="2">Group</th><th>t</th><th colspan="2">p</th></tr>
          <tr><td>A</td><td>B</td><td>1.21</td><td>0.25</td><td>NS</td></tr>
        </table></table-wrap>"""
        raw = article(TABLE.replace('</body>', malformed + '</body>'))
        result = collect.analyze("PMC90210", raw)
        self.assertNotIn('errors', result)
        self.assertEqual([pair[:6] for pair in result['pairs']], [
            [1, 2, 1, 'across', '1.00', '0.001'],
            [2, 9, 3, 'across', '1.21', '0.25']])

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
