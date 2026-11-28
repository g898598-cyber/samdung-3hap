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
    total = sum(len(f) for _, _, f in os.walk(OUT))
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs)
    print("www/ 생성 완료 · 파일 %d개 · %.1fMB" % (total, size / 1024 / 1024))


if __name__ == "__main__":
    sys.exit(main())
