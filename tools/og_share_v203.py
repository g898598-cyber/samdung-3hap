#!/usr/bin/env python3
"""공유 카드(og-share.png) — 중복 문구·복잡한 버튼 2개 제거 (?v=203)

  python3 tools/og_share_v203.py           # assets/images/og-share.nobadge.png

- 원본: assets/images/og-share.base.png (v2.0.0 카드, 1600×883, 배지 없음)
- 바꾸는 것 (2026-11-29 사용자 지시: "버튼과 어남추추 뚝딱 중복이네. 버튼만 있고,
  싹 다 모았다 중복된 글은 지워" / "밑에 자동계산과 최저가장보기도 지워 너무 복잡해")
  1) `어남·추추·뚝딱 2,024개 싹 다 모았다!` → 앞 `어남·추추·뚝딱` 삭제,
     `2,024개 싹 다 모았다!`만 가운데 정렬 (원본 글자 픽셀을 그대로 잘라 옮겨
     폰트·굵기·색이 원본과 같다)
  2) 아래 `✓1~6인분 자동 계산`·`✓최저가 장보기` 두 버튼 제거 — 자리는 배경 여백
- 만든 뒤 tools/og_badge.py 로 좌하단 삼둥3합 배지를 다시 얹는다.
"""
import os, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "assets/images/og-share.base.png")

W, H = 1600, 883
TEXT_BOX = (160, 326, 1498, 424)      # 2,024개 줄 (l2)
SUF_BOX = (660, 324, 1502, 422)       # 잘라 옮길 `2,024개 싹 다 모았다!`
PILL_Y0, PILL_Y1 = 513, 618           # 아래 두 버튼(테두리·그림자)
PILL_X0, PILL_X1 = 490, 1546
BG = 254.2


def cut_text(base):
    """`2,024개 싹 다 모았다!` 픽셀을 알파로 뽑아낸다(흰 바탕 → 투명)."""
    a = np.array(base.crop(SUF_BOX)).astype(np.float32)
    alpha = (255.0 - a.min(axis=2)) / 255.0
    alpha = np.clip((alpha - 0.02) / 0.98, 0, 1)
    safe = np.maximum(alpha, 1e-4)[..., None]
    color = np.clip((a - (1 - safe) * BG) / safe, 0, 255)
    return Image.fromarray(np.dstack([color, alpha[..., None] * 255]).astype(np.uint8), "RGBA")


def erase_text(img):
    """l2 줄을 지운다. 줄 위(훅 그림자)는 몇 줄만 이어 받고 아래로는 배경색으로."""
    a = np.array(img).astype(np.float32)
    x0, y0, x1, y1 = TEXT_BOX
    top = np.median(a[y0 - 4:y0 - 1, x0:x1], axis=0)
    top = np.clip(top, BG - 26, BG)
    ys = np.arange(y0, y1)[:, None, None]
    fade = np.exp(-(ys - y0) / 7.0)
    a[y0:y1, x0:x1] = BG + (top[None, :, :] - BG) * fade
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def bg_surface(src):
    """카드 배경(흰 바탕)을 2차 곡면으로 근사한다 — 지운 자리를 이음매 없이 채우려고."""
    h, w = src.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    mn = src.min(axis=2); mx = src.max(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    ok = (mn > 238) & (sat < 0.05)
    ok[:, 1470:] = False                      # 오른쪽 끝 여백은 그림자 영향이 있어 뺀다
    ok[:430, :] = False
    ok[700:, :] = False
    X = np.stack([np.ones_like(xs), xs, ys, xs * ys, xs ** 2, ys ** 2], axis=2).astype(np.float64)
    A = X[ok]; B = src[ok].astype(np.float64)
    coef, *_ = np.linalg.lstsq(A, B, rcond=None)
    return X @ coef


def erase_pills(img):
    """아래 두 버튼을 지운다.

    - 버튼 자리는 배경 곡면으로 채우고, 닭튀김 사진과 만나는 왼쪽 끝만 부드러운
      빛번짐으로 이어 붙인다.
    - 세쌍둥이 머리카락은 건드리지 않는다.
    """
    a = np.array(img).astype(np.float32)
    src = a.copy()
    surf = bg_surface(src).astype(np.float32)
    lum = 0.299 * src[:, :, 0] + 0.587 * src[:, :, 1] + 0.114 * src[:, :, 2]

    out = src.copy()
    hair = np.zeros(src.shape[:2], bool)

    def is_hair(yy, x):
        r_, g_, b_ = src[yy, x]
        return (lum[yy, x] < 150 and r_ < 215
                and b_ < 0.75 * max(r_, 1) and g_ > 0.28 * max(r_, 1))

    for x in range(1080, PILL_X1 + 1):
        for yy in range(596, 650):
            if all(is_hair(yy + d, x) for d in range(4)):       # 네 줄 이상 이어져야 머리카락
                hair[yy:, x] = True
                break

    for y in range(PILL_Y0, PILL_Y1 + 1):
        for x in range(PILL_X0, PILL_X1 + 1):
            if hair[y, x]:
                continue
            out[y, x] = surf[y, x]

    # 버튼 아래로 번진 그림자만 마저 지운다 (머리카락은 그대로)
    for y in range(PILL_Y0, PILL_Y1 + 12):
        for x in range(PILL_X0, PILL_X1 + 1):
            if hair[y, x]:
                continue
            mx = src[y, x].max(); mn = src[y, x].min()
            if mx > 110 and (mx - mn) / max(mx, 1) <= 0.30:
                out[y, x] = surf[y, x]

    # 닭튀김과 만나는 자리: 부드러운 빛번짐으로 배경에 잇는다
    ys, xs = np.mgrid[0:src.shape[0], 0:src.shape[1]]
    veil = np.exp(-(((xs - 540) / 120.0) ** 2 + ((ys - 570) / 100.0) ** 2))
    veil = np.clip((veil - 0.03) / 0.97, 0, 1) ** 0.85
    win_x = 0.5 * (1 + np.tanh((820 - xs) / 18.0))
    win_y = 0.5 * (1 + np.tanh((648 - ys) / 14.0)) * 0.5 * (1 + np.tanh((ys - 498) / 10.0))
    m = (veil * win_x * win_y)[..., None]
    out = out * (1 - m) + surf * m

    return Image.fromarray(out.clip(0, 255).astype(np.uint8))


def main():
    base = Image.open(BASE).convert("RGB")
    suf = cut_text(base)
    img = erase_text(base)
    img = erase_pills(img)
    x = (W - suf.width) // 2
    y = SUF_BOX[1]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(suf, (x, y))
    out = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
    p = os.path.join(ROOT, "assets/images/og-share.nobadge.png")
    out.save(p, optimize=True)
    print("suffix %dx%d → (%d,%d)" % (suf.width, suf.height, x, y))
    print("→", p)


if __name__ == "__main__":
    sys.exit(main())
