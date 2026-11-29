#!/usr/bin/env python3
"""인스타 릴스 mp4 → 대표 프레임 후보 12장 + 콘택트시트 생성
   python3 tools/ig_frames.py <name> <mp4url>
   결과: .tmp_ig/<name>.mp4, .tmp_ig/<name>f/*.jpg, .tmp_ig/<name>_sheet.jpg
"""
import os, sys, subprocess, glob
import cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, ".tmp_ig")


def main():
    name, url = sys.argv[1], sys.argv[2]
    if os.path.exists(url):
        url = open(url).read().strip()
    os.makedirs(os.path.join(TMP, name + "f"), exist_ok=True)
    mp4 = os.path.join(TMP, name + ".mp4")
    if not os.path.exists(mp4) or os.path.getsize(mp4) < 10000:
        subprocess.run(["curl", "-s", "-o", mp4, url], check=True)
    cap = cv2.VideoCapture(mp4)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w, h = cap.get(3), cap.get(4)
    idxs = [int(n * (i + 1) / 13) for i in range(12)]
    files = []
    for k, i in enumerate(idxs):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, fr = cap.read()
        if ok:
            f = os.path.join(TMP, name + "f", "f%02d.jpg" % k)
            cv2.imwrite(f, fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
            files.append(f)
    sw, sh = 240, int(240 * h / w)
    sheet = Image.new("RGB", (sw * 4, sh * 3), "white")
    for i, f in enumerate(files[:12]):
        sheet.paste(Image.open(f).resize((sw, sh), Image.LANCZOS), ((i % 4) * sw, (i // 4) * sh))
    sheet.save(os.path.join(TMP, name + "_sheet.jpg"), quality=88)
    print("%s  %dx%d  frames=%d  dur=%.1fs  size=%.1fMB" % (name, w, h, n, n / fps, os.path.getsize(mp4) / 1e6))


if __name__ == "__main__":
    main()
