"""Offline regression and export checks for the supplementary inventory."""
from collections import Counter
import csv
import unittest
from urllib.parse import urlsplit, parse_qs
from inventory import HERE, listing, classify


class InventoryTest(unittest.TestCase):
    def test_paginated_versions_and_archives(self):
        calls = []

        def page(url):
            params = parse_qs(urlsplit(url).query)
            self.assertEqual(params["prefix"], ["PMC123."])
            calls.append(params)
            names = ["PMC123.1/PMC123.1.pdf", "PMC123.1/a.jpg", "PMC123.1/extra.XLSX"]
            end = '<NextContinuationToken>a+b=</NextContinuationToken>'
            if "continuation-token" in params:
                self.assertEqual(params["continuation-token"], ["a+b="])
                names = ["PMC123.2/help.pdf", "PMC123.2/extra.xlsx.zip"]
                end = ""
            chunks = "".join(f"<Contents><Key>{v}</Key><Size>10</Size><LastModified>2026-12-28</LastModified></Contents>" for v in names)
            return f'<ListBucketResult xmlns="urn:example"><Prefix>PMC123.</Prefix><IsTruncated>{str(bool(end)).lower()}</IsTruncated>{chunks}{end}</ListBucketResult>'

        state, counts, objects = listing("PMC123", page)
        self.assertEqual(len(calls), 2)
        self.assertEqual(state, "listed")
        self.assertEqual(counts, dict(table=1, archive=1, primary=1, other=1, image=1))
        self.assertEqual([item[0] for item in objects], ["table", "other", "archive"])

    def test_reject_nearby_id_and_invalid_response(self):
        with self.assertRaises(ValueError):
            classify("PMC1234.1/extra.csv", "PMC123")
        with self.assertRaises(ValueError):
            listing("PMC123", lambda url: "<Error/>")
        state, _, _ = listing("PMC123", lambda url: "<ListBucketResult><Prefix>PMC123.</Prefix><IsTruncated>false</IsTruncated></ListBucketResult>")
        self.assertEqual(state, "empty_prefix")

    def test_export(self):
        if not (HERE / "objects.csv").exists():
            self.skipTest("no snapshot")
        n = Counter()
        keys = set()
        with (HERE / "objects.csv").open() as stream:
            for r in csv.DictReader(stream):
                key = r["key"]
                self.assertNotIn(key, keys)
                keys.add(key)
                self.assertEqual(classify(key, r["pmcid"]), r["type"])
                n[r["pmcid"], r["type"]] += 1
        records = set()
        with (HERE / "article-status.csv").open() as stream:
            for r in csv.DictReader(stream):
                self.assertNotIn(r["record"], records)
                records.add(r["record"])
                for kind, field in (("table", "table_files"), ("other", "other_objects"), ("archive", "archives")):
                    if r["status"] == "listed":
                        self.assertEqual(int(r[field]), n[r["pmcid"], kind])
                    else:
                        self.assertEqual(r[field], "")
        with (HERE / "journal-links.csv").open() as stream:
            for r in csv.DictReader(stream):
                self.assertIn(r["record"], records)


if __name__ == "__main__":
    unittest.main()
