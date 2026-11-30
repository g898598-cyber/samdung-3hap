#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""지코바 양념치킨(yangnyeom-chicken.jpg) — 파란 접시를 깨끗한 흰 접시로.
   음식(치킨) 픽셀은 손대지 않고, 접시·배경만 흰 접시 + 접시 위 그림자로 바꾼다."""
import os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "assets/images/yangnyeom-chicken.jpg")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "tools/v262/yangnyeom-chicken-white.jpg")

im = Image.open(SRC).convert("RGB")
W, H = im.size
a = np.asarray(im).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
mx, mn = a.max(2), a.min(2)
v = mx / 255.0
sat = np.where(mx > 1, (mx - mn) / np.maximum(mx, 1), 0)

# ① 음식 = 따뜻한 색(빨강·주황·갈색). 파랑이 앞서는 접시·배경은 제외
food = ((r - b > 16) & (r > 50) & (sat > 0.15)).astype(np.uint8) * 255
# 파랑이 확실한 픽셀은 음식이 아니다(접시·배경의 가장자리 얼룩 제거)
food = np.where((b - r > 18) & (v < 0.92), 0, food).astype(np.uint8)
fimg = Image.fromarray(food)
# ② 음식 안쪽 구멍(깨·하이라이트) 메우기: 닫기(팽창 후 침식)
fimg = fimg.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(13))
food = np.asarray(fimg) > 127

# ③ 아주 작은 조각은 버리고 큰 덩어리만 (라벨링 없이: 8px 침식 후 되살리기)
tmp = Image.fromarray((food * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(11))
big = np.asarray(tmp.filter(ImageFilter.MaxFilter(11))) > 127
food = food & big

# ④ 음식 테두리를 2px 넓혀 파란 테가 남지 않게 + 부드럽게
fedge = Image.fromarray((food * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
alpha = np.asarray(fedge.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32) / 255.0

# ⑤ 흰 접시: 가운데가 밝고 가장자리로 갈수록 살짝 회색인 방사형 그라데이션
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
cx, cy = W * 0.46, H * 0.50
d = np.sqrt(((xx - cx) / (W * 0.72)) ** 2 + ((yy - cy) / (H * 0.72)) ** 2)
d = np.clip((d - 0.30) / 0.85, 0, 1)
base = 255.0 - 20.0 * d ** 1.35
plate = np.stack([base, base * 0.995, base * 0.982], axis=-1)

# ⑥ 음식이 접시에 닿는 자리 그림자: 음식 알파를 오른아래로 밀고 흐리게
sh = Image.fromarray((alpha * 255).astype(np.uint8))
sh = sh.transform((W, H), Image.AFFINE, (1, 0, -7, 0, 1, -10), resample=Image.BILINEAR)
sh = sh.filter(ImageFilter.GaussianBlur(11))
sh = np.asarray(sh).astype(np.float32) / 255.0
plate = plate * (1.0 - 0.20 * np.clip(sh - 0.10, 0, 1) ** 1.1)[..., None]

out = a * alpha[..., None] + plate * (1 - alpha[..., None])
img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
# ⑦ 전체를 조금 밝고 화사하게
img = ImageEnhance.Brightness(img).enhance(1.05)
img = ImageEnhance.Color(img).enhance(1.05)
img = ImageEnhance.Contrast(img).enhance(1.02)
img.save(OUT, "JPEG", quality=92, optimize=True, progressive=True)
print("saved", OUT, img.size, "food %", round(float(food.mean()) * 100, 1))
