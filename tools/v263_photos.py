#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.3 · 김치 사진 수집 (v2.6.0 의 v260_photos.py 를 김치 목록으로 재사용)

  python3 tools/v263_photos.py harvest   # 후보 수집 → .tmp_v263/cands.json
  python3 tools/v263_photos.py download  # 후보 내려받기 → .cache_v263/
  python3 tools/v263_photos.py pick      # 규칙 1차 선택 → .tmp_v263/picks.json
  python3 tools/v263_photos.py apply     # assets/images/<id>.jpg (900x900) + photo_meta.json
  python3 tools/v263_photos.py sheet 0   # 검수용 접촉시트 → shots_v263/sheet0.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'v263'))

ROOT = os.path.dirname(HERE)
import v260_photos as V  # noqa: E402
from kimchi_photos import ROWS  # noqa: E402

V.ROOT = ROOT
V.TMP = os.path.join(ROOT, '.tmp_v263')
V.CACHE = os.path.join(ROOT, '.cache_v263')
V.IMG = os.path.join(ROOT, 'assets', 'images')
os.makedirs(V.TMP, exist_ok=True)
os.makedirs(V.CACHE, exist_ok=True)
V.rows = lambda: ROWS


def sheet(n, per=12, cols=3):
    """v260 의 sheet 는 경로가 .tmp_v260 으로 고정돼 있어 새로 쓴다."""
    import json
    from PIL import Image, ImageDraw, ImageFont
    picks = json.load(open(os.path.join(V.TMP, 'picks.json'), encoding='utf-8'))
    chunk = ROWS[n * per:(n + 1) * per]
    tw, th, lab = 210, 175, 26
    W = 150 + cols * (tw + 6)
    H = len(chunk) * (th + lab)
    im0 = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im0)
    try:
        f1 = ImageFont.truetype('/workspace/apps/samdung-3hap/assets/fonts/Pretendard-Bold.otf', 15)
        f2 = ImageFont.truetype('/workspace/apps/samdung-3hap/assets/fonts/Pretendard-Regular.otf', 12)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    for ri, r in enumerate(chunk):
        rid = r['id']
        y = ri * (th + lab)
        d.text((3, y + 4), r['dish'][:10], fill='black', font=f1)
        d.text((3, y + 22), rid[:18], fill='gray', font=f2)
        for n2 in range(cols):
            fn = os.path.join(V.CACHE, '%s__%d.jpg' % (rid, n2))
            x = 150 + n2 * (tw + 6)
            try:
                im = Image.open(fn).convert('RGB')
                im.thumbnail((tw - 4, th - 4))
                im0.paste(im, (x + 2, y + 2))
            except Exception:
                d.text((x + 8, y + 40), 'none', fill='red', font=f2)
            d.rectangle([x, y, x + tw - 1, y + th - 1], outline='#bbbbbb')
            pick_i = (picks.get(rid) or {}).get('idx')
            mark = '*PICK*' if pick_i == n2 else ''
            d.text((x + 4, y + th - 14), '#%d %s' % (n2, mark), fill='#c00', font=f2)
    out_dir = os.path.join(ROOT, 'shots_v263')
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, 'sheet%d.png' % n)
    im0.save(out)
    print('saved', out, im0.size)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'harvest'
    {'harvest': V.harvest, 'download': V.download, 'pick': V.pick,
     'apply': V.apply}.get(cmd, lambda: None)()
    if cmd == 'sheet':
        sheet(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
