"""Read-only ID overlap check for two CSV/TSV(.gz) metadata tables; stdlib only."""
import argparse
import csv
import gzip
import json
import sys
from collections import Counter
from pathlib import Path


def read_ids(path, column, delimiter=None, missing_tokens=()):
    path = Path(path)
    suffixes = [s.lower() for s in path.suffixes]
    sep = delimiter or ('\t' if '.tsv' in suffixes else ',')
    opener = gzip.open if suffixes and suffixes[-1] == '.gz' else open
    ids = Counter()
    rows = missing = 0
    missing_set = {'', *missing_tokens}
    with opener(path, 'rt', encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, delimiter=sep)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError('Missing or duplicate column headers')
        if column not in reader.fieldnames:
            raise ValueError('ID column is absent: ' + column)
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError('Malformed metadata row at line ' + str(reader.line_num))
            value = row[column].strip()
            rows += 1
            if value in missing_set:
                missing += 1
            else:
                ids[value] += 1
    return ids, {'rows': rows, 'unique_ids': len(ids), 'missing_id_rows': missing,
                 'repeated_id_rows': sum(count - 1 for count in ids.values())}


def compare(left, right, left_column, right_column, left_namespace, right_namespace,
            delimiter=None, missing_tokens=()):
    if not left_namespace.strip() or not right_namespace.strip():
        raise ValueError('A documented ID namespace is required for each table')
    a, a_stats = read_ids(left, left_column, delimiter, missing_tokens)
    b, b_stats = read_ids(right, right_column, delimiter, missing_tokens)
    comparable = left_namespace == right_namespace
    overlap = len(a.keys() & b.keys()) if comparable else None
    incomplete = not comparable or not a or not b or a_stats['missing_id_rows'] or b_stats['missing_id_rows']
    status = 'overlap_detected' if overlap else ('indeterminate' if incomplete else 'no_overlap_observed')
    return {
        'status': status, 'left': a_stats, 'right': b_stats,
        'namespaces_comparable': comparable, 'overlapping_unique_ids': overlap,
        'overlap_fraction_left_known_ids': overlap / len(a) if comparable and a else None,
        'overlap_fraction_right_known_ids': overlap / len(b) if comparable and b else None,
        'coverage_complete': not bool(incomplete),
        'proves_independence': False,
        'normalization': 'outer whitespace only; case, zero prefixes and suffixes preserved',
        'note': 'No ID values are emitted. Shared namespace is user-declared and must be verified; '
                'different accession IDs or no observed match cannot prove independent participants.',
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--left', type=Path, required=True)
    ap.add_argument('--right', type=Path, required=True)
    ap.add_argument('--left-id', required=True)
    ap.add_argument('--right-id', required=True)
    ap.add_argument('--left-namespace', required=True, help='Documented participant ID system, not GSE name')
    ap.add_argument('--right-namespace', required=True)
    ap.add_argument('--delimiter', choices=('comma', 'tab'))
    ap.add_argument('--missing-token', action='append', default=[], help='Additional exact missing markers, e.g. NA')
    args = ap.parse_args()
    try:
        sep = {'comma': ',', 'tab': '\t'}.get(args.delimiter)
        result = compare(args.left, args.right, args.left_id, args.right_id,
                         args.left_namespace, args.right_namespace, sep, args.missing_token)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return {'no_overlap_observed': 0, 'overlap_detected': 1, 'indeterminate': 2}[result['status']]
    except (OSError, ValueError, csv.Error, UnicodeError) as exc:
        print(json.dumps({'status': 'input_error', 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
