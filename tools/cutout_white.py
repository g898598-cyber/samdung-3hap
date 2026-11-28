#!/usr/bin/env python3
"""흰 배경 그림에서 모서리와 이어진 흰색만 지워 투명 PNG 누끼를 만든다.

  python3 tools/cutout_white.py <in.png> <out.png> [--thresh 236] [--pad 6]

- 흰 셔츠 깃·눈 흰자처럼 '그림 안쪽'의 흰색은 모서리와 이어지지 않아 살아남는다.
- 가장자리는 알파를 살짝 번지게 하고 1px 정도 조여 흰 테두리(halo)를 줄인다.
"""
import sys
from collections import deque
from PIL import Image, ImageFilter


def main(argv):
    src, dst = argv[0], argv[1]
    thresh = 236
    pad = 6
    if "--thresh" in argv:
        thresh = int(argv[argv.index("--thresh") + 1])
    if "--pad" in argv:
        pad = int(argv[argv.index("--pad") + 1])

    im = Image.open(src).convert("RGB")
    w, h = im.size
    px = im.load()

    near_white = bytearray(w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            r, g, b = px[x, y]
            near_white[row + x] = 1 if (r >= thresh and g >= thresh and b >= thresh) else 0

    bg = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            i = y * w + x
            if near_white[i] and not bg[i]:
                bg[i] = 1
                q.append(i)
    for y in range(h):
        for x in (0, w - 1):
            i = y * w + x
            if near_white[i] and not bg[i]:
                bg[i] = 1
                q.append(i)
    while q:
        i = q.popleft()
        y, x = divmod(i, w)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w:
                j = ny * w + nx
                if near_white[j] and not bg[j]:
                    bg[j] = 1
                    q.append(j)

    mask = Image.new("L", (w, h))
    mp = mask.load()
    for y in range(h):
        row = y * w
        for x in range(w):
            mp[x, y] = 0 if bg[row + x] else 255

    # 가장자리 부드럽게 + 1px 조이기(흰 halo 제거)
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))

    # 흰 테두리 번짐 제거 — 반투명 가장자리 색을 안쪽 색으로 3px 밀어 채운다
    rgba = im.copy()
    ap = mask.load()
    for _ in range(3):
        snap = rgba.copy().load()
        for y in range(h):
            for x in range(w):
                if ap[x, y] >= 250:
                    continue
                acc = [0, 0, 0]
                n = 0
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and ap[nx, ny] >= 250:
                        c = snap[nx, ny]
                        acc[0] += c[0]; acc[1] += c[1]; acc[2] += c[2]; n += 1
                if n:
                    rgba.putpixel((x, y), (acc[0] // n, acc[1] // n, acc[2] // n))

    out = rgba.convert("RGBA")
    out.putalpha(mask)
    bbox = mask.getbbox()
    if bbox:
        out = out.crop(bbox)
    if pad:
        W, H = out.size
        canvas = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
        canvas.paste(out, (pad, pad))
        out = canvas
    out.save(dst, "PNG", optimize=True)
    print("%s → %s  %dx%d  %d KB" % (src, dst, out.size[0], out.size[1],
                                     out.getbbox() and 0 or 0) if False else
          "%s → %s  %dx%d" % (src, dst, out.size[0], out.size[1]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
