#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.0 신규 레시피 사진 수집 (위키미디어 커먼즈).

  python3 tools/v260_photos.py harvest     # 후보 수집 → .tmp_v260/cands.json
  python3 tools/v260_photos.py download    # 상위 3장 내려받기 → .cache_v260/
  python3 tools/v260_photos.py pick        # 규칙 1차 선택 → .tmp_v260/picks.json
  python3 tools/v260_photos.py apply       # assets/images/<id>.jpg (900x900) + photo_meta.json
  python3 tools/v260_photos.py sheet 0     # 검수용 접촉시트 → shots_v260/sheet0.png
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v260'))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, '.tmp_v260')
CACHE = os.path.join(ROOT, '.cache_v260')
IMG = os.path.join(ROOT, 'assets', 'images')
API = 'https://commons.wikimedia.org/w/api.php'
UA = 'samdung-3hap/2.6 (recipe app photo sourcing; contact: g898598@gmail.com)'
os.makedirs(TMP, exist_ok=True)
os.makedirs(CACHE, exist_ok=True)

BAD = re.compile(r'(logo|icon|map|diagram|sign|signboard|menu board|packag|label|carton|'
                 r'market|shop|store|restaurant interior|street|advert|poster|stamp|coin|'
                 r'illustration|drawing|painting|cartoon|nutrition|process|uncooked|'
                 r'living|person|hand|empty|plate only)', re.I)
GOOD_LIC = re.compile(r'(cc0|public domain|cc[ -]by|kogl|공공누리|attribution)', re.I)


def rows():
    mods = ['d1_stew', 'd2_guk', 'd3_bap', 'd4_banchan_myeon', 'd5_world',
            'd6_dessert', 'd7_bakery', 'd8_sauce', 'd9_party']
    out = []
    for m in mods:
        out += __import__(m).ROWS
    return out


def api(params):
    p = dict(params)
    p.setdefault('format', 'json')
    p.setdefault('formatversion', '2')
    url = API + '?' + urllib.parse.urlencode(p)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode('utf-8'))


def search(q, limit=8):
    try:
        d = api({'action': 'query', 'generator': 'search', 'gsrsearch': q + ' filetype:bitmap',
                 'gsrnamespace': 6, 'gsrlimit': limit, 'prop': 'imageinfo',
                 'iiprop': 'url|size|extmetadata', 'iiurlwidth': 1200})
    except Exception as e:
        print('  ! search fail', q, e)
        return []
    pgs = (d.get('query') or {}).get('pages') or []
    return pgs if isinstance(pgs, list) else list(pgs.values())


def meta(md, key):
    v = (md or {}).get(key)
    if not v:
        return ''
    return re.sub(r'<[^>]+>', '', str(v.get('value', ''))).strip()


def score(p, want):
    ii = p['imageinfo'][0]
    md = ii.get('extmetadata') or {}
    title = p['title'].replace('File:', '')
    w, h = ii.get('width', 0), ii.get('height', 0)
    if w < 650 or h < 420:
        return -99
    ar = w / max(h, 1)
    if ar < 0.65 or ar > 2.1:
        return -99
    lic = meta(md, 'LicenseShortName')
    if not GOOD_LIC.search(lic):
        return -99
    blob = ' '.join([title, meta(md, 'ImageDescription'), meta(md, 'Categories'), meta(md, 'Credit')])
    s = 0.0
    if BAD.search(blob):
        s -= 7
    if re.search(r'korean food|korea agro|한국농수산|kogl|공공누리', blob, re.I):
        s += 4
    for wd in want:
        if wd and len(wd) > 2 and wd.lower() in blob.lower():
            s += 3
    if w >= 1400:
        s += 3
    elif w >= 1000:
        s += 2
    elif w >= 800:
        s += 1
    else:
        s -= 1
    if 1.1 <= ar <= 1.5:
        s += 2
    elif 0.95 <= ar <= 1.7:
        s += 1
    else:
        s -= 1
    return s


def harvest():
    path = os.path.join(TMP, 'cands.json')
    out = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    rs = rows()
    for i, r in enumerate(rs, 1):
        rid = r['id']
        if rid in out and out[rid]:
            continue
        qs = [x.strip() for x in (r.get('q') or '').split(';') if x.strip()]
        want = [r['dish']] + qs
        seen, cands = set(), []
        for q in qs:
            for p in search(q):
                t = p['title']
                if t in seen or not p.get('imageinfo'):
                    continue
                seen.add(t)
                sc = score(p, want)
                if sc <= -20:
                    continue
                ii = p['imageinfo'][0]
                md = ii.get('extmetadata') or {}
                cands.append({
                    'title': t, 'score': sc,
                    'url': ii.get('url'), 'thumb': ii.get('thumburl') or ii.get('url'),
                    'w': ii.get('width'), 'h': ii.get('height'),
                    'license': meta(md, 'LicenseShortName'),
                    'artist': re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', meta(md, 'Artist'))).strip()[:60],
                    'page': ii.get('descriptionurl'),
                    'desc': meta(md, 'ImageDescription')[:200],
                })
        cands.sort(key=lambda x: -x['score'])
        out[rid] = cands[:6]
        print('[%3d/%d] %-24s %d cands  top=%s' % (i, len(rs), rid, len(cands),
                                                  cands[0]['title'][:50] if cands else '-'), flush=True)
        if i % 10 == 0:
            json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        time.sleep(0.1)
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('saved', path, sum(1 for v in out.values() if v), '/', len(rs))


def download():
    cands = json.load(open(os.path.join(TMP, 'cands.json'), encoding='utf-8'))
    n_ok = 0
    for r in rows():
        rid = r['id']
        for n, c in enumerate(cands.get(rid, [])[:6]):
            fn = os.path.join(CACHE, '%s__%d.jpg' % (rid, n))
            if os.path.exists(fn) and os.path.getsize(fn) > 8000:
                n_ok += 1
                continue
            url = c['thumb'] or c['url']
            try:
                req = urllib.request.Request(url, headers={'User-Agent': UA})
                with urllib.request.urlopen(req, timeout=60) as resp, open(fn, 'wb') as f:
                    f.write(resp.read())
                n_ok += 1
            except Exception as e:
                print('!!', rid, n, e)
    print('downloaded/cached', n_ok)


def pick():
    cands = json.load(open(os.path.join(TMP, 'cands.json'), encoding='utf-8'))
    picks = {}
    for r in rows():
        rid = r['id']
        best = None
        for n, c in enumerate(cands.get(rid, [])[:6]):
            if not os.path.exists(os.path.join(CACHE, '%s__%d.jpg' % (rid, n))):
                continue
            c = dict(c, idx=n)
            if best is None or c['score'] > best['score']:
                best = c
        picks[rid] = best
    json.dump(picks, open(os.path.join(TMP, 'picks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    miss = [k for k, v in picks.items() if not v]
    print('picked', len(picks) - len(miss), '/', len(picks), 'missing:', miss)


def crop900(src, dst):
    from PIL import Image, ImageOps
    im = Image.open(src).convert('RGB')
    im = ImageOps.fit(im, (900, 900), method=Image.LANCZOS, centering=(0.5, 0.5))
    im.save(dst, 'JPEG', quality=84, optimize=True, progressive=True)


def apply():
    picks = json.load(open(os.path.join(TMP, 'picks.json'), encoding='utf-8'))
    meta_out = {}
    bad = []
    for r in rows():
        rid = r['id']
        c = picks.get(rid)
        if not c:
            bad.append(rid)
            continue
        src = os.path.join(CACHE, '%s__%d.jpg' % (rid, c['idx']))
        crop900(src, os.path.join(IMG, rid + '.jpg'))
        meta_out[rid] = {
            'source': 'Wikimedia Commons',
            'artist': c['artist'] or 'Wikimedia Commons',
            'license': c['license'] or 'CC BY',
            'page': c['page'],
        }
    json.dump(meta_out, open(os.path.join(TMP, 'photo_meta.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('applied', len(meta_out), 'missing', bad)


def sheet(n, per=15, cols=3):
    from PIL import Image, ImageDraw, ImageFont
    picks = json.load(open(os.path.join(TMP, 'picks.json'), encoding='utf-8'))
    rs = rows()
    chunk = rs[n * per:(n + 1) * per]
    tw, th, lab = 200, 165, 30
    W = 210 + cols * (tw + 6)
    H = len(chunk) * (th + lab)
    sheet_img = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(sheet_img)
    try:
        f1 = ImageFont.truetype('/workspace/apps/samdung-3hap/assets/fonts/Pretendard-Bold.otf', 17)
        f2 = ImageFont.truetype('/workspace/apps/samdung-3hap/assets/fonts/Pretendard-Regular.otf', 13)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    for ri, r in enumerate(chunk):
        rid = r['id']
        y = ri * (th + lab)
        d.text((4, y + 6), r['dish'][:12], fill='black', font=f1)
        d.text((4, y + 26), rid[:26], fill='gray', font=f2)
        for n2 in range(cols):
            fn = os.path.join(CACHE, '%s__%d.jpg' % (rid, n2))
            x = 210 + n2 * (tw + 6)
            try:
                im = Image.open(fn).convert('RGB')
                im.thumbnail((tw - 4, th - 4))
                sheet_img.paste(im, (x + 2, y + 2))
            except Exception:
                d.text((x + 8, y + 40), 'none', fill='red', font=f2)
            d.rectangle([x, y, x + tw - 1, y + th - 1], outline='#bbbbbb')
            pick_i = (picks.get(rid) or {}).get('idx')
            mark = '★' if pick_i == n2 else ''
            d.text((x + 4, y + th + 2), '#%d %s' % (n2, mark), fill='#333', font=f2)
    out_dir = os.path.join(ROOT, 'shots_v260')
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, 'sheet%d.png' % n)
    sheet_img.save(out)
    print('saved', out, sheet_img.size)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'harvest'
    if cmd == 'harvest':
        harvest()
    elif cmd == 'download':
        download()
    elif cmd == 'pick':
        pick()
    elif cmd == 'apply':
        apply()
    elif cmd == 'sheet':
        sheet(int(sys.argv[2]))
