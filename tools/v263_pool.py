#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.3 · 김치 사진 후보 풀 — 고른 위키미디어 파일을 내려받아 접촉시트로 눈으로 본다.

  python3 tools/v263_pool.py fetch     # POOL 내려받기 → .cache_v263/pool/
  python3 tools/v263_pool.py sheet 0   # 12장씩 접촉시트 → shots_v263/pool0.png
"""
import json
import os
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v260_photos as V  # noqa: E402

ROOT = os.path.dirname(HERE)
CACHE = os.path.join(ROOT, '.cache_v263', 'pool')
META = os.path.join(ROOT, '.tmp_v263', 'pool_meta.json')
os.makedirs(CACHE, exist_ok=True)

POOL = [
    'File:Korean Cabbage Kimchi.jpg',
    'File:Baechu kimchi.jpg',
    'File:Baechu-gimchi.jpg',
    'File:Baechu-gimchi 1.jpg',
    'File:Korean Kimchi.jpg',
    'File:Kimchi (25691001490).jpg',
    'File:Kimchi20210428.jpg',
    'File:Kimči.jpg',
    'File:Super-kimchee.jpg',
    'File:Kimchi - Flickr - johl.jpg',
    'File:Banchan and kimchi bowl 01.jpg',
    'File:Banchan and kimchi bowl 02.jpg',
    'File:Korean cuisine-Kimchi-08.jpg',
    'File:Korean cuisine-Kimchi-10.jpg',
    'File:Korean cuisine-Banchan-Kimchi-01.jpg',
    'File:Various kimchi.jpg',
    'File:Five different Kimchi.jpg',
    'File:Four different kimchi.jpg',
    'File:Korean cuisine-Various kimchi-01.jpg',
    'File:Geotjeori.jpg',
    'File:Korean style salad geotjeoli and dongchimi kimchi.jpg',
    'File:Buchu-geotjeori.jpg',
    'File:Korean cuisine-Chonggak kimchi-01.jpg',
    'File:Chonggakkimchi (chonggak radish kimchi).jpg',
    'File:Yeolmu Kimchi.jpg',
    'File:Yeolmu-gimchi.jpg',
    'File:Yeolmukimchi 3.jpg',
    'File:Pa-gimchi.jpg',
    'File:Scallion kimchi.jpg',
    'File:Gat-gimchi.jpg',
    'File:Gat-gimchi 2.jpg',
    'File:Korean cuisine-Nabak kimchi-01.jpg',
    'File:Korean-Dongchimi-01.jpg',
    'File:Korean.cuisine-Dongchimi-01.jpg',
    'File:Baek-gimchi.jpg',
    'File:Baek-gimchi 1.jpg',
    'File:Triple White Kimchi 04.jpg',
    'File:Korean.cuisine-Kimchi-Oisobaki-02.jpg',
    'File:Oi kimchi by niceness.jpg',
    'File:Cucumber kimchi (oi kimchi) (8580757490).jpg',
    'File:Korean cuisine-Oi kimchi-01.jpg',
    'File:Korean.cuisine-Buchu kimchi-01.jpg',
    'File:보쌈김치 - Bossam kimchi.jpg',
    'File:Bossam-kimchi 2.jpg',
    'File:Godeulppaegi-gimchi.jpg',
    'File:Godeulppaegi-kimchi.jpg',
    'File:Kkaennip-kimchi.jpg',
    'File:Kongnip-gimchi.jpg',
    'File:Gaji-gimchi.jpg',
    'File:Korean.food-kkakdugi-01.jpg',
    'File:Kkakdugi 1.jpg',
    'File:Kimchee (radish?).jpg',
    'File:Korean food-Packed kimchi-01.jpg',
    'File:Kimchi in jar.jpg',
    'File:Kimchi in a crock.JPG',
    'File:Jarre à kimchi - Corée du sud.JPG',
    'File:Lotus root water kimchee.jpg',
    'File:Korean.cuisine-Lotus.root.water.kimchi.jpg',
    'File:양배추김치의 재료.jpg',
    'File:소금에 절인 양배추.jpg',
    'File:김장.jpg',
    'File:Making Kimchi.jpg',
    'File:Bomdong cabbage.jpg',
    'File:Baechu-kimchi and kkaldugi.jpg',
    'File:Kimchi 김치 wooden bowl Fresh International Buffet Solaire Resort North3.jpg',
    'File:Handmade kimchi on skillet at Asian supermarket in New Jersey.jpg',
]


def info(title):
    d = V.api({'action': 'query', 'titles': title, 'prop': 'imageinfo',
               'iiprop': 'url|size|extmetadata', 'iiurlwidth': 1200})
    pages = (d.get('query') or {}).get('pages') or []
    if isinstance(pages, dict):
        pages = list(pages.values())
    if not pages or not pages[0].get('imageinfo'):
        return None
    ii = pages[0]['imageinfo'][0]
    md = ii.get('extmetadata') or {}
    return {
        'title': title,
        'url': ii.get('thumburl') or ii.get('url'),
        'w': ii.get('width'), 'h': ii.get('height'),
        'license': V.meta(md, 'LicenseShortName'),
        'artist': V.meta(md, 'Artist'),
        'page': ii.get('descriptionurl'),
        'desc': V.meta(md, 'ImageDescription')[:160],
        'date': V.meta(md, 'DateTimeOriginal') or V.meta(md, 'DateTime'),
    }


def fetch():
    meta = {}
    for i, t in enumerate(POOL, 1):
        fn = os.path.join(CACHE, '%02d.jpg' % i)
        if os.path.exists(fn) and os.path.getsize(fn) > 8000 and os.path.exists(META):
            meta = json.load(open(META, encoding='utf-8'))
            continue
        it = info(t)
        if not it:
            print('!! not found', t)
            continue
        meta['%02d' % i] = it
        try:
            req = urllib.request.Request(it['url'], headers={'User-Agent': V.UA})
            with urllib.request.urlopen(req, timeout=60) as r, open(fn, 'wb') as f:
                f.write(r.read())
            print('%02d ok %-55s %-16s %s' % (i, t[:55], it['license'], (it['desc'] or '')[:40]))
        except Exception as e:
            print('!! dl', t, e)
        json.dump(meta, open(META, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(meta, open(META, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def sheet(n, per=12, cols=4):
    from PIL import Image, ImageDraw, ImageFont
    meta = json.load(open(META, encoding='utf-8'))
    keys = sorted(meta.keys())[n * per:(n + 1) * per]
    tw, th, lab = 240, 200, 30
    W = cols * (tw + 6)
    H = len(keys) * (th + lab)
    im0 = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im0)
    try:
        f1 = ImageFont.truetype('/workspace/apps/samdung-3hap/assets/fonts/Pretendard-Regular.otf', 12)
    except Exception:
        f1 = ImageFont.load_default()
    for ri, k in enumerate(keys):
        y = ri * (th + lab)
        x = 0
        fn = os.path.join(CACHE, k + '.jpg')
        try:
            im = Image.open(fn).convert('RGB')
            im.thumbnail((tw - 4, th - 4))
            im0.paste(im, (x + 2, y + 2))
        except Exception:
            d.text((x + 8, y + 40), 'none', fill='red', font=f1)
        d.rectangle([x, y, x + tw - 1, y + th - 1], outline='#bbb')
        d.text((x + 4, y + th + 2), '#%s %s' % (k, meta[k]['title'].replace('File:', '')[:38]), fill='black', font=f1)
        d.text((x + 4, y + th + 15), (meta[k]['license'] or '')[:28], fill='#666', font=f1)
    out_dir = os.path.join(ROOT, 'shots_v263')
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, 'pool%d.png' % n)
    im0.save(out)
    print('saved', out, im0.size)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'fetch'
    if cmd == 'fetch':
        fetch()
    elif cmd == 'sheet':
        sheet(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
