#!/usr/bin/env python3
"""모든 레시피에 '짧고 빠른 영상(숏폼)' 하나씩 연결한다.
   - 유튜브 검색 결과에서 3분 이내 영상을 우선 고르고
   - oEmbed로 실제 존재하는 영상인지 확인한 뒤 data/shorts.json 에 저장
   python3 tools/fetch_shorts_v19.py [--redo]
"""
import json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".cache_shorts")
os.makedirs(CACHE, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
      "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8"}

# 검색어를 직접 지정해야 정확한 것들
QUERY = {
    "chicken-mayo": "치킨마요덮밥", "spam-mayo": "스팸마요덮밥", "ganjang-egg-rice": "간장계란볶음밥",
    "tuna-kimchi-rice": "참치김치볶음밥", "vienna-roll": "만두피 비엔나롤", "lemon-tart": "레몬타르트",
    "burrata-salad": "부라타 치즈 샐러드", "dubai-cookie": "두바이 쫀득쿠키", "strawberry-tanghulu": "딸기 탕후루",
    "croffle": "에어프라이어 크로플", "egg-tart": "에어프라이어 에그타르트", "marshmallow-cookie": "마시멜로 쿠키",
    "cup-tiramisu": "컵 티라미수", "yogurt-cheesecake": "노오븐 치즈케이크", "souffle-pancake": "수플레 팬케이크",
    "choco-strawberry": "초코 딸기", "yakgwa": "약과 만들기", "bungeoppang": "붕어빵 만들기",
    "hotteok": "호떡 만들기", "garlic-baguette": "마늘 바게트", "bread-pizza": "식빵 피자",
    "scone": "스콘 만들기", "cream-cheese-garlic-bread": "크림치즈 갈릭브레드", "tteokguk": "떡국",
    "songpyeon": "송편 만들기", "strawberry-cake": "딸기 생크림 케이크", "magic-soy": "만능간장",
    "jeyuk-sauce": "제육 양념장", "tteokbokki-sauce": "떡볶이 양념장", "sesame-salt-sauce": "참기름장",
    "garlic-sauce": "갈릭버터소스", "mayak-egg": "마약계란장",
    "cream-chicken-steak": "크림 닭다리살 스테이크", "tuna-steak": "참치 스테이크",
    "chadol-sukju-bokkeum": "차돌박이 숙주볶음",
}


def fetch(url, key, redo=False):
    p = os.path.join(CACHE, re.sub(r"[^0-9A-Za-z가-힣_-]", "_", key)[:120] + ".html")
    if not redo and os.path.exists(p) and os.path.getsize(p) > 20000:
        return open(p, encoding="utf-8", errors="ignore").read()
    req = urllib.request.Request(url, headers=UA)
    data = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "ignore")
    open(p, "w", encoding="utf-8").write(data)
    time.sleep(0.5)
    return data


def parse(page):
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", page, re.S)
    if not m:
        return []
    try:
        d = json.loads(m.group(1))
    except Exception:
        return []
    out = []

    def walk(o):
        if isinstance(o, dict):
            v = o.get("videoRenderer")
            if v:
                t = v.get("title", {})
                txt = "".join(r.get("text", "") for r in (t.get("runs") or [])) or t.get("simpleText", "")
                ln = v.get("lengthText", {}).get("simpleText", "")
                sec = 0
                if ln:
                    parts = [int(x) for x in re.findall(r"\d+", ln)]
                    if len(parts) == 2:
                        sec = parts[0] * 60 + parts[1]
                    elif len(parts) == 3:
                        sec = parts[0] * 3600 + parts[1] * 60 + parts[2]
                ch = "".join(r.get("text", "") for r in (v.get("ownerText", {}).get("runs") or []))
                out.append({"id": v.get("videoId"), "title": txt, "sec": sec, "ch": ch})
            for x in o.values():
                walk(x)
        elif isinstance(o, list):
            for x in o:
                walk(x)

    walk(d)
    return [x for x in out if x["id"]]


def oembed(vid):
    url = "https://www.youtube.com/oembed?" + urllib.parse.urlencode(
        {"url": "https://www.youtube.com/watch?v=" + vid, "format": "json"})
    try:
        req = urllib.request.Request(url, headers=UA)
        d = json.load(urllib.request.urlopen(req, timeout=20))
        return {"title": d.get("title", ""), "author": d.get("author_name", "")}
    except Exception:
        return None


def pick(cands, keys):
    def score(c):
        s = 0
        if any(k and k in c["title"] for k in keys):
            s += 100
        if 0 < c["sec"] <= 61:
            s += 60
        elif 0 < c["sec"] <= 120:
            s += 40
        elif 0 < c["sec"] <= 180:
            s += 20
        elif c["sec"] == 0:
            s += 10
        elif c["sec"] > 600:
            s -= 40
        if "shorts" in c["title"].lower() or "#shorts" in c["title"]:
            s += 8
        return s
    cands = [c for c in cands if c["sec"] == 0 or c["sec"] <= 400]
    cands.sort(key=score, reverse=True)
    return cands[0] if cands else None


def main():
    redo = "--redo" in sys.argv   # 캐시를 무시하고 '없는 것'만 다시 찾는다(기존 결과는 유지)
    recipes = json.load(open(os.path.join(ROOT, "data", "recipes.json"), encoding="utf-8"))["recipes"]
    out_path = os.path.join(ROOT, "data", "shorts.json")
    cur = {}
    if os.path.exists(out_path):
        cur = json.load(open(out_path, encoding="utf-8"))
    res, miss, bad = {}, [], []
    for i, r in enumerate(recipes):
        rid = r["id"]
        if rid in cur and cur[rid].get("videoId"):
            res[rid] = cur[rid]
            continue
        aka = (r.get("aka") or "").split()
        dish = QUERY.get(rid) or (aka[0] if aka else re.sub(r"[!?~]", "", r["name"]).split()[-1])
        q = dish + " 레시피"
        url = "https://www.youtube.com/results?" + urllib.parse.urlencode({"search_query": q})
        cands = []
        for attempt, extra in enumerate(["", "&sp=EgIYAQ%3D%3D", "&sp=EgQIBBAB"]):
            try:
                page = fetch(url + extra, "s_%s_%d" % (rid, attempt), redo or attempt == 0)
                cands = parse(page)
            except Exception as e:
                print("!", rid, "검색실패", str(e)[:50])
                cands = []
            if cands:
                break
            q = dish + (" 만들기" if attempt == 1 else " 레시피 초간단")
            url = "https://www.youtube.com/results?" + urllib.parse.urlencode({"search_query": q})
            time.sleep(0.4)
        keys = [k for k in ([dish] + aka) if len(k) >= 2]
        c = pick(cands, keys)
        if not c:
            miss.append(rid)
            print("-", rid, dish, "후보없음")
            continue
        meta = oembed(c["id"])
        if not meta:
            miss.append(rid)
            print("-", rid, dish, "oEmbed 실패", c["id"])
            continue
        if not any(k in c["title"] for k in keys):
            bad.append((rid, dish, c["title"][:40]))
        res[rid] = {"videoId": c["id"], "title": meta["title"], "author": meta["author"],
                    "sec": c["sec"], "url": "https://www.youtube.com/watch?v=" + c["id"],
                    "query": dish}
        json.dump(res, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(i + 1, "/", len(recipes), rid, dish, c["sec"], "s", meta["author"][:20], "|", meta["title"][:36])
    json.dump(res, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("저장", len(res), "· 실패", miss, "· 제목 불일치", len(bad))
    for b in bad:
        print("  ?", b)


if __name__ == "__main__":
    main()
