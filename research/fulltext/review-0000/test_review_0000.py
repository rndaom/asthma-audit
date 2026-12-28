#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE: Unit tests for research/fulltext/review-0000.

Validates strictly against committed repository CSVs (research/fulltext/direct/ and
research/discovery/pmc/) with zero local-data or cache-directory dependencies.
"""

import csv
import importlib.util
import pathlib
import tempfile
import unittest

RDIR = pathlib.Path(__file__).resolve().parent
CSV_PATH = RDIR / "adjudications.csv"
VALIDATE_PATH = RDIR / "scripts" / "validate.py"


def load_validate():
    spec = importlib.util.spec_from_file_location("review_0000_validate", VALIDATE_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestReview0000(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.val = load_validate()
        with CSV_PATH.open(newline="", encoding="utf-8-sig") as f:
            r = csv.DictReader(f)
            cls.fieldnames = r.fieldnames or []
            cls.rows = list(r)

    def test_exact_25_columns(self):
        self.assertEqual(len(self.val.COLS), 25)
        self.assertEqual(self.fieldnames, self.val.COLS)

    def test_exact_33_items_and_15_articles(self):
        self.assertEqual(len(self.rows), 33)
        articles = {(r["pmcid"], r["version"]) for r in self.rows}
        self.assertEqual(len(articles), 15)
        n_flags = sum(1 for r in self.rows if r["source_array"] == "flags")
        n_pairs = sum(1 for r in self.rows if r["source_array"] == "pairs")
        self.assertEqual((n_flags, n_pairs), (30, 3))

    def test_validate_closure_committed_csvs(self):
        errors, verdicts, n_art, disc = self.val.validate_adjudications(CSV_PATH)
        self.assertEqual(errors, [])
        self.assertEqual(n_art, 15)
        self.assertEqual(sum(verdicts.values()), 33)
        self.assertEqual(len(disc["versions"]), 15)
        self.assertEqual(disc["current"], {})

    def test_no_raw_files_outside_cache(self):
        cache_name = "scratch"
        bad = [
            str(p.relative_to(RDIR))
            for p in RDIR.rglob("*")
            if p.is_file() and cache_name not in p.parts and p.suffix.lower() in {".xml", ".pdf", ".png", ".jpg", ".gz", ".jsonl"}
        ]
        self.assertEqual(bad, [])

    def test_reject_mislinked_value(self):
        with tempfile.TemporaryDirectory() as d:
            modified = pathlib.Path(d)/"values.csv"
            with modified.open("w",newline="") as f:
                w = csv.DictWriter(f,fieldnames=self.fieldnames)
                w.writeheader()
                w.writerow(dict(self.rows[0],flagged_numbers="100|102|26.0"))
                w.writerows(self.rows[1:])
            errors,_,_,_ = self.val.validate_adjudications(modified)
            self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
