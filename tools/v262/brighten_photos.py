#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.2 · 음식 사진 밝기 보정 — 어두운 배경·그릇 사진을 밝고 화사하게.
   레시피 카드에 쓰는 사진(assets/images/*.jpg) 중 평균 밝기가 낮은 것만 골라
   하이라이트가 날아가지 않는 감마 보정(어두운 곳을 살짝 더 들어 올린다)을 건다.
   python3 tools/v262/brighten_photos.py [--dry] [--only id1,id2] [--thresh 112] [--target 0.505]
"""
import os, sys, json, shutil, math
import numpy as np
from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMG = os.path.join(ROOT, "assets/images")
BACKUP = "/workspace/work/v262_photo_backup"   # 저장소 밖(용량) — 커밋하지 않는다
DATA = os.path.join(ROOT, "assets/js/data.js")

def recipe_images():
    s = open(DATA, encoding="utf-8").read()
    body = s[s.index("window.APP_DATA = ") + len("window.APP_DATA = "):]
    start = body.index("{")
    depth = 0; instr = False; esc = False
    for i, ch in enumerate(body[start:], start):
        if instr:
            if esc: esc = False
            elif ch == "\\": esc = True
            elif ch == '"': instr = False
            continue
        if ch == '"': instr = True
        elif ch == "{": depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end = i + 1; break
    j = json.loads(body[start:end])
    out = []
    for r in j["recipes"]:
        p = r.get("image") or ""
        if p.startswith("assets/images/") and p.endswith((".jpg", ".jpeg")):
            out.append(os.path.basename(p))
    return sorted(set(out))

def mean_lum(im):
    g = np.asarray(im.convert("L").resize((80, 80))).astype(np.float32) / 255.0
    return float(g.mean())

def fix(path, target):
    im = Image.open(path).convert("RGB")
    cur = mean_lum(im)
    if cur >= target:
        return None
    k = math.log(target) / math.log(max(cur, 0.02))
    k = max(0.42, min(1.0, k))
    a = np.asarray(im).astype(np.float32) / 255.0
    out = np.power(a, k) * 255.0
    # 아주 밝은 부분(하이라이트)은 원래대로 살짝 되돌려 눌러 준다
    hi = np.clip((a - 0.82) / 0.18, 0, 1)
    out = out * (1 - hi) + (a * 255.0) * hi
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    img = ImageEnhance.Color(img).enhance(1.06)
    img = ImageEnhance.Contrast(img).enhance(1.01)
    os.makedirs(BACKUP, exist_ok=True)
    bk = os.path.join(BACKUP, os.path.basename(path))
    if not os.path.exists(bk):
        shutil.copy2(path, bk)
    img.save(path, "JPEG", quality=90, optimize=True, progressive=True)
    return (round(cur, 3), round(mean_lum(img), 3), round(k, 3))

def main():
    dry = "--dry" in sys.argv
    thresh = float(sys.argv[sys.argv.index("--thresh") + 1]) if "--thresh" in sys.argv else 0.44
    target = float(sys.argv[sys.argv.index("--target") + 1]) if "--target" in sys.argv else 0.505
    only = None
    if "--only" in sys.argv:
        only = set(x.strip() for x in sys.argv[sys.argv.index("--only") + 1].split(","))
    names = recipe_images()
    todo = []
    for n in names:
        if only and n not in only: continue
        p = os.path.join(IMG, n)
        if not os.path.exists(p): continue
        m = mean_lum(Image.open(p))
        if m < thresh:
            todo.append((m, n))
    todo.sort()
    print("대상 %d장 / 전체 %d장 (기준 mean<%.2f)" % (len(todo), len(names), thresh))
    for m, n in todo[:200]:
        print("  %.3f %s" % (m, n))
    if dry:
        return
    done = 0
    for m, n in todo:
        r = fix(os.path.join(IMG, n), target)
        if r:
            done += 1
            print("fixed %s  %s → %s (k=%s)" % (n, r[0], r[1], r[2]))
    print("완료:", done)

if __name__ == "__main__":
    main()
