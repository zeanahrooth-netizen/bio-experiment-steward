import gzip
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/bio-experiment-steward/scripts/cohort_overlap.py'
spec = importlib.util.spec_from_file_location('cohort_overlap', SCRIPT)
cohort = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cohort)


class CohortTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.left = self.root / 'left.csv'
        self.right = self.root / 'right.csv'

    def data(self, left, right):
        self.left.write_text('donor\n' + left, encoding='utf-8')
        self.right.write_text('subject\n' + right, encoding='utf-8')

    def compare(self, **kwargs):
        return cohort.compare(self.left, self.right, 'donor', 'subject', 'registry',
                              kwargs.pop('namespace', 'registry'), **kwargs)

    def test_repeated_libraries_count_as_one_shared_participant(self):
        self.data('001\n001\n002\n', '001\n003\n')
        r = self.compare()
        self.assertEqual(r['overlapping_unique_ids'], 1)
        self.assertEqual(r['left']['repeated_id_rows'], 1)
        self.assertEqual(r['overlap_fraction_left_known_ids'], 0.5)

    def test_id_case_and_leading_zeros_are_preserved(self):
        self.data('001\nAB\n A3 \n', '1\nab\nA3\n')
        self.assertEqual(self.compare()['overlapping_unique_ids'], 1)

    def test_no_match_does_not_prove_independence(self):
        self.data('A\n', 'B\n')
        r = self.compare()
        self.assertEqual(r['status'], 'no_overlap_observed')
        self.assertFalse(r['proves_independence'])

    def test_namespace_mismatch_is_indeterminate_even_if_strings_match(self):
        self.data('A\n', 'A\n')
        r = self.compare(namespace='other-registry')
        self.assertEqual(r['status'], 'indeterminate')
        self.assertIsNone(r['overlapping_unique_ids'])

    def test_missing_tokens_and_empty_input_are_indeterminate(self):
        self.data('A\nNA\n', 'B\n')
        self.assertEqual(self.compare(missing_tokens=['NA'])['status'], 'indeterminate')
        self.left.write_text('donor\n', encoding='utf-8')
        self.assertEqual(self.compare()['status'], 'indeterminate')
        self.data('A\n""\n', 'B\n')
        self.assertEqual(self.compare()['left']['missing_id_rows'], 1)

    def test_gzip_bom_tsv_and_malformed_rows(self):
        path = self.root / 'meta.tsv.gz'
        with gzip.open(path, 'wt', encoding='utf-8-sig') as stream:
            stream.write('donor\tgroup\n001\tcase\n')
        ids, stats = cohort.read_ids(path, 'donor')
        self.assertEqual(ids['001'], 1)
        self.assertEqual(stats['rows'], 1)
        self.left.write_text('donor,group\nA,case,extra\n', encoding='utf-8')
        with self.assertRaises(ValueError):
            cohort.read_ids(self.left, 'donor')
        with self.assertRaises(ValueError):
            cohort.read_ids(path, 'absent')

    def test_cli_exit_codes_no_identifiers_or_file_mutations(self):
        for right, expected in [('SECRET_A\n', 1), ('SECRET_B\n', 0), ('""\n', 2)]:
            self.data('SECRET_A\n', right)
            before = [self.left.read_bytes(), self.right.read_bytes()]
            run = subprocess.run([sys.executable, str(SCRIPT), '--left', str(self.left),
                                  '--right', str(self.right), '--left-id', 'donor', '--right-id', 'subject',
                                  '--left-namespace', 'registry', '--right-namespace', 'registry'],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, expected, run.stderr)
            self.assertNotIn('SECRET_', run.stdout + run.stderr)
            self.assertIn('status', json.loads(run.stdout))
            self.assertEqual(before, [self.left.read_bytes(), self.right.read_bytes()])


if __name__ == '__main__':
    unittest.main()
