#!/usr/bin/env python3
"""공식 로고(초록 테두리 흰 냄비 '레시피천국 삼둥3합')로 앱 아이콘을 만든다.
   웹(PWA) 아이콘 + 안드로이드 mipmap 아이콘을 같은 원본에서 뽑는다.

   python3 tools/make_icons.py            # apps/samdung-3hap 기준으로 생성
   python3 tools/make_icons.py --preview   # 견본(work/icon3hap)만 만들기
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = os.path.join(ROOT, "ci", "logo-official.jpg")      # 공식 로고 원본(1254×1254)
WEB_DIR = os.path.join(ROOT, "assets", "images")
ANDROID_RES = os.path.join(ROOT, "android", "app", "src", "main", "res")

DPI = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}
ADAPTIVE_SCALE = 0.92   # 적응형 아이콘 전경 — 로고 테두리가 마스크에 살짝 걸리는 크기


def exterior_mask(im):
    """로고 바깥(둥근 사각형 밖의 흰 여백) 마스크 — 네 모서리에서 흰색 영역을 따라 번지게 한다."""
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    white = (a.min(axis=2) >= 232)
    h, w = white.shape
    ext = np.zeros((h, w), bool)
    front = np.zeros((h, w), bool)
    for y, x in [(0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)]:
        front[y, x] = True
    front &= white
    ext |= front
    while front.any():
        nxt = np.zeros((h, w), bool)
        nxt[1:, :] |= front[:-1, :]
        nxt[:-1, :] |= front[1:, :]
        nxt[:, 1:] |= front[:, :-1]
        nxt[:, :-1] |= front[:, 1:]
        nxt &= white & ~ext
        ext |= nxt
        front = nxt
    return ext


def build_masters():
    im = Image.open(MASTER).convert("RGB")
    ext = exterior_mask(im)

    # 로고의 바깥 테두리 초록을 배경색으로 쓴다(가장자리 15px 안쪽 고리의 중간색)
    a = np.asarray(im).astype(np.int16)
    inside = Image.fromarray(np.where(ext, 0, 255).astype(np.uint8), "L")
    eroded = np.asarray(inside.filter(ImageFilter.MinFilter(15))) > 127
    ring = a[(~ext) & (~eroded)]
    bg = tuple(int(np.median(ring[:, i])) for i in range(3))

    alpha = Image.fromarray(np.where(ext, 0, 255).astype(np.uint8), "L")
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.0))
    tile = im.convert("RGBA")
    tile.putalpha(alpha)

    full = Image.new("RGB", im.size, bg)
    full.paste(tile, (0, 0), tile)
    return tile, full, bg


def save(im, path, quality=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if path.lower().endswith((".jpg", ".jpeg")):
        im.convert("RGB").save(path, "JPEG", quality=quality or 92, subsampling=0)
    else:
        im.save(path, "PNG")
    print("  ", os.path.relpath(path, ROOT), im.size)


def web_icons(tile, full, bg, dest):
    print("웹 아이콘")
    for name, size in (("icon-192.png", 192), ("icon-512.png", 512)):
        save(tile.resize((size, size), Image.LANCZOS), os.path.join(dest, name))
    # maskable: 안전영역(가운데 80%) 안에 로고를 넣고 바탕은 같은 초록
    ms = Image.new("RGB", (512, 512), bg)
    inner = int(512 * 0.78)
    t = tile.resize((inner, inner), Image.LANCZOS)
    ms.paste(t, ((512 - inner) // 2,) * 2, t)
    save(ms, os.path.join(dest, "icon-maskable-512.png"))
    save(full.resize((180, 180), Image.LANCZOS), os.path.join(dest, "apple-touch-icon.png"))
    save(full.resize((900, 900), Image.LANCZOS), os.path.join(dest, "app-icon.jpg"))


def android_icons(tile, full, bg, res):
    print("안드로이드 아이콘")
    for dpi, k in DPI.items():
        d = os.path.join(res, "mipmap-" + dpi)
        s = int(round(48 * k))
        save(full.resize((s, s), Image.LANCZOS).convert("RGBA"), os.path.join(d, "ic_launcher.png"))
        r = full.resize((s, s), Image.LANCZOS).convert("RGBA")
        m = Image.new("L", (s * 4, s * 4), 0)
        ImageDraw.Draw(m).ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=255)
        r.putalpha(m.resize((s, s), Image.LANCZOS))
        save(r, os.path.join(d, "ic_launcher_round.png"))
        fs = int(round(108 * k))
        canvas = Image.new("RGBA", (fs, fs), (0, 0, 0, 0))
        inner = int(round(fs * ADAPTIVE_SCALE))
        t = tile.resize((inner, inner), Image.LANCZOS)
        canvas.paste(t, ((fs - inner) // 2, (fs - inner) // 2), t)
        save(canvas, os.path.join(d, "ic_launcher_foreground.png"))
    vals = os.path.join(res, "values", "ic_launcher_background.xml")
    if os.path.isdir(os.path.dirname(vals)):
        open(vals, "w", encoding="utf-8").write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<resources>\n    <color name="ic_launcher_background">#%02X%02X%02X</color>\n</resources>\n' % bg)
        print("   background #%02X%02X%02X" % bg)


def preview(tile, full, bg, out):
    S, fs = 320, 432
    def mask(kind):
        m = Image.new("L", (fs, fs), 0)
        if kind == "circle":
            ImageDraw.Draw(m).ellipse((0, 0, fs - 1, fs - 1), fill=255)
        else:
            ImageDraw.Draw(m).rounded_rectangle((0, 0, fs - 1, fs - 1), radius=int(fs * 0.28), fill=255)
        return m
    canvas = Image.new("RGB", (fs, fs), bg)
    inner = int(fs * ADAPTIVE_SCALE)
    t = tile.resize((inner, inner), Image.LANCZOS)
    canvas.paste(t, ((fs - inner) // 2,) * 2, t)
    out_im = Image.new("RGB", (S * 4 + 50, S + 40), (240, 240, 240))
    for i, kind in enumerate(["circle", "squircle"]):
        bgc = Image.new("RGB", (fs, fs), (240, 240, 240))
        bgc.paste(canvas, (0, 0), mask(kind))
        out_im.paste(bgc.resize((S, S), Image.LANCZOS), (10 + i * (S + 10), 20))
    leg = full.resize((fs, fs), Image.LANCZOS)
    out_im.paste(leg.resize((S, S), Image.LANCZOS), (10 + 2 * (S + 10), 20))
    sm = [full.resize((s, s), Image.LANCZOS) for s in (144, 96, 72, 48)]  # 실제 기기 크기 근처
    x = 10 + 3 * (S + 10)
    for im in sm:
        out_im.paste(im, (x, 20 + (S - im.width) // 2))
        x += im.width + 8
    out_im.save(os.path.join(out, "preview_adaptive.png"))
    print("   preview", os.path.join(out, "preview_adaptive.png"))


def main():
    preview_only = "--preview" in sys.argv
    tile, full, bg = build_masters()
    print("bg #%02X%02X%02X" % bg)
    if preview_only:
        out = "/workspace/work/icon3hap"
        os.makedirs(out, exist_ok=True)
        save(tile, os.path.join(out, "master_tile.png"))
        save(full, os.path.join(out, "master_full_bleed.png"))
        web_icons(tile, full, bg, os.path.join(out, "web"))
        android_icons(tile, full, bg, os.path.join(out, "android"))
        preview(tile, full, bg, out)
        return
    web_icons(tile, full, bg, WEB_DIR)
    if os.path.isdir(ANDROID_RES):
        android_icons(tile, full, bg, ANDROID_RES)
    else:
        print("!! 안드로이드 프로젝트 없음:", ANDROID_RES)


if __name__ == "__main__":
    main()
