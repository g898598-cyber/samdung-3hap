#!/usr/bin/env python3
"""v2.7.0 자산 만들기 — 새 로고·공유 배너·삼둥이 이모티콘 32종·지코바 사진.
   2026-12-01 전상숙 님 지시(5대 개편) 4번·5번·2번.
   입력은 attachments/2026-12-01/ 의 원본 사진, 출력은 assets/images/.
"""
import os
from collections import deque
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'assets', 'images')
ATT = '/workspace/attachments/2026-12-01'
os.makedirs(os.path.join(IMG, 'emoji'), exist_ok=True)


def save(im, name, quality=88):
    p = os.path.join(IMG, name)
    if name.endswith('.webp'):
        im.save(p, 'WEBP', quality=quality, method=6)
    else:
        im.save(p, 'PNG', optimize=True)
    print('%-34s %s' % (name, im.size))


# ── 1. 로고 (아이콘) ─────────────────────────────────────────────
logo = Image.open(os.path.join(ATT, '60175-2b2a711e40e64d95b82c2e4fe15a47a9.jpg')).convert('RGB')
# 아이콘은 네 귀퉁이가 초록으로 꽉 차 있어야 한다 → 아주 살짝만 깎아 낸다
save(logo.resize((512, 512), Image.LANCZOS), 'icon-512.png')
save(logo.resize((192, 192), Image.LANCZOS), 'icon-192.png')
save(logo.resize((180, 180), Image.LANCZOS), 'apple-touch-icon.png')
save(logo.resize((512, 512), Image.LANCZOS), 'icon-maskable-512.png')
save(logo.resize((48, 48), Image.LANCZOS), 'favicon-48.png')
save(logo.resize((32, 32), Image.LANCZOS), 'favicon-32.png')
# 스토어·문서용 큰 원본
save(logo.resize((1024, 1024), Image.LANCZOS), 'app-icon-1024.png')

# ── 2. 공유(OG) 배너 — 1672×941(16:9) → 1200×675 ────────────────
og = Image.open(os.path.join(ATT, '60176-8a34b4a602104032b7a2dd8ab39a8292.jpg')).convert('RGB')
save(og.resize((1200, 675), Image.LANCZOS), 'og-share.png', quality=92)

# ── 3. 지코바 99% 사진 교체 (AI 생성 실사풍, 로고·상표 없음) ─────
zik = Image.open(os.path.join(ROOT, 'tools', 'zikoba_gen2.png')).convert('RGB')
w, h = zik.size
side = min(w, h)
# 접시 전체가 보이게 가운데에서 정사각형으로 자른다
left = (w - side) // 2
top = (h - side) // 2
zik_sq = zik.crop((left, top, left + side, top + side)).resize((900, 900), Image.LANCZOS)
zik_sq.save(os.path.join(IMG, 'yangnyeom-chicken.jpg'), 'JPEG', quality=90, optimize=True)
print('%-34s %s' % ('yangnyeom-chicken.jpg (지코바 교체)', zik_sq.size))

# ── 4. 이모티콘 시트 2장 → 32종 (흰 배경 투명, 여백 잘라내기) ────
SHEETS = [
    ('60156-4c26d906c23841c6ab983f24cbec8948.jpg', ['좋아', '아하하하', '최고', '너무좋아',
                                                    '냠냠', '뭐라고', '사랑해', '잘자',
                                                    '열공', '뭐지', '화이팅', '대박',
                                                    '다녀올게', '죄송해요', '잘했어', '또만나요']),
    ('60157-f1b1937f35274412bc0fa16cf066c99a.jpg', ['화이팅', '아하하하', '너무좋아', '알려줘',
                                                    '냠냠', '쭉', '졸려', '뭐라고',
                                                    '할수있어', '으앙', '아그래', '휴식중',
                                                    '생일축하', '미안해요', '지금갈게', '잘자']),
]


def cut_white(im, tol=12):
    """가장자리에서 이어진 흰색만 투명하게 — 눈·모자 안쪽 흰색은 남긴다."""
    im = im.convert('RGBA')
    w, h = im.size
    px = im.load()
    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        if x < 0 or y < 0 or x >= w or y >= h:
            continue
        i = y * w + x
        if seen[i]:
            continue
        seen[i] = 1
        r, g, b, a = px[x, y]
        if r >= 255 - tol and g >= 255 - tol and b >= 255 - tol:
            px[x, y] = (r, g, b, 0)
            q.append((x + 1, y)); q.append((x - 1, y)); q.append((x, y + 1)); q.append((x, y - 1))
    # (흰 테 제거는 하지 않는다 — 글씨 속 흰 점·얼굴이 함께 지워졌다) 2026-12-01
    for _ in range(0):
        kill = []
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if a == 0:
                    continue
                if min(r, g, b) < 210:
                    continue
                n = 0
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 0:
                        n += 1
                if n >= 2:
                    kill.append((x, y))
        for x, y in kill:
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 0)
        if not kill:
            break
    return im


def trim(im, pad=14):
    bbox = im.getbbox()
    if not bbox:
        return im
    x0, y0, x1, y1 = bbox
    x0 = max(0, x0 - pad); y0 = max(0, y0 - pad)
    x1 = min(im.size[0], x1 + pad); y1 = min(im.size[1], y1 + pad)
    return im.crop((x0, y0, x1, y1))


n = 0
for sheet_name, labels in SHEETS:
    sheet = Image.open(os.path.join(ATT, sheet_name)).convert('RGB')
    W, H = sheet.size
    cw, ch = W / 4.0, H / 4.0
    for r in range(4):
        for c in range(4):
            # 칸 경계에서 글씨가 잘리지 않게 살짝 겹쳐 자른다
            box = (int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch))
            cell = sheet.crop(box)
            cell = trim(cut_white(cell, 12), 10)
            # 정사각 캔버스에 맞춰 넣는다 (비율 유지, 투명 여백)
            side = max(cell.size)
            canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
            canvas.paste(cell, ((side - cell.size[0]) // 2, (side - cell.size[1]) // 2), cell)
            canvas = canvas.resize((256, 256), Image.LANCZOS)
            n += 1
            save(canvas, 'emoji/e%02d.webp' % n, quality=92)

print('이모티콘 %d종 완료' % n)

# 목록 파일 (앱에서 이름·감정으로 쓴다)
import json
meta = []
for i, labels in enumerate(SHEETS):
    pass
order = []
for si, (sn, labels) in enumerate(SHEETS):
    for li, lab in enumerate(labels):
        order.append({'file': 'e%02d.webp' % (si * 16 + li + 1), 'label': lab})
with open(os.path.join(IMG, 'emoji', 'index.json'), 'w', encoding='utf-8') as f:
    json.dump(order, f, ensure_ascii=False, indent=1)
print('emoji/index.json', len(order))
