#!/usr/bin/env python3
"""data/recipes.json + data/youtube_links.json + config/affiliate_links.json
   -> assets/js/data.js 로 묶는 빌드 스크립트.  (python3 tools/build.py)
"""
import json, os, sys, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def main():
    recipes = load("data/recipes.json")
    yt = load("data/youtube_links.json")["recipes"]
    aff = load("config/affiliate_links.json")

    ids = [r["id"] for r in recipes["recipes"]]
    missing = [i for i in ids if i not in yt]
    if missing:
        print("! 유튜브 링크 없는 레시피:", missing)

    for r in recipes["recipes"]:
        r["videos"] = yt.get(r["id"], {})
        r["tools"] = [t for t in r.get("tools", []) if t in aff["items"]]
        r["shopping"] = [s for s in r.get("shopping", []) if s in aff["items"]]

    payload = {
        "meta": recipes["meta"],
        "people": recipes["people"],
        "recipes": recipes["recipes"],
    }
    out = "/* 자동 생성 파일입니다. 고치려면 data/recipes.json, data/youtube_links.json,\n" \
          "   config/affiliate_links.json 을 수정한 뒤 `python3 tools/build.py` 를 실행하세요. */\n"
    out += "window.APP_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    out += "window.__AFFILIATE__ = " + json.dumps(aff, ensure_ascii=False, separators=(",", ":")) + ";\n"
    dst = os.path.join(ROOT, "assets/js/data.js")
    with open(dst, "w", encoding="utf-8") as f:
        f.write(out)
    n_video = sum(1 for r in recipes["recipes"] for v in r["videos"].values() if v.get("type") == "video")
    print("built %s  recipes=%d  videos=%d  size=%.1fKB" % (dst, len(recipes["recipes"]), n_video, len(out) / 1024))


if __name__ == "__main__":
    main()
