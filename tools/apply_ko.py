#!/usr/bin/env python3
"""번역 캐시를 data/public_recipes.json 에 반영한다.

  python3 tools/mt_fill.py   # 1) 번역 캐시 채우기 (영어 → 한국어 원문)
  python3 tools/apply_ko.py  # 2) 후보정해서 데이터에 반영
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mt  # noqa: E402
import kcook  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "public_recipes.json")
SRC = os.path.join(ROOT, "data", "public_recipes.en.json")


def main():
    d = json.load(open(SRC, encoding="utf-8"))
    cache = _mt.load_cache()

    # 1) 'To serve X' 같은 껍데기 줄의 알맹이부터 번역
    cores = set()
    for x in d["recipes"]:
        if "TheMealDB" not in x.get("source", ""):
            continue
        for i in x["ingredients"]:
            sp = kcook.split_prefix(i)
            if sp and sp[1] not in cache:
                cores.add(sp[1])
    if cores:
        print("껍데기 재료 알맹이 번역:", len(cores))
        _mt.translate_many(sorted(cores), cache, log=print)

    # 2) 레시피 반영
    n = 0
    miss = []
    for x in d["recipes"]:
        if "TheMealDB" not in x.get("source", ""):
            continue
        n += 1
        en_name = x.get("nameEn") or x["name"]
        x["nameEn"] = en_name
        x["name"] = kcook.name(cache.get(en_name) or en_name, en_name)

        new_ing = []
        for i in x["ingredients"]:
            sp = kcook.split_prefix(i)
            if sp:
                fmt, core = sp
                line = fmt.format(kcook.ingredient(cache.get(core, core), core))
            else:
                line = kcook.ingredient(cache.get(i) or i, i)
            new_ing.append(line)
        x["ingredients"] = new_ing

        x["steps"] = [kcook.polish(cache.get(s) or s, s) for s in x["steps"]]
        if x.get("tip"):
            x["tipEn"] = x["tip"]
            x["tip"] = kcook.polish(cache.get(x["tip"]) or x["tip"], x["tip"])
        if x.get("tags"):
            x["tags"] = [kcook.TAGS.get(t, t) for t in x["tags"]]

        for t in [x["name"]] + x["ingredients"] + x["steps"]:
            if not re.search(r"[가-힣]", t):
                miss.append(t)

    meta = d.setdefault("meta", {})
    meta["translated"] = "TheMealDB 레시피 786건 한국어 번역·현지화 (2026-11-28)"
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
    print("번역 반영 %d건 · 한글 없는 줄 %d개" % (n, len(miss)))
    if miss:
        print("예:", miss[:8])


if __name__ == "__main__":
    main()
