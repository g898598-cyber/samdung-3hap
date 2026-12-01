#!/usr/bin/env python3
"""Capacitor(안드로이드 앱) 빌드용 www/ 폴더를 만든다.
   node 없이도 실행 가능: python3 tools/make_www.py
   → www/ 에 index.html, manifest.json, sw.js, assets/, config/ 를 복사한다.
"""
import os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "www")
ITEMS = ["index.html", "privacy.html", "manifest.json", "sw.js", "assets", "config", "data"]
# 앱이 실행 중에 쓰지 않는 개발용 파일은 빼고 복사한다
SKIP = ["data/new_recipes", "data/image_prompts.json", "data/image_prompts_extra.json", "data/translation_cache.json", "data/public_recipes.en.json"]
# v2.7.0 · 앱 번들(AAB)에는 실행에 쓰지 않는 공유용 큰 그림을 넣지 않는다 (앱 용량 -9MB)
SKIP_FILES = {
    "og-food-hero.png", "og-share.base.png", "og-chicken-plate.png", "og-chicken-hero.jpg",
    "og-chicken-band.jpg", "og-share.jpg", "app-icon.jpg", "app-icon-1024.png",
    "og-share.nobadge.png",
}
# 앱 안 사진은 휴대폰 화면(390pt·2x)에 맞춰 800px·q82 로 줄인다 — 눈으로는 같고 번들이 가볍다
SHRINK_DIR = "assets/images"
SHRINK_MAX = 0     # 0 = 원본 화질 그대로 (앱 업로드용 기본)
SHRINK_Q = 88


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for it in ITEMS:
        if it in SKIP:
            continue
        src = os.path.join(ROOT, it)
        dst = os.path.join(OUT, it)
        if os.path.isdir(src):
            skip_names = [os.path.basename(x) for x in SKIP]
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.psd", ".DS_Store", *skip_names))
        elif os.path.exists(src):
            shutil.copy2(src, dst)
        else:
            print("skip(없음):", it)
    # 실행에 안 쓰는 큰 그림 제거 + 사진 줄이기
    for base, _dirs, files in os.walk(OUT):
        for f in files:
            if f in SKIP_FILES:
                try:
                    os.remove(os.path.join(base, f))
                except OSError:
                    pass
    try:
        from PIL import Image
        saved = 0
        if SHRINK_MAX <= 0:
            raise ImportError
        for base, _dirs, files in os.walk(os.path.join(OUT, SHRINK_DIR)):
            for f in files:
                if not f.lower().endswith((".jpg", ".jpeg")):
                    continue
                p = os.path.join(base, f)
                before = os.path.getsize(p)
                if before < 60 * 1024:
                    continue
                try:
                    im = Image.open(p)
                    w, h = im.size
                    if max(w, h) > SHRINK_MAX:
                        k = SHRINK_MAX / float(max(w, h))
                        im = im.resize((int(w * k), int(h * k)), Image.LANCZOS)
                    im.convert("RGB").save(p, "JPEG", quality=SHRINK_Q, optimize=True, progressive=True)
                    saved += max(0, before - os.path.getsize(p))
                except Exception:
                    pass
        if saved:
            print("앱용 사진 줄이기: %.1fMB 절약" % (saved / 1048576.0))
    except ImportError:
        pass

    total = sum(len(f) for _, _, f in os.walk(OUT))
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs)
    print("www/ 생성 완료 · 파일 %d개 · %.1fMB" % (total, size / 1024 / 1024))


if __name__ == "__main__":
    sys.exit(main())
