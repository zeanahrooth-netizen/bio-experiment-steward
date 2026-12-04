import importlib.util
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

MODULE = Path(__file__).resolve().parents[1] / 'integrations/citation-verification/check_bib.py'
spec = importlib.util.spec_from_file_location('citation_bridge', MODULE)
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)


class CitationBridgeTests(unittest.TestCase):
    def setUp(self):
        self.upstream = bridge.verifier()
        self.bib = '@article{x,title={An example title},author={Example, A},year={2020},doi={10.1/example}}'

    def test_empty_input_is_not_success(self):
        with self.assertRaises(ValueError):
            bridge.audit('', self.upstream)

    def test_incomplete_entry_does_not_get_verified(self):
        with patch.object(self.upstream, 'check_entry') as lookup:
            report = bridge.audit('@article{x,doi={10.1/example}}', self.upstream)
        lookup.assert_not_called()
        self.assertEqual(report['results'][0]['status'], 'incomplete-entry')

    def test_metadata_match_never_certifies_claim_support(self):
        with patch.object(self.upstream, 'check_entry', return_value={'key': 'x', 'status': 'verified'}):
            report = bridge.audit(self.bib, self.upstream)
        self.assertEqual(report['needs_attention'], 0)
        self.assertFalse(report['claim_support_verified'])

    def test_upstream_detects_wrong_metadata(self):
        record = {'title': 'A different work entirely', 'year': 2015, 'first_author': 'other', 'notices': []}
        with patch.object(self.upstream, '_lookup_doi', return_value=record):
            report = bridge.audit(self.bib, self.upstream)
        self.assertEqual(report['results'][0]['status'], 'mismatch')

    def test_lookup_failure_is_error_not_fabrication(self):
        with patch.object(self.upstream, 'check_entry', side_effect=urllib.error.URLError('offline')):
            report = bridge.audit(self.bib, self.upstream)
        self.assertEqual(report['results'][0]['status'], 'error')

    def test_output_does_not_overwrite_or_enter_raw(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            inp = base / 'refs.bib'
            inp.write_text(self.bib, encoding='utf-8')
            for out in (inp, base / 'data/raw/report.json'):
                with self.assertRaises(ValueError):
                    bridge.output_path(out, inp)
            self.assertEqual(inp.read_text(encoding='utf-8'), self.bib)


if __name__ == '__main__':
    unittest.main()
