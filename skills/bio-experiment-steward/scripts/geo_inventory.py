"""Inspect GEO suppl and matrix directory pages without downloading data files."""
import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = 'https://ftp.ncbi.nlm.nih.gov/geo/series'
UNITS = {unit: 1024 ** index for index, unit in enumerate('KMGT', start=1)}


def series_path(gse):
    gse = gse.strip().upper()
    if not re.fullmatch(r'GSE[1-9][0-9]*', gse):
        raise ValueError('Expected a GEO series accession, e.g. GSE12345')
    digits = gse[3:]
    return 'GSE' + digits[:-3] + 'nnn/' + gse


def parse_listing(text, base_url):
    blocks = re.findall(r'<pre\b[^>]*>(.*?)</pre>', text, flags=re.I | re.S)
    rows = [line for block in blocks for line in block.splitlines()]
    if not blocks:
        rows = re.findall(r'<tr\b[^>]*>(.*?)</tr>', text, flags=re.I | re.S)
    result = {}
    for row in rows:
        links = list(re.finditer(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', row, re.I | re.S))
        for match in links:
            href = html.unescape(match.group(1))
            parsed = urllib.parse.urlsplit(href)
            if parsed.scheme or parsed.netloc or href.startswith(('/', '?', '#')) or href.endswith('/'):
                continue
            # Only direct directory children, never parent/navigation links.
            decoded = urllib.parse.unquote(parsed.path)
            if not decoded or '/' in decoded or '\\' in decoded or decoded in ('.', '..'):
                continue
            tail = html.unescape(re.sub(r'<[^>]+>', ' ', row[match.end():])).strip()
            size = re.search(r'(\d+(?:\.\d+)?)\s*([KMGT])?\s*$', tail, re.I)
            nbytes, approximate = None, False
            if size:
                unit = size.group(2)
                approximate = unit is not None
                nbytes = int(float(size.group(1)) * (UNITS[unit.upper()] if unit else 1))
            url = urllib.parse.urljoin(base_url, href)
            result[url] = {'name': decoded, 'url': url, 'bytes': nbytes,
                           'size_is_approximate': approximate}
    return sorted(result.values(), key=lambda item: item['name'])


def fetch(url, timeout):
    request = urllib.request.Request(url, headers={'User-Agent': 'bio-experiment-steward/0.1'})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        limit = 4 * 1024 * 1024
        data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError('Directory page exceeded 4 MiB; inspect manually')
        return data.decode('utf-8', errors='replace')


def inventory(gse, timeout=20):
    rel = series_path(gse)
    sections, errors = {}, []
    for section in ('suppl', 'matrix'):
        url = BASE + '/' + rel + '/' + section + '/'
        try:
            entries = parse_listing(fetch(url, timeout), url)
            sections[section] = {'url': url, 'status': 'listed', 'files': entries}
        except urllib.error.HTTPError as exc:
            status = 'absent' if exc.code == 404 else 'error'
            sections[section] = {'url': url, 'status': status, 'files': []}
            if status == 'error':
                errors.append({'section': section, 'error': str(exc)})
        except (OSError, ValueError) as exc:
            sections[section] = {'url': url, 'status': 'error', 'files': []}
            errors.append({'section': section, 'error': str(exc)})
    files = [f for section in sections.values() for f in section['files']]
    return {'gse': gse.strip().upper(), 'sections': sections, 'file_count': len(files),
            'known_bytes_estimate': sum(f['bytes'] or 0 for f in files),
            'unknown_size_count': sum(f['bytes'] is None for f in files),
            'errors': errors, 'data_files_downloaded': 0}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('gse')
    ap.add_argument('--max-gb', type=float, default=2, help='Advisory combined size budget in GiB')
    ap.add_argument('--timeout', type=float, default=20)
    args = ap.parse_args()
    try:
        if args.max_gb <= 0 or args.timeout <= 0:
            raise ValueError('Budget and timeout must be positive')
        result = inventory(args.gse, args.timeout)
        result['over_budget'] = result['known_bytes_estimate'] > args.max_gb * 1024 ** 3
        result['budget_gib'] = args.max_gb
        result['status'] = 'ok' if not result['errors'] and result['file_count'] else 'incomplete'
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result['status'] == 'ok' else 1
    except (ValueError, OSError) as exc:
        print(json.dumps({'error': str(exc)}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
