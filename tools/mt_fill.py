#!/usr/bin/env python3
"""TheMealDB 레시피의 영어 텍스트를 한국어로 채우는 번역 캐시 작업기.

사용: python3 tools/mt_fill.py [초제한]
  · data/public_recipes.json + data/recipes_v1_backup.json 안의 영어 원문을 모아
    data/translation_cache.json 에 번역을 채운다(재실행하면 이어서 진행).
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    limit = float(sys.argv[1]) if len(sys.argv) > 1 else 240.0
    import time
    t0 = time.time()
    d = json.load(open(os.path.join(ROOT, "data/public_recipes.json"), encoding="utf-8"))
    recipes = [x for x in d["recipes"] if "TheMealDB" in x.get("source", "")]
    texts = []
    seen = set()

    def add(t):
        if t and t not in seen:
            seen.add(t)
            texts.append(t)

    for x in recipes:
        add(x["name"])
        for s in x["steps"]:
            add(s)
        for s in x["ingredients"]:
            add(s)
        add(x.get("tip") or "")

    cache = _mt.load_cache()
    todo = [t for t in texts if t not in cache]
    print("전체 %d · 남은 %d · 캐시 %d" % (len(texts), len(todo), len(cache)))

    # 시간 제한 안에서 조금씩
    done = 0
    while time.time() - t0 < limit:
        chunk = [t for t in todo if t not in cache][:400]
        if not chunk:
            break
        _mt.translate_many(chunk, cache, log=print if done % 1200 == 0 else None)
        done += len(chunk)
        print("진행: 누적 %d / %d (%.0fs)" % (done, len(todo), time.time() - t0), flush=True)
    left = len([t for t in todo if t not in cache])
    print("남은 %d%s" % (left, "  ← 다시 실행하세요" if left else "  · 번역 완료"))


if __name__ == "__main__":
    main()
