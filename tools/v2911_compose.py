#!/usr/bin/env python3
"""삼둥3합 v2.9.11 라이브 완료 콜라주 — 홈 테마 줄 3줄 / 테마 목록 / 레시피 상세 4컷"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/workspace/work/samdung-3hap-git/shots_v2911"
OUT = "/workspace/downloads/삼둥3합_홈_테마줄_라이브완료_20261222.png"
FB = "/workspace/work_banner/fonts/NanumGothic-ExtraBold.ttf"
FBO = "/workspace/work_banner/fonts/NanumGothic-Bold.ttf"
FR = "/workspace/tmp_fonts/NanumGothic-Regular.ttf"

PAD, GAP, TOP = 48, 36, 300
BG = (245, 241, 234)

f_title = ImageFont.truetype(FB, 46)
f_sub = ImageFont.truetype(FR, 21)
f_chip = ImageFont.truetype(FB, 26)
f_col = ImageFont.truetype(FBO, 25)
f_desc = ImageFont.truetype(FR, 17)
f_foot = ImageFont.truetype(FR, 19)

cols = [
    dict(file="live-01-home-844.png", sw=780, sh=1688, key="① 홈 첫 화면 (390×844)",
         title="상황별 가로 테마 줄 — 후기·달력 아래, 필터바 위",
         desc="⏱️ 10분 뚝딱 한 끼 11 · 🍱 들고 나가는 도시락 9 · ‘레시피 N개 ›’ · 사진 밝게 1.20"),
    dict(file="live-02-home-1142.png", sw=780, sh=2284, key="② 홈 테마 줄 3줄 전체 (390×1142)",
         title="🍲 뜨끈한 국·찌개 64 + 기존 ‘지금 많이 찾는 집밥’ 1,516",
         desc="실제 data.js 레시피·사진만(타사 로고·광고 0건) · 12버튼·후기·달력 100% 그대로"),
    dict(file="live-07-soup-list.png", sw=780, sh=1688, key="③ ‘레시피 64개 ›’ 클릭 → 테마 목록",
         title="🍲 뜨끈한 국·찌개 64개 필터 목록",
         desc="제목·칩 ✕ 해제 · 뒤로가기 홈 원복 · 테마 카드 순서 그대로 · 가로 넘침 0"),
    dict(file="live-03-detail.png", sw=780, sh=1688, key="④ 카드 클릭 → 레시피 상세",
         title="‘참치마요덮밥’ → #r/tuna-mayo-deopbap",
         desc="♥ → 기존 찜(data-act=fav) 즉시 연동 · 새로고침 유지 · 가로 스크롤 1,676px"),
]


def wrap(draw, text, font, maxw):
    """글자 단위로 maxw 에 맞춰 줄바꿈 (공백 우선)."""
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        if draw.textlength(cur + ch, font=font) <= maxw:
            cur += ch
        else:
            if " " in cur:
                head, tail = cur.rsplit(" ", 1)
                lines.append(head)
                cur = tail + ch
            else:
                lines.append(cur)
                cur = ch
    if cur:
        lines.append(cur)
    return lines[:2]


W = PAD * 2 + sum(c["sw"] for c in cols) + GAP * (len(cols) - 1)
MAXH = max(c["sh"] for c in cols)
FOOT_TOP = TOP + MAXH + 110
H = FOOT_TOP + 110

canvas = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(canvas)

d.text((PAD, 36), "삼둥3합 홈 상황별 가로 테마 줄 3줄 — 라이브 반영 완료", font=f_title, fill=(22, 21, 15))
d.text((PAD, 100), "2026. 12. 22 · https://g898598-cyber.github.io/samdung-3hap/ · s3hap-v2.9.11 · 실제 라이브 화면 390×844 @2x · 콘솔 오류 0 · 실패 요청 0",
       font=f_sub, fill=(120, 114, 104))

x = PAD
for i, c in enumerate(cols):
    sw, sh = c["sw"], c["sh"]
    tb = d.textbbox((0, 0), c["key"], font=f_chip)
    cw = tb[2] - tb[0]
    d.rounded_rectangle((x, 146, x + cw + 34, 146 + 44), radius=22, fill=(70, 62, 53))
    d.text((x + 17 - tb[0], 146 + 22 - (tb[1] + tb[3]) / 2), c["key"], font=f_chip, fill=(255, 255, 255))
    ty = 202
    for ln in wrap(d, c["title"], f_col, sw):
        d.text((x, ty), ln, font=f_col, fill=(28, 27, 22))
        ty += 31
    ty += 2
    for ln in wrap(d, c["desc"], f_desc, sw):
        d.text((x, ty), ln, font=f_desc, fill=(110, 104, 94))
        ty += 23

    sh_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh_layer)
    sd.rounded_rectangle((x + 4, TOP + 10, x + sw - 4, TOP + sh + 14), radius=34, fill=(60, 48, 30, 70))
    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(16))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), sh_layer).convert("RGB")
    d = ImageDraw.Draw(canvas)

    im = Image.open(os.path.join(ROOT, c["file"])).convert("RGB")
    assert im.size == (sw, sh), (c["file"], im.size)
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=30, fill=255)
    canvas.paste(im, (x, TOP), mask)
    d.rounded_rectangle((x, TOP, x + sw - 1, TOP + sh - 1), radius=30, outline=(220, 213, 200), width=2)
    x += sw + GAP

d.text((PAD, FOOT_TOP),
       "공통 : 상단 12버튼(중립 톤 · 2px 테두리) · 💬 해봤어요! 한 줄 후기 · 오늘의 요리 달력 · 한 달 식단표 상단 고정 배지 · og-share 심플 A안 · ♪ 음악감상 직접 누를 때만 재생(자동재생 0건) — 모두 유지",
       font=f_foot, fill=(120, 114, 104))
d.text((PAD, FOOT_TOP + 32),
       "라이브 실측 : 테마 블록 y 440–956 (3줄) · 필터바 974–1002 · 그리드 1,014~ · 클릭 3종(카드·♥찜·레시피 N개 ›)·가로 스크롤·뒤로가기 복귀 확인 · 가로 넘침 0(390=390) · 큰 글씨·320px 보정 확인 · root ↔ www ↔ gh-pages 동일 해시",
       font=f_foot, fill=(120, 114, 104))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
canvas.save(OUT, "PNG")
print("saved", OUT, canvas.size)
