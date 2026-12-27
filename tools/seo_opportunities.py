#!/usr/bin/env python3
"""Offline, single-table Search Console triage. Never joins separate exports."""
import argparse
import csv
import io
import json
import math
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

MAX_BYTES = 16 * 1024 * 1024
ALIASES = {
    'query': ('query', 'queries', 'top queries', 'پرس و جو', 'پرس و جوهای برتر',
              'عبارت', 'عبارت جستجو', 'عبارت های جستجوی برتر', 'عبارت های جستجو',
              'جستجوهای برتر', 'پرسش های برتر', 'عبارات برتر'),
    'clicks': ('clicks', 'کلیک', 'کلیک ها', 'تعداد کلیک', 'تعداد کلیک ها'),
    'impressions': ('impressions', 'نمایش', 'نمایش ها', 'تعداد نمایش', 'تعداد نمایش ها'),
    'position': ('position', 'average position', 'avg position', 'رتبه', 'جایگاه',
                 'میانگین جایگاه', 'موقعیت', 'میانگین موقعیت', 'میانگین رتبه'),
    'page': ('page', 'url', 'صفحه', 'نشانی'),
    'country': ('country', 'کشور'), 'device': ('device', 'دستگاه'),
    'date': ('date', 'تاریخ'),
}
REQUIRED = {'query', 'clicks', 'impressions', 'position'}
MAP = str.maketrans('يكیى۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫', 'یکیی01234567890123456789.')


def normalize(value):
    value = unicodedata.normalize('NFKC', value).translate(MAP).casefold()
    value = value.replace('\u200c', ' ').replace('ـ', '')
    return ' '.join(''.join(c for c in value if unicodedata.category(c) not in ('Mn', 'Cf')).split())


def table(text):
    if not text.strip():
        return None
    line = text.splitlines()[0]
    delim = max(',;\t', key=line.count)
    reader = csv.reader(io.StringIO(text, newline=''), delimiter=delim, strict=True)
    names = [normalize(s) for s in next(reader)]
    columns = {}
    for key, aliases in ALIASES.items():
        matches = [i for i, name in enumerate(names) if name in aliases]
        if len(matches) > 1:
            raise ValueError('Ambiguous column headers')
        if matches:
            columns[key] = matches[0]
    if not REQUIRED <= columns.keys():
        return None
    return reader, columns, len(names)


def read_table(path):
    if path.stat().st_size > MAX_BYTES:
        raise ValueError('Input too large')
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            members = [i for i in archive.infolist() if i.filename.lower().endswith('.csv')]
            if len(members) > 64 or sum(i.file_size for i in members) > MAX_BYTES:
                raise ValueError('Archive too large')
            tables = [table(archive.read(i).decode('utf-8-sig')) for i in members]
    else:
        tables = [table(path.read_text(encoding='utf-8-sig'))]
    found = [t for t in tables if t is not None]
    if len(found) != 1:
        raise ValueError('Expected exactly one query table with clicks, impressions and position')
    return found[0]


def count(value):
    value = normalize(value)
    if not re.fullmatch(r'(?:[0-9]+|[0-9]{1,3}(?:[,٬][0-9]{3})+)', value):
        raise ValueError('Invalid count')
    return int(value.replace(',', '').replace('٬', ''))


def analyze(path, minimum=30, low=4, high=20, brand=None):
    if not (minimum >= 1 and 1 <= low <= high and math.isfinite(high)):
        raise ValueError('Invalid cutoffs')
    pattern = re.compile(brand, re.I) if brand else None
    reader, columns, width = read_table(Path(path))
    groups = {name: [] for name in ('opportunities', 'weak', 'other', 'brand')}
    dimensions = sorted(columns.keys() - {'clicks', 'impressions', 'position'})
    seen_dimensions = set()
    for row in reader:
        if not row:
            continue
        try:
            if len(row) != width:
                raise ValueError('Uneven row')
            item = {key: row[i].strip() for key, i in columns.items()}
            query = normalize(item['query'])
            clicks = count(item['clicks'])
            impressions = count(item['impressions'])
            pos = float(normalize(item['position']).replace(',', '.'))
            if not query or not 0 <= clicks <= impressions or not impressions or not (math.isfinite(pos) and pos >= 1):
                raise ValueError('Invalid metrics')
        except ValueError:
            raise ValueError(f'Check metrics or column count at line {reader.line_num}') from None
        # One row per exact supported dimension tuple; do not aggregate or normalize keys.
        dimension_tuple = tuple(item[key] for key in dimensions)
        if dimension_tuple in seen_dimensions:
            raise ValueError(f'Duplicate dimension tuple at line {reader.line_num}')
        seen_dimensions.add(dimension_tuple)
        item.update(clicks=clicks, impressions=impressions, position=pos,
                    ctr_pct=round(100 * clicks / impressions, 3))
        if pattern and pattern.search(query):
            key = 'brand'
        elif impressions < minimum:
            key = 'weak'
        elif low <= pos <= high:
            key = 'opportunities'
        else:
            key = 'other'
        groups[key].append(item)
    for value in groups.values():
        value.sort(key=lambda i: (-i['impressions'], i['position'], i['query']))
    return {'dimensions': dimensions,
            'brand_filter': bool(pattern), 'min_impressions': minimum, 'position_range': [low, high],
            'counts': {k: len(v) for k, v in groups.items()}, **groups}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--brand-regex', help='Trusted regex against normalized query text')
    parser.add_argument('--min-impressions', type=int, default=30)
    parser.add_argument('--min-position', type=float, default=4)
    parser.add_argument('--max-position', type=float, default=20)
    parser.add_argument('--counts-only', action='store_true', help='Suppress all row-level data')
    args = parser.parse_args()
    try:
        result = analyze(args.file, args.min_impressions, args.min_position,
                         args.max_position, args.brand_regex)
    except (OSError, ValueError, re.error, csv.Error, zipfile.BadZipFile, RuntimeError) as exc:
        parser.error(str(exc) if type(exc) is ValueError else 'Check file format, encoding and regex')
    if args.counts_only:
        for name in result['counts']:
            del result[name]
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + '\n').encode())


if __name__ == '__main__':
    main()
