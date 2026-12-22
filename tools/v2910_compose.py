#!/usr/bin/env python3
"""삼둥3합 v2.9.10 라이브 완료 콜라주 — 홈 / 레시피 상세 메모·후기 / 한 달 식단표 상단 배지 3컷 나란히"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/workspace/work/samdung-3hap-git/shots_v2910"
OUT = "/workspace/downloads/삼둥3합_홈A안_한줄후기_메모_식단표배지_라이브완료_20261222.png"
FB = "/workspace/work_banner/fonts/NanumGothic-ExtraBold.ttf"
FBO = "/workspace/work_banner/fonts/NanumGothic-Bold.ttf"
FR = "/workspace/tmp_fonts/NanumGothic-Regular.ttf"

SW, SH = 780, 1688
PAD, GAP, TOP = 48, 36, 250
W = PAD * 2 + SW * 3 + GAP * 2
BG = (245, 241, 234)

f_title = ImageFont.truetype(FB, 44)
f_sub = ImageFont.truetype(FR, 21)
f_chip = ImageFont.truetype(FB, 26)
f_col = ImageFont.truetype(FBO, 27)
f_desc = ImageFont.truetype(FR, 18)
f_foot = ImageFont.truetype(FR, 19)

cols = [
    dict(file="collage_home.png", key="① 홈",
         title="해봤어요! 한 줄 후기 카드 + 오늘의 요리 달력",
         desc="8월 12버튼 단일 중립 톤 · 2px 테두리 | 실제 저장된 후기만 표시(가짜 예시 0건) | 음식 사진 밝게"),
    dict(file="collage_detail.png", key="② 레시피 상세",
         title="나만 보는 요리 메모  +  한 줄 후기",
         desc="레시피 상세 맨 아래 2칸 · 메모 자동 저장 ‘저장됨 ✓’ · 사진 선택 · 등록 즉시 홈 카드 반영"),
    dict(file="collage_cal.png", key="③ 한 달 식단표",
         title="‘음식을 누르면 레시피가 열려요’ 상단 고정 배지",
         desc="모든 달 공통 · 요일 헤더(일~토) 바로 위 고정 컬러 배지 · 아래 중복 문구 제거"),
]
cols[0]["desc"] = "상단 12버튼 단일 중립 톤 · 2px 테두리 | 실제 저장된 후기만 표시(가짜 예시 0건) | 음식 사진 밝게"

FOOT_TOP = TOP + SH + 40
H = FOOT_TOP + 100
canvas = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(canvas)

d.text((PAD, 36), "삼둥3합 홈 A안(한 줄 후기) + 요리 메모 + 식단표 상단 고정 배지 — 라이브 반영 완료", font=f_title, fill=(22, 21, 15))
d.text((PAD, 100), "2026. 12. 22 · https://g898598-cyber.github.io/samdung-3hap/ · s3hap-v2.9.10 · 실제 라이브 화면 390×844 @2x · 콘솔 오류 0 · 실패 요청 0",
       font=f_sub, fill=(120, 114, 104))

for i, c in enumerate(cols):
    x = PAD + i * (SW + GAP)
    tb = d.textbbox((0, 0), c["key"], font=f_chip)
    cw = tb[2] - tb[0]
    d.rounded_rectangle((x, 146, x + cw + 34, 146 + 44), radius=22, fill=(70, 62, 53))
    d.text((x + 17 - tb[0], 146 + 22 - (tb[1] + tb[3]) / 2), c["key"], font=f_chip, fill=(255, 255, 255))
    d.text((x + cw + 46, 153), c["title"], font=f_col, fill=(28, 27, 22))
    d.text((x, 200), c["desc"], font=f_desc, fill=(110, 104, 94))

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((x + 4, TOP + 10, x + SW - 4, TOP + SH + 14), radius=34, fill=(60, 48, 30, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), sh).convert("RGB")
    d = ImageDraw.Draw(canvas)

    im = Image.open(os.path.join(ROOT, c["file"])).convert("RGB")
    assert im.size == (SW, SH), (c["file"], im.size)
    mask = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, SW - 1, SH - 1), radius=30, fill=255)
    canvas.paste(im, (x, TOP), mask)
    d.rounded_rectangle((x, TOP, x + SW - 1, TOP + SH - 1), radius=30, outline=(220, 213, 200), width=2)

d.text((PAD, FOOT_TOP),
       "공통 : 상단 12버튼 차콜/브라운그레이 단일 톤 + 2px 테두리 · 음식 사진 brightness(1.20) contrast(0.93) saturate(0.86) · ♪ 음악감상 버튼 직접 누를 때만 재생(자동재생 0건) · root + www 동기화 · main·gh-pages 푸시",
       font=f_foot, fill=(120, 114, 104))
d.text((PAD, FOOT_TOP + 32),
       "라이브 캡처 확인 : 모달로 후기 등록 → 홈 카드·상세 목록 즉시 반영 · 새로고침 후 유지(localStorage) · 12월·2027년 1월·2월 모두 배지 고정 · 글씨 크게 모드 넘침 0",
       font=f_foot, fill=(120, 114, 104))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
canvas.save(OUT, "PNG")
print("saved", OUT, canvas.size)
