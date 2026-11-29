#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.0 — 신규 레시피 162개를 data/recipes.json 에 반영한다.

    python3 tools/v260_apply.py [apply]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'v260'))
ROOT = os.path.dirname(HERE)

from dsl import Bad  # noqa
mods = ['d1_stew', 'd2_guk', 'd3_bap', 'd4_banchan_myeon', 'd5_world',
        'd6_dessert', 'd7_bakery', 'd8_sauce', 'd9_party']


def main():
    rows = []
    for m in mods:
        rows += __import__(m).ROWS
    meta_path = os.path.join(ROOT, '.tmp_v260/photo_meta.json')
    pmeta = json.load(open(meta_path, encoding='utf-8'))
    path = os.path.join(ROOT, 'data/recipes.json')
    d = json.load(open(path, encoding='utf-8'))
    by_id = {r['id']: r for r in d['recipes']}
    rank = max(r.get('rank') or 0 for r in d['recipes'])
    added = updated = 0
    for r in rows:
        rid = r['id']
        photo = pmeta.get(rid) or {'source': 'Wikimedia Commons', 'artist': 'Wikimedia Commons',
                                   'license': 'CC BY', 'page': ''}
        body = {k: v for k, v in r.items() if k not in ('q', 'commons_cat')}
        body['photo'] = photo
        if rid in by_id:
            old = by_id[rid]
            body['rank'] = old.get('rank', rank)
            old.clear()
            old.update(body)
            updated += 1
        else:
            rank += 1
            body['rank'] = rank
            d['recipes'].append(body)
            added += 1
    d['meta']['version'] = '2.6.0'
    d['meta']['updated'] = '2026-11-29'
    if 'apply' in sys.argv:
        json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('saved', path)
    print('added', added, 'updated', updated, 'total', len(d['recipes']))
    import collections
    c = collections.Counter()
    for r in d['recipes']:
        for x in r.get('cats') or []:
            c[x] += 1
    for k in ['세계요리', '메인요리', '국', '밥', '반찬', '면', '찌개', '디저트', '베이커리', '비법소스', '파티']:
        print('  %-5s %d' % (k, c[k]))
    miss = [r['id'] for r in rows if not os.path.exists(os.path.join(ROOT, r['image']))]
    print('missing image files:', miss)


if __name__ == '__main__':
    main()
