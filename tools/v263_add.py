#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.3 — 김치 31종 추가 · '파티' 음식을 '디저트'로 옮김 · 김치 사진 반영

  python3 tools/v263_add.py           (미리보기)
  python3 tools/v263_add.py apply     (data/recipes.json + assets/images 반영)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'v263'))
sys.path.insert(0, os.path.join(HERE, 'v260'))
ROOT = os.path.dirname(HERE)
APPLY = 'apply' in sys.argv

import kimchi_a, kimchi_b, kimchi_c  # noqa: E402

ROWS = kimchi_a.ROWS + kimchi_b.ROWS + kimchi_c.ROWS

# 김치 id → .cache_v263/pool/<번호>.jpg (위키미디어 커먼즈에서 고른 사진)
PHOTO = {
    'po-gi-kimchi': '13', 'baechu-geotjeori': '20', 'bomdong-geotjeori': '21',
    'albaeji-geotjeori': '03', 'chonggak-kimchi': '23', 'yeolmu-kimchi': '26',
    'yeolmu-mul-kimchi': '25', 'eolgari-kimchi': '04', 'pa-kimchi': '28',
    'daepa-kimchi': '29', 'gat-kimchi': '30', 'seokbakji': '51',
    'nabak-kimchi': '32', 'dongchimi': '33', 'baek-kimchi': '35',
    'mu-kimchi': '50', 'baechu-mul-kimchi': '65', 'gimjang-kimchi': '61',
    'oi-sobagi': '38', 'oi-kimchi': '41', 'buchu-kimchi': '42',
    'buchu-geotjeori': '22', 'bossam-kimchi': '43', 'yangbaechu-kimchi': '05',
    'godeulppaegi-kimchi': '45', 'kkaennip-kimchi': '47', 'gaji-kimchi': '49',
    'silbi-kimchi': '01', 'eonam-geotjeori': '07', 'chuchu-po-kimchi': '10',
    'ttakdaki-kimchi': '02',
}


def crop900(src, dst):
    from PIL import Image, ImageOps
    im = Image.open(src).convert('RGB')
    im = ImageOps.fit(im, (900, 900), method=Image.LANCZOS, centering=(0.5, 0.5))
    im.save(dst, 'JPEG', quality=84, optimize=True, progressive=True)


def main():
    pool = json.load(open(os.path.join(ROOT, '.tmp_v263/pool_meta.json'), encoding='utf-8'))
    path = os.path.join(ROOT, 'data/recipes.json')
    d = json.load(open(path, encoding='utf-8'))
    by_id = {r['id']: r for r in d['recipes']}
    rank = max(r.get('rank') or 0 for r in d['recipes'])

    photo_meta = {}
    added = updated = 0
    for r in ROWS:
        rid = r['id']
        it = pool[PHOTO[rid]]
        src = os.path.join(ROOT, '.cache_v263/pool', PHOTO[rid] + '.jpg')
        if not os.path.exists(src):
            print('!! 사진 없음', rid, src)
            continue
        photo = {
            'source': 'Wikimedia Commons',
            'artist': it['artist'] or 'Wikimedia Commons',
            'license': it['license'] or 'CC BY',
            'page': it['page'],
        }
        photo_meta[rid] = photo
        if APPLY:
            crop900(src, os.path.join(ROOT, 'assets/images', rid + '.jpg'))
        body = {k: v for k, v in r.items() if k not in ('q', 'commons_cat')}
        body['photo'] = photo
        if rid in by_id:
            old = by_id[rid]
            body['rank'] = old.get('rank', rank)
            body.pop('videos', None)
            old.clear()
            old.update(body)
            updated += 1
        else:
            rank += 1
            body['rank'] = rank
            d['recipes'].append(body)
            added += 1

    # ── '파티' → '디저트' 이동 (깍두기는 김치로) ─────────────────
    moved = []
    for r in d['recipes']:
        cats = r.get('cats') or []
        if '파티' not in cats:
            continue
        keep = [c for c in cats if c != '파티']
        if r['id'] in ('kkakdugi',):
            new = ['김치'] + [c for c in keep if c != '김치']
        else:
            new = keep + ['디저트']
        seen = []
        for c in new:
            if c not in seen:
                seen.append(c)
        r['cats'] = seen
        moved.append((r['id'], cats, seen, r.get('party')))

    d['meta']['version'] = '2.6.3'
    d['meta']['updated'] = '2026-11-30'

    print('신규 %d · 갱신 %d · 총 %d' % (added, updated, len(d['recipes'])))
    print('사진 %d장' % len(photo_meta))
    print('디저트로 옮긴 파티 음식 %d개' % len(moved))
    for m in moved:
        print('   %-26s %s → %s  party=%s' % (m[0], m[1], m[2], m[3]))

    import collections
    c = collections.Counter()
    for r in d['recipes']:
        for x in r.get('cats') or []:
            c[x] += 1
    for k in ['메인요리', '밥', '국', '찌개', '반찬', '면', '비밀', '비법소스', '김치', '디저트', '베이커리', '세계요리']:
        if c[k]:
            print('  %-5s %d' % (k, c[k]))
    print('  파티(남아 있으면 문제)', c['파티'])
    subs = collections.Counter()
    for r in d['recipes']:
        if '디저트' in (r.get('cats') or []):
            for p in r.get('party') or []:
                subs[p] += 1
    print('  디저트 소분류', dict(subs))

    if APPLY:
        json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        json.dump(photo_meta, open(os.path.join(ROOT, '.tmp_v263/photo_meta.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('saved', path)
    miss = [r['id'] for r in ROWS if not os.path.exists(os.path.join(ROOT, r['image']))]
    if APPLY:
        print('이미지 없는 김치:', miss)


if __name__ == '__main__':
    main()
