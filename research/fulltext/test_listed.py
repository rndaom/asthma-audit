from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import export
import listed
from test_export import RECORD


class VersionCoverage(unittest.TestCase):
    def test_reserve_even_future_broad_v1_and_only_covered_versions(self):
        row = dict(pmcid='PMC101', versions='2|3046|1', direct='', broad='Y')
        self.assertEqual(listed.missing(row, {('PMC101', 2)}), [3046])
        self.assertEqual(listed.missing(dict(row, direct='N', broad='N'), set()), [1, 2, 3046])
        self.assertEqual(listed.missing(dict(row, versions=''), set()), [])
        for bad in ['1|1', '0', '1|', 'v1', '01', '-4']:
            with self.assertRaises(ValueError):
                listed.missing(dict(row, versions=bad), set())

    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.folder = Path(work.name)
        self.file = dict(RECORD, version=319, part=0, date='2026-12-29T02:30:00+00:00')
        self.expected = [('PMC101',0,319),('PMC101',0,3046)]

    def test_nonaggregate_mask(self):
        pmc = 'PMC6600355'
        flag = dict(method='scales', rule='p_range', table=1, row=1, col=1, numbers=[999])
        item = dict(self.file, pmcid=pmc, checks=dict(self.file['checks'], scales=1), flags=[flag])
        with redirect_stdout(StringIO()):
            export.export_rows('broad', 1, self.folder, iter([item]), iter([(pmc, 0, 319)]))
        row, = listed.read_table(self.folder/'candidates.csv', export.DETAIL)
        self.assertEqual(row['numbers'], '[withheld]')
        self.assertTrue(listed.valid_candidate(row))
        self.assertFalse(listed.valid_candidate(dict(row, numbers='999')))
        self.assertFalse(listed.valid_candidate(dict(row, pmcid='PMC101')))

    def test_nonaggregate_fraction(self):
        for scope, pmc in [('listed-broad', 'PMC3137746'), ('broad', 'PMC7959453')]:
            with self.subTest(pmc=pmc):
                self.check_fraction_mask(scope, pmc)

    def check_fraction_mask(self, scope, pmc):
        flag = dict(method='aggregate_counts', rule='fraction_percent', table=1, row=1,
                    col=1, numbers=[999, 999, 999], detail='equal')
        item = dict(self.file, pmcid=pmc, checks=dict(self.file['checks'], aggregate_counts=1),
                    flags=[flag])
        with redirect_stdout(StringIO()):
            export.export_rows(scope, 1, self.folder, iter([item]), iter([(pmc, 0, 319)]))
        row, = listed.read_table(self.folder/'candidates.csv', export.DETAIL)
        self.assertEqual((row['numbers'], row['qualifier']), ('[withheld]', ''))
        self.assertTrue(listed.valid_candidate(row))
        self.assertFalse(listed.valid_candidate(dict(row, method='scales')))
        self.assertFalse(listed.valid_candidate(dict(row, numbers='999|999|999')))
        self.assertFalse(listed.valid_candidate(dict(row, qualifier='equal')))

    def test_nonaggregate_pair(self):
        pmc = 'PMC6258774'
        for direction in ('across', 'down'):
            pair = [1, 3, 2, direction, '0.843', '0.11', '0.3989488658', 1]
            self.expected = [(pmc, 0, 319)]
            self.exercise(dict(self.file, pmcid=pmc, pairs=[pair]))
            other, row = listed.read_table(self.folder/'candidates.csv', export.DETAIL)
            self.assertEqual(other['numbers'], '0.33|0.52|0.98')
            self.assertEqual((row['numbers'], row['qualifier']), ('[withheld]', ''))
            self.assertFalse(listed.valid_candidate(dict(row, numbers='|'.join(pair[4:7]))))
            self.assertFalse(listed.valid_candidate(dict(row, qualifier=direction)))
            self.assertFalse(listed.valid_candidate(dict(row, method='scales')))
            self.assertFalse(listed.valid_candidate(dict(row, pmcid='PMC101')))

    def exercise(self, value):
        with redirect_stdout(StringIO()):
            export.export_rows(self.folder.name, 1, self.folder, iter([value]), iter(self.expected))
            (self.folder/'checksums.sha256').write_text(listed.digests(self.folder))
            listed.verify(self.folder, iter(self.expected))

    def test_empty_method_subsets_and_mismatched_inventory(self):
        item = self.file
        self.exercise(dict(item, tables=0, checks={}, flags=[]))
        self.exercise(dict(pmcid=item['pmcid'], version=item['version'], part=item['part'],
                           date=item['date'], status='HTTP_404', attempts=['HTTP_404']))
        with self.assertRaises(ValueError):
            self.exercise(dict(item, version=1))

    def test_wrong_candidate_type_and_incomplete_line(self):
        self.exercise(self.file)
        path = self.folder/'candidates.csv'
        path.write_text(path.read_text().replace('0.33|', 'missing|'))
        (self.folder/'checksums.sha256').write_text(listed.digests(self.folder))
        with self.assertRaisesRegex(ValueError, 'Invalid candidate'):
            listed.verify(self.folder, iter(self.expected))
        cache = self.folder/'partial.jsonl'
        cache.write_text(json.dumps(self.file)+'\n{')
        # A fixed export may read a complete prefix while collection appends.
        with redirect_stdout(StringIO()):
            export.export_rows(self.folder.name, 1, self.folder, listed.cache_rows(cache), iter(self.expected))
        with self.assertRaisesRegex(ValueError, 'Incomplete cached row'):
            listed.check_prefix(cache, iter(self.expected))

    def test_changed_value_does_not_pass_a_count_check(self):
        self.exercise(self.file)
        path = self.folder/'candidates.csv'
        path.write_text(path.read_text().replace('0.33|', '0.34|'))
        with self.assertRaisesRegex(ValueError, 'content changed'):
            listed.verify(self.folder, iter(self.expected))
