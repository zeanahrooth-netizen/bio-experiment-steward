"""Behavior checks on synthetic files only; no project data or network needed."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills' / 'bio-experiment-steward' / 'scripts'


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load('experiment_ledger')
geo = load('geo_inventory')


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        ledger.initialize(self.root)

    def test_init_is_idempotent_and_preserves_notes_and_raw(self):
        note = self.root / 'tasks/HANDOVER.md'
        note.write_bytes(b'custom notes')
        raw = self.root / 'data/raw/input.tsv'
        raw.write_bytes(b'raw counts')
        self.assertEqual(ledger.initialize(self.root)['created'], [])
        self.assertEqual(note.read_bytes(), b'custom notes')
        self.assertEqual(raw.read_bytes(), b'raw counts')

    def make_manifest(self):
        raw = self.root / 'data/raw/input.tsv'
        raw.write_bytes(b'123')
        out = self.root / 'results/run.json'
        ledger.record(self.root, out, ['data/raw/input.tsv'], [], [7], [], 'example', 0.2)
        return raw, out

    def test_verify_detects_same_size_changes_and_missing_files(self):
        raw, out = self.make_manifest()
        self.assertTrue(ledger.verify(self.root, out)['ok'])
        raw.write_bytes(b'321')
        self.assertEqual(ledger.verify(self.root, out)['failures'][0]['reason'], 'changed')
        raw.unlink()
        self.assertEqual(ledger.verify(self.root, out)['failures'][0]['reason'], 'missing')

    def test_no_overwrite_self_reference_or_raw_output(self):
        raw, out = self.make_manifest()
        with self.assertRaises(FileExistsError):
            ledger.record(self.root, out, ['data/raw/input.tsv'], [], [], [], 'x')
        with self.assertRaises(ValueError):
            ledger.record(self.root, raw, ['data/raw/input.tsv'], [], [], [], 'x')
        with self.assertRaises(ValueError):
            ledger.record(self.root, self.root / 'results/self.json', ['results/self.json'], [], [], [], 'x')
        self.assertEqual(raw.read_bytes(), b'123')

    def test_paths_are_portable_and_cannot_escape_root(self):
        _, out = self.make_manifest()
        data = json.loads(out.read_text(encoding='utf-8'))
        self.assertEqual(data['inputs'][0]['path'], 'data/raw/input.tsv')
        with self.assertRaises(ValueError):
            ledger.under(self.root, '../outside')


class GeoTests(unittest.TestCase):
    def test_bucket_and_validation(self):
        for accession, expected in [('GSE1', 'GSEnnn/GSE1'), ('GSE999', 'GSEnnn/GSE999'),
                                    ('GSE1000', 'GSE1nnn/GSE1000'), ('gse135893', 'GSE135nnn/GSE135893')]:
            self.assertEqual(geo.series_path(accession), expected)
        with self.assertRaises(ValueError):
            geo.series_path('GSE1/../../x')

    def test_pre_listing_unknown_sizes_and_navigation(self):
        page = '''<pre><a href="../">Parent Directory</a> -
<a href="matrix.gz">matrix.gz</a> 2026-01-01 12:00 1.5M
<a href="meta.tsv">meta.tsv</a> 2026-01-01 12:00 -
<a href="https://other.test/file">outside</a> 99
</pre>'''
        entries = geo.parse_listing(page, 'https://example.test/suppl/')
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0]['bytes'], 1572864)
        self.assertTrue(entries[0]['size_is_approximate'])
        self.assertIsNone(entries[1]['bytes'])

    def test_table_listing(self):
        page = '<table><tr><td><a href="sample.gz">sample.gz</a></td><td>2026-01-01</td><td>42</td></tr></table>'
        self.assertEqual(geo.parse_listing(page, 'https://example.test/')[0]['bytes'], 42)

    def test_both_directories_are_queried_and_failure_is_reported(self):
        def get(url, timeout):
            if '/matrix/' in url:
                raise HTTPError(url, 503, 'unavailable', {}, None)
            return '<pre><a href="input.gz">input.gz</a> 12</pre>'
        with patch.object(geo, 'fetch', side_effect=get) as request:
            result = geo.inventory('GSE1')
        self.assertEqual(request.call_count, 2)
        self.assertEqual(result['sections']['matrix']['status'], 'error')
        self.assertEqual(result['data_files_downloaded'], 0)
        self.assertEqual(len(result['errors']), 1)


if __name__ == '__main__':
    unittest.main()
