"""Synthetic fixtures only, independent of any real property."""
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from tools import seo_opportunities as seo

HEADER = 'Top queries,Clicks,Impressions,CTR,Position\n'


class OpportunitiesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name) / 'sample.csv'

    def analyze(self, content, **kwargs):
        self.file.write_text(content, encoding='utf-8-sig')
        return seo.analyze(self.file, **kwargs)

    def test_inclusive_and_ctr(self):
        out = self.analyze(HEADER + 'a,3,30,1%,4\nb,0,50,0%,20\nc,2,70,0%,20.1\n')
        self.assertEqual([x['query'] for x in out['opportunities']], ['b', 'a'])
        self.assertEqual(out['opportunities'][1]['ctr_pct'], 10)
        self.assertEqual(out['counts']['other'], 1)

    def test_weak_and_custom(self):
        s = HEADER + 'a,0,29,0%,5\n'
        self.assertEqual(self.analyze(s)['counts']['weak'], 1)
        self.assertEqual(self.analyze(s, minimum=20, low=6)['counts']['other'], 1)

    def test_persian(self):
        r = self.analyze('عبارت‌های جستجو;کلیک‌ها;نمایش‌ها;میانگین جایگاه\nكيان‌كالا;٥;۱٬۰۰۰;۷٫۵\n',
                         brand=r'کیان ?کالا')
        self.assertEqual(r['brand'][0]['impressions'], 1000)
        self.assertEqual(r['brand'][0]['position'], 7.5)

    def test_zip_skips_independent_pages(self):
        with zipfile.ZipFile(self.file, 'w') as archive:
            archive.writestr('Pages.csv', HEADER.replace('Top queries', 'Top pages') + 'page,1,39,0%,4\n')
            archive.writestr('Queries.csv', HEADER + 'shoe,1,39,0%,4\n')
        self.assertEqual(seo.analyze(self.file)['dimensions'], ['query'])

    def test_ambiguous_zip(self):
        with zipfile.ZipFile(self.file, 'w') as archive:
            for n in ('a.csv', 'b.csv'):
                archive.writestr(n, HEADER)
        with self.assertRaises(ValueError):
            seo.analyze(self.file)

    def test_zip_limit(self):
        with zipfile.ZipFile(self.file, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('a.csv', HEADER + 'a' * 10000)
        with patch.object(seo, 'MAX_BYTES', 500), self.assertRaises(ValueError):
            seo.analyze(self.file)

    def test_missing_position(self):
        with self.assertRaises(ValueError):
            self.analyze('query,clicks,impressions\na,0,10\n')

    def test_metrics_and_invalid_limits(self):
        for row in ('a,8,2,0%,6', 'b,0,2,0%,NaN', 'c,1,42,0%,Inf', 'a,1,0,0%,5', 'x,1'):
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.analyze(HEADER + row)
        with self.assertRaises(ValueError):
            self.analyze(HEADER, high=3)

    def test_multidimensional(self):
        out = self.analyze('Query\tpage\tcountry\tdevice\tclicks\timpressions\tposition\n'
                           'a\t/a\tIR\tmobile\t0\t60\t4,5\n'
                           'a\t/b\tIR\tdesktop\t1\t41\t10\n')
        self.assertEqual([r['page'] for r in out['opportunities']], ['/a', '/b'])
        self.assertEqual(out['opportunities'][0]['position'], 4.5)

    def test_duplicate_dimension_tuple_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate dimension tuple at line 3'):
            self.analyze(HEADER + 'a,0,40,0%,5\na,0,40,0%,5\n')

    def test_conflicting_metrics_same_tuple_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate dimension tuple at line 3'):
            self.analyze(HEADER + 'a,0,40,0%,5\na,1,50,2%,6\n')

    def test_distinct_exact_dimensions_preserved(self):
        out = self.analyze('query,page,date,clicks,impressions,position\n'
                           'a,/a,2026-01-01,0,40,5\n'
                           'a,/a,2026-01-02,0,40,5\n'
                           'a,/b,2026-01-01,0,40,5\n'
                           'A,/a,2026-01-01,0,40,5\n')
        self.assertEqual(out['counts']['opportunities'], 4)

    def test_private_summary(self):
        self.analyze(HEADER + '"private, example",0,30,0%,4\n')
        raw = subprocess.check_output([sys.executable, seo.__file__, self.file, '--counts-only'])
        self.assertNotIn(b'private', raw)
        self.assertEqual(json.loads(raw)['counts']['opportunities'], 1)
