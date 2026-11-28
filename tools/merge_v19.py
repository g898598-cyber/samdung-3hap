#!/usr/bin/env python3
"""v1.9.0 — 신규 레시피 병합 + 전체 레시피에 새 카테고리(cats)·파티(party) 태그 부여
   python3 tools/merge_v19.py
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "data", "recipes.json")
NEW = os.path.join(ROOT, "data", "new_recipes", "part8_viral.json")

JJIGAE = {
    "kimchi-jjigae", "doenjang-jjigae", "sundubu-jjigae", "budae-jjigae", "dongtae-jjigae",
    "cheonggukjang", "chamchi-kimchi-jjigae", "chadol-doenjang-jjigae", "biji-jjigae",
    "kimchi-jjim", "mapo-tofu",
}
BAP = {
    "kimchi-bokkeumbap", "bibimbap", "tuna-mayo-deopbap", "jeyuk-deopbap", "curry-rice",
    "omurice", "saewoo-bokkeumbap", "gyudon", "ganjang-gyeranbap", "gimbap", "tuna-jumeokbap",
}
BAKERY_EXTRA = {"gilgeori-toast"}
SOUP = {
    "miyeokguk", "kongnamul-guk", "sogogi-muguk", "bukeo-guk", "siraegi-guk", "auk-guk",
    "sundaeguk", "galbitang", "gamjatang", "samgyetang", "yukgaejang", "janchi-guksu",
    "kalguksu", "sujebi", "bibim-guksu", "kong-guksu", "jjolmyeon", "rabokki", "yaki-udon",
    "ganjjajang", "mul-naengmyeon", "yeolmu-guksu", "kimchi-udon", "bibim-naengmyeon",
    "tteok-ramyeon",
}

PARTY = {
    "설": ["galbi-jjim", "japchae", "kimchi-jeon", "haemul-pajeon", "donggeurangttaeng",
           "kkakdugi", "sogogi-jangjorim", "quail-jangjorim"],
    "추석": ["galbi-jjim", "japchae", "haemul-pajeon", "gosari-namul", "sigeumchi-namul",
             "donggeurangttaeng"],
    "생일": ["miyeokguk", "sobulgogi", "japchae", "galbi-jjim"],
    "크리스마스": ["crispy-chicken", "donkkaseu", "tangsuyuk", "hambak-steak"],
}


def cats_for(r):
    if r.get("cats"):
        return r["cats"]
    c = r.get("category")
    rid = r["id"]
    out = []
    if c == "고기":
        out = ["메인요리"]
    elif c == "반찬":
        out = ["반찬"]
    elif c == "국·찌개":
        out = ["국"] + (["찌개"] if rid in JJIGAE else [])
    elif c == "면·분식":
        out = ["메인요리"]
    elif c == "밥·덮밥·간식":
        out = ["밥"] if rid in BAP else ["메인요리"]
    else:
        out = ["메인요리"]
    if rid in BAKERY_EXTRA:
        out.append("베이커리")
    return out


def main():
    data = json.load(open(P, encoding="utf-8"))
    new = json.load(open(NEW, encoding="utf-8"))
    have = {r["id"] for r in data["recipes"]}
    added = 0
    for r in new:
        if r["id"] in have:
            continue
        data["recipes"].append(r)
        added += 1
    for r in data["recipes"]:
        r["cats"] = cats_for(r)
        if not r.get("party") and r["id"] in {i for v in PARTY.values() for i in v}:
            r["party"] = [k for k, v in PARTY.items() if r["id"] in v]
        if r.get("party"):
            # 파티 목록에 들어 있으면 파티 카테고리에서도 찾을 수 있게
            if "파티" not in r["cats"]:
                r["cats"].append("파티")
    data["meta"]["version"] = "1.9.0"
    data["meta"]["updated"] = "2026-11-29"
    json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("added", added, "· total", len(data["recipes"]))
    from collections import Counter
    c = Counter()
    for r in data["recipes"]:
        for k in r["cats"]:
            c[k] += 1
    print(dict(c))


if __name__ == "__main__":
    main()
