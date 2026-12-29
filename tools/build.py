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
    shorts = load("data/shorts.json") if os.path.exists(os.path.join(ROOT, "data/shorts.json")) else {}
    tips = load("data/tips.json") if os.path.exists(os.path.join(ROOT, "data/tips.json")) else {"meta": {}, "tips": []}
    # v2.3.0 · 상위 요리 조리 과정 짧은 영상 목록 (tools/build_cook_videos.py 가 만든다)
    cook = load("data/cook_videos.json") if os.path.exists(os.path.join(ROOT, "data/cook_videos.json")) else {"credit": "", "items": {}}
    # v2.8.0 · 3인 통합 한 장 레시피(v5) 카드 문안 (tools/build_chef_cards.py 가 만든다)
    chef = load("data/chef_cards.json") if os.path.exists(os.path.join(ROOT, "data/chef_cards.json")) else {"cards": {}}
    # v3 · 무이름 한 장 레시피(확정 시안 v3) — 3인 카드에서 비법 3개·조리 순서를 묶는다 (tools/build_combo_cards.py)
    combo = load("data/combo_cards.json") if os.path.exists(os.path.join(ROOT, "data/combo_cards.json")) else {"cards": {}}
    # v2.9.7 · 한 달 가정식 식단표 (오늘의 요리 달력)
    meal = load("data/meal_plan.json") if os.path.exists(os.path.join(ROOT, "data/meal_plan.json")) else {"days": []}

    ids = [r["id"] for r in recipes["recipes"]]
    missing = [i for i in ids if i not in yt]
    if missing:
        print("! 유튜브 링크 없는 레시피:", missing)

    for r in recipes["recipes"]:
        r["videos"] = yt.get(r.get("id"), {})
        r["tools"] = [t for t in r.get("tools", []) if t in aff["items"]]
        r["shopping"] = [s for s in r.get("shopping", []) if s in aff["items"]]
        # v2.0.0 · 짧은 영상: 레시피에 직접 적힌 것(인스타 릴스)이 우선, 없으면 수집한 유튜브 숏폼
        if not r.get("short"):
            sh = shorts.get(r.get("id"))
            if sh:
                r["short"] = dict(sh, type=sh.get("type", "yt"))

    # v3 · 사람·채널 이름은 앱 데이터에 내보내지 않는다 (화면·PNG 어디에도 쓰지 않는다)
    for v in chef.get("cards", {}).values():
        for c in v.get("cards", []):
            c.pop("name", None)
            c.pop("sub", None)
    payload = {
        "meta": recipes["meta"],
        "people": {},
        "recipes": recipes["recipes"],
        "tips": tips.get("tips", []),
        "cookVideos": cook,
        "chefCards": chef,
        "comboCards": combo,
        "mealPlan": meal,
    }
    # Curated TOP3 records are applied as a separate post-build script after base data.js.
    # Actual playback remains independent; only reviewed recipe_ready or fully verified records are accepted.
    overlay_path = os.path.join(ROOT, "data", "verified_top3_recipes.json")
    if os.path.isfile(overlay_path):
        sys.path.insert(0, os.path.join(ROOT, "tools", "top3"))
        from generate_overlay import generate
        from pathlib import Path
        generate(payload, load("data/verified_top3_recipes.json"), Path(ROOT) / "assets/js/top3-data.js")
    # 사진 출처·저작권 고지용 데이터 (앱의 ‘소개 · 사진 출처’ 화면이 읽는다)
    photos = []
    for r in recipes["recipes"]:
        p = r.get("photo") or {}
        if not p:
            continue
        photos.append({
            "name": r["name"],
            "source": p.get("source") or "",
            "artist": p.get("artist") or "",
            "license": p.get("license") or "",
            "page": p.get("page") or "",
        })
    # v2.4.0 · 주방 꿀팁 썸네일 사진 출처도 함께 고지한다 (CC BY·CC BY-SA 는 지은이 표시 필요)
    for i, t in enumerate(tips.get("tips", [])):
        p = t.get("photo") or {}
        if not p:
            continue
        photos.append({
            "name": "주방 꿀팁 · " + (t.get("title") or ""),
            "source": p.get("source") or "",
            "artist": p.get("artist") or "",
            "license": p.get("license") or "",
            "page": p.get("page") or "",
        })
    by_license = {}
    for p in photos:
        k = p["license"] or "자체 제작"
        by_license[k] = by_license.get(k, 0) + 1
    # 조리도구 상품 사진 출처 (CC BY · CC BY-SA 는 지은이 표시가 필요하다)
    tool_credits = []
    tp = os.path.join(ROOT, "data/tool_credits.json")
    if os.path.exists(tp):
        with open(tp, encoding="utf-8") as f:
            td = json.load(f)
        import re as _re

        def _plain(t):
            t = _re.sub(r"<[^>]+>", " ", t or "")
            t = _re.sub(r"\s+", " ", t).strip()
            # 'I'd appreciate…' 같은 라이선스 고지문이 섞인 지은이 칸은 이름만 남긴다
            t = _re.split(r"\s+(?:I'd|Please|This file|You are free|Attribution|Photo by|If you|The copyright)", t)[0].strip()
            t = _re.sub(r"^(?:Photo by|photo by)\s+", "", t)
            t = _re.sub(r"\s+(?:Photo|photo)$", "", t)
            if len(t) > 40:
                cut = t[:40].rsplit(" ", 1)[0]
                if "(" in cut and ")" not in cut:
                    cut = cut[:cut.rfind("(")].strip()
                t = (cut or t[:40]) + " 외"
            return t

        for tid, v in sorted(td.items()):
            tool_credits.append({"id": tid, "name": v.get("name", ""), "artist": _plain(v.get("artist")),
                                 "license": v.get("license", ""), "page": v.get("page", "")})
    credits = {
        "version": recipes["meta"].get("version", ""),
        "tools": tool_credits,
        "total": len(photos),
        "byLicense": by_license,
        "photos": photos,
        "fonts": [
            {"name": "Pretendard", "license": "SIL Open Font License 1.1", "url": "https://github.com/orioncactus/pretendard"},
            {"name": "Jua(주아)", "license": "SIL Open Font License 1.1", "url": "https://fonts.google.com/specimen/Jua"},
            {"name": "Gaegu(개구)", "license": "SIL Open Font License 1.1", "url": "https://fonts.google.com/specimen/Gaegu"},
        ],
    }
    out = "/* 자동 생성 파일입니다. 고치려면 data/recipes.json, data/youtube_links.json,\n" \
          "   config/affiliate_links.json 을 수정한 뒤 `python3 tools/build.py` 를 실행하세요. */\n"
    out += "window.APP_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    out += "window.__AFFILIATE__ = " + json.dumps(aff, ensure_ascii=False, separators=(",", ":")) + ";\n"
    out += "window.S3HAP_CREDITS = " + json.dumps(credits, ensure_ascii=False, separators=(",", ":")) + ";\n"
    dst = os.path.join(ROOT, "assets/js/data.js")
    with open(dst, "w", encoding="utf-8") as f:
        f.write(out)
    n_video = sum(1 for r in recipes["recipes"] for v in r["videos"].values() if v.get("type") == "video")
    print("built %s  recipes=%d  videos=%d  size=%.1fKB" % (dst, len(recipes["recipes"]), n_video, len(out) / 1024))


if __name__ == "__main__":
    main()
