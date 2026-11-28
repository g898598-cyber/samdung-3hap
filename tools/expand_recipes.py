#!/usr/bin/env python3
"""v1.1 확장: data/new_recipes/*.json 을 data/recipes.json 에 병합한다.

- 기존 18개는 그대로 유지(사진·검증된 유튜브 링크), 두 개 밥 요리만 카테고리를 옮긴다.
- 82개 신규 레시피에 순번/이미지 경로를 검사하고 country(나라)를 붙인다.
- 이미지 생성 프롬프트는 data/image_prompts.json 으로 분리(앱 데이터에는 넣지 않는다).
- meta.version 을 1.1.0 으로 올린다. 여러 번 실행해도 결과가 같다(id 기준 교체).
"""
import json, os, glob, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(ROOT, "data", "recipes.json")
SRC = os.path.join(ROOT, "data", "new_recipes")
CATS = ["고기", "국·찌개", "반찬", "면·분식", "밥·덮밥·간식"]

COUNTRY = {
    "tangsuyuk": "중식", "kkanpunggi": "중식", "mapo-tofu": "중식", "ganjjazang": "중식",
    "donkkaseu": "일식", "yaki-udon": "일식", "gyudon": "일식", "curry-rice": "일식",
    "omurice": "일식", "tuna-mayo-deopbap": "일식", "kimchi-udon": "일식",
    "hambak-steak": "양식",
}


def main():
    data = json.load(open(CORE, encoding="utf-8"))

    new, prompts = [], {}
    for path in sorted(glob.glob(os.path.join(SRC, "part*.json"))):
        for r in json.load(open(path, encoding="utf-8")):
            if r.get("img"):
                prompts[r["id"]] = r.pop("img")
            new.append(r)
    print("신규 파일:", len(glob.glob(os.path.join(SRC, "part*.json"))), " 레시피:", len(new))

    new_ids = {r["id"] for r in new}
    existing = [r for r in data["recipes"] if r["id"] not in new_ids]
    print("기존 레시피 유지:", len(existing))
    for r in existing:
        r.pop("img", None)

    ids = set()
    problems = []
    for r in new:
        if r["id"] in ids:
            problems.append("duplicate id " + r["id"])
        ids.add(r["id"])
        r["name"] = r["name"].strip()
        for group in ("main", "sauce"):
            for ing in r["ingredients"][group]:
                ing["n"] = ing["n"].strip()
        if r["category"] not in CATS:
            problems.append("bad category %s %s" % (r["id"], r["category"]))
        if not r["steps"]:
            problems.append("no steps " + r["id"])
        if len(r["steps"]) < 4:
            problems.append("few steps " + r["id"])
        if len(r["ingredients"]["main"]) < 2:
            problems.append("few ingredients " + r["id"])
        for k in ("chuchu", "eonam", "ttakdaki", "okjubu"):
            if not (r.get("tips") or {}).get(k):
                problems.append("missing tip %s/%s" % (r["id"], k))
    if problems:
        print("! 문제:", problems)
        return 1

    # 기존 18개 중 밥 요리 두 개는 '밥·덮밥·간식' 으로 분류를 바로잡는다
    for r in existing:
        if r["id"] in ("ganjang-gyeranbap", "kimchi-bokkeumbap"):
            r["category"] = "밥·덮밥·간식"

    merged = existing + new
    for i, r in enumerate(merged, 1):
        r["rank"] = i
        r["country"] = COUNTRY.get(r["id"], "한식")

    data["recipes"] = merged
    data["meta"]["version"] = "1.1.0"
    json.dump(data, open(CORE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(prompts, open(os.path.join(ROOT, "data", "image_prompts.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    from collections import Counter
    print("총 레시피:", len(merged))
    print("카테고리:", dict(Counter(r["category"] for r in merged)))
    print("나라:", dict(Counter(r["country"] for r in merged)))
    miss = [r["id"] for r in merged if not os.path.exists(os.path.join(ROOT, r.get("image") or "x"))]
    print("이미지 없음:", len(miss))
    return 0


if __name__ == "__main__":
    sys.exit(main())
