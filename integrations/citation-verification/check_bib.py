"""Read-only bibliography metadata audit with a pinned optional upstream verifier."""
import argparse
import importlib.util
import json
import sys
import urllib.error
from pathlib import Path


def verifier():
    path = Path(__file__).resolve().parent / 'upstream/verify_citations.py'
    spec = importlib.util.spec_from_file_location('pinned_citation_verifier', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def audit(text, upstream):
    entries = upstream.parse_bib(text)
    if not entries:
        raise ValueError('No bibliography entries parsed; zero checks is not success')
    results = []
    for entry in entries:
        missing = [key for key in ('title', 'author', 'year') if not entry.get(key, '').strip()]
        if missing:
            results.append({'key': entry.get('_key'), 'status': 'incomplete-entry', 'missing': missing})
            continue
        try:
            results.append(upstream.check_entry(entry))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
            results.append({'key': entry.get('_key'), 'status': 'error', 'problems': [str(exc)]})
    return {'checked': len(results), 'results': results,
            'needs_attention': sum(r['status'] not in ('verified', 'found-add-doi') for r in results),
            'claim_support_verified': False,
            'scope': 'Bibliographic metadata only; no full-text claim entailment. '
                     'Upstream permits a one-year difference and uses fuzzy title matching; review exact differences.'}


def output_path(path, input_path):
    path = path.resolve()
    if path == input_path.resolve() or path.exists():
        raise ValueError('Output must be a new file, separate from the input')
    parts = [part.lower() for part in path.parts]
    if any(parts[i:i + 2] == ['data', 'raw'] for i in range(len(parts) - 1)):
        raise ValueError('Output cannot be written under data/raw')
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('bib', type=Path)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    try:
        out = output_path(args.output, args.bib)
        result = audit(args.bib.read_text(encoding='utf-8-sig'), verifier())
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
        print(json.dumps({'checked': result['checked'], 'needs_attention': result['needs_attention'],
                          'claim_support_verified': False}, ensure_ascii=False))
        return 1 if result['needs_attention'] else 0
    except (OSError, ValueError) as exc:
        print(json.dumps({'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
