#!/usr/bin/env python3
"""삼둥이의3합 v1.1 - 공개 레시피 데이터 정제 스크립트

수집원(모두 공개 데이터, 앱 실행 중 외부 요청 없음)
  1) 식품의약품안전처 '조리식품의 레시피' DB - 식품안전나라 공개 화면
     tools/fetch_foodsafety_pages.py 로 받아 둔 .cache_fs/ 를 읽는다 (1,156건)
  2) TheMealDB 무료 공개 API (해외 요리)

정제
  - 이름 정규화 중복 제거: 직접 만든 100개와 같은 이름은 공개 데이터에서 뺀다
  - 조리 단계 2개 미만은 버린다
  - 나라 분류: 한식 / 중식 / 일식 / 양식 / 동남아·기타
  - 결과: data/public_recipes.json
"""
import json, os, re, html, time, urllib.request, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".cache_fs")
OUT = os.path.join(ROOT, "data", "public_recipes.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
COUNTRIES = ["한식", "중식", "일식", "양식", "동남아·기타"]

PAT_MAP = {
    "반찬": "반찬", "국&찌개": "국·찌개", "국·찌개": "국·찌개", "국": "국·찌개", "찌개": "국·찌개",
    "밥": "밥·덮밥·간식", "죽": "밥·덮밥·간식", "덮밥": "밥·덮밥·간식", "김밥": "밥·덮밥·간식",
    "면": "면·분식", "국수": "면·분식", "만두": "면·분식", "떡": "면·분식", "분식": "면·분식",
    "후식": "밥·덮밥·간식", "음료": "밥·덮밥·간식", "일품": "고기", "구이": "고기",
    "볶음": "고기", "조림": "반찬", "무침": "반찬", "나물": "반찬", "김치": "반찬",
    "장아찌": "반찬", "젓갈": "반찬", "튀김": "고기", "찜": "고기", "샐러드": "반찬",
}

# 이름으로 나라를 보정 (한식 DB 안에 섞여 있는 중식·일식·양식)
COUNTRY_HINT = [
    ("중식", ["짜장", "짬뽕", "탕수육", "깐풍", "마파", "볶음면", "울면", "군만두", "딤섬",
              "춘권", "깐쇼", "고추잡채", "팔보채", "양장피", "훠궈"]),
    ("일식", ["돈가스", "돈까스", "우동", "라멘", "스시", "초밥", "가라아게", "규동", "덮밥丼",
              "오니기리", "미소", "다시마 육수 덮밥", "야키", "소바", "모찌", "가츠"]),
    ("양식", ["파스타", "스파게티", "리조또", "스테이크", "오믈렛", "그라탕", "샌드위치",
              "샐러드 드레싱", "카르파치오", "브루스케타", "커리 라이스", "카레라이스"]),
]

TM_KIND = {
    "Beef": "소고기", "Chicken": "닭고기", "Pork": "돼지고기", "Lamb": "양고기",
    "Seafood": "해산물", "Goat": "염소고기", "Pasta": "파스타", "Dessert": "디저트",
    "Breakfast": "아침", "Side": "곁들임", "Starter": "애피타이저", "Vegan": "비건",
    "Vegetarian": "채식", "Miscellaneous": "기타",
}

AREA_COUNTRY = {
    "Korean": "한식", "Chinese": "중식", "Japanese": "일식",
    "Italian": "양식", "French": "양식", "Spanish": "양식", "Greek": "양식", "Portuguese": "양식",
    "British": "양식", "American": "양식", "Canadian": "양식", "Irish": "양식", "Dutch": "양식",
    "Polish": "양식", "Russian": "양식", "German": "양식", "Croatian": "양식", "Ukrainian": "양식",
    "Norwegian": "양식", "Swedish": "양식", "Finnish": "양식", "Danish": "양식", "Hungarian": "양식",
    "Belgian": "양식", "Austrian": "양식", "Swiss": "양식", "Slovak": "양식", "Slovenian": "양식",
    "Lithuanian": "양식", "Latvian": "양식", "Estonian": "양식", "Czech": "양식", "Romanian": "양식",
    "Bulgarian": "양식", "Serbian": "양식", "Maltese": "양식", "Icelandic": "양식", "Welsh": "양식",
    "Scottish": "양식", "English": "양식", "Belarusian": "양식", "Bosnian": "양식",
    "Macedonian": "양식", "Montenegrin": "양식", "Albanian": "양식", "Kosovan": "양식",
    "Moldovan": "양식", "Cypriot": "양식", "Luxembourgish": "양식", "Andorran": "양식",
    "Monégasque": "양식", "Sammarinese": "양식", "Vatican": "양식", "Liechtensteiner": "양식",
}
TAG_RE = re.compile(r"<[^>]+>")


def clean(s):
    if s is None:
        return ""
    s = TAG_RE.sub("", str(s))
    s = html.unescape(s).replace("\r", "\n").replace("\u00a0", " ")
    s = re.sub(r"[ \t]+", " ", s)
    return re.sub(r"\n{2,}", "\n", s).strip()


def norm(name):
    s = clean(name).lower()
    s = re.sub(r"\(.*?\)|\[.*?\]", "", s)
    s = re.sub(r"[\s\-_·,./~]", "", s)
    return s


def guess_country(name, default="한식"):
    for country, keys in COUNTRY_HINT:
        for k in keys:
            if k in name:
                return country
    return default


def round_num(v):
    """'297.2 kcal' -> '297' 처럼 정수로 (목록에서 지저분한 소수 방지)"""
    s = re.sub(r"[^0-9.]", "", str(v or ""))
    if not s:
        return ""
    try:
        return str(int(round(float(s))))
    except Exception:
        return ""


def split_items(text, limit=40):
    text = clean(text)
    if not text:
        return []
    parts = re.split(r",\s*(?![^()]*\))", text)   # 괄호 안 쉼표는 자르지 않는다
    out = []
    for p in parts:
        p = p.strip(" •·-")
        if not p or len(p) > 120:
            continue
        out.append(p)
    return out[:limit]


def harvest_foodsafety():
    lp = os.path.join(CACHE, "list.json")
    if not os.path.exists(lp):
        print("! .cache_fs/list.json 이 없습니다. tools/fetch_foodsafety_pages.py 를 먼저 실행하세요.")
        return []
    rows = json.load(open(lp, encoding="utf-8"))["rows"]
    out = []
    for r in rows:
        seq = str(r.get("rcp_seq"))
        dp = os.path.join(CACHE, "detail", seq + ".json")
        if not os.path.exists(dp):
            continue
        d = json.load(open(dp, encoding="utf-8"))
        steps = [clean(s) for s in d.get("steps") or [] if len(clean(s)) >= 4]
        if len(steps) < 2:
            continue
        name = clean(r.get("rcp_nm"))
        if not name:
            continue
        pat = clean(r.get("rcp_pat_nm"))
        nut = d.get("nutrition") or {}
        out.append({
            "id": "fs-" + seq,
            "name": name,
            "country": guess_country(name),
            "category": PAT_MAP.get(pat, "반찬"),
            "kind": pat.replace("&", "·"),
            "method": clean(r.get("rcp_way_nm")),
            "kcal": round_num(nut.get("kcal")),
            "na": round_num(nut.get("na")),
            "ingredients": split_items(d.get("ingredients")),
            "steps": steps[:20],
            "tip": clean(d.get("tip")),
            "tags": [t for t in re.split(r"[\s,#]+", clean(r.get("hash_tag"))) if t][:6],
            "hit": int(re.sub(r"[^0-9]", "", str(r.get("hit") or 0)) or 0),
            "source": "식품의약품안전처 조리식품의 레시피 DB",
            "sourceUrl": "https://www.foodsafetykorea.go.kr/portal/cookrcp/cookrcpInfoDtl.do?menu_grp=MENU_NEW03&menu_no=3608&rcp_seq=" + seq,
        })
    print("식약처 정제:", len(out), "/", len(rows))
    return out


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", errors="ignore")
        except Exception:
            if a == 2:
                return None
            time.sleep(1.2)


def harvest_themealdb():
    cache = os.path.join(CACHE, "themealdb.json")
    if os.path.exists(cache):
        meals = json.load(open(cache, encoding="utf-8"))
    else:
        meals, seen = [], set()
        for ch in "abcdefghijklmnopqrstuvwxyz":
            txt = fetch("https://www.themealdb.com/api/json/v1/1/search.php?f=%s" % ch)
            if txt:
                try:
                    for m in (json.loads(txt).get("meals") or []):
                        if m.get("idMeal") not in seen:
                            seen.add(m.get("idMeal"))
                            meals.append(m)
                except Exception:
                    pass
        json.dump(meals, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
    out = []
    for m in meals:
        mid = str(m.get("idMeal"))
        name = clean(m.get("strMeal"))
        area = clean(m.get("strArea")) or "Miscellaneous"
        country = AREA_COUNTRY.get(area, "동남아·기타")
        ing = []
        for i in range(1, 21):
            a = clean(m.get("strIngredient%d" % i))
            q = clean(m.get("strMeasure%d" % i))
            if not a:
                continue
            ing.append((q + " " + a).strip() if q else a)
        raw = clean(m.get("strInstructions"))
        steps = []
        for line in re.split(r"\n+|(?<=[.!?])\s+(?=[0-9A-Z])", raw):
            line = re.sub(r"^\s*(STEP\s*)?\d+[\.\):\-]\s*", "", line.strip())
            if len(line) >= 8:
                steps.append(line)
        if len(steps) < 2 or len(ing) < 2:
            continue
        kind = clean(m.get("strCategory"))
        cat = "밥·덮밥·간식" if kind in ("Dessert", "Breakfast") else ("반찬" if kind in ("Side", "Starter", "Vegetarian", "Vegan") else "고기")
        out.append({
            "id": "tm-" + mid,
            "name": name,
            "country": country,
            "category": cat if country != "양식" or cat == "양식" else cat,
            "kind": TM_KIND.get(kind, kind),
            "method": "",
            "kcal": "",
            "na": "",
            "area": area,
            "ingredients": ing,
            "steps": steps[:20],
            "tip": clean(m.get("strTags") or ""),
            "tags": [t.strip() for t in (clean(m.get("strTags") or "")).split(",") if t.strip()][:6],
            "hit": 0,
            "source": "TheMealDB 공개 요리 데이터",
            "sourceUrl": clean(m.get("strSource")) or ("https://www.themealdb.com/meal/" + mid),
        })
    print("TheMealDB 정제:", len(out), "/", len(meals))
    return out


def main():
    core = json.load(open(os.path.join(ROOT, "data", "recipes.json"), encoding="utf-8"))["recipes"]
    seen = {norm(r["name"]) for r in core}
    fs = harvest_foodsafety()
    tm = harvest_themealdb()

    # 한식은 조회수 순으로(대표 요리 먼저), 나머지는 이름 순
    fs.sort(key=lambda r: (-r["hit"], r["name"]))
    tm.sort(key=lambda r: (COUNTRIES.index(r["country"]), r["name"]))

    merged = []
    for r in fs + tm:
        k = norm(r["name"])
        if not k or k in seen:
            continue
        seen.add(k)
        merged.append(r)
    for i, r in enumerate(merged, 1):
        r["rank"] = i

    from collections import Counter
    meta = {
        "title": "공개 레시피 아카이브",
        "sources": [
            {"name": "식품의약품안전처 조리식품의 레시피 DB", "count": len(fs), "license": "이용허락범위 제한 없음",
             "url": "https://www.foodsafetykorea.go.kr/portal/cookrcp/cookRcpInfoList.do"},
            {"name": "TheMealDB", "count": len(tm), "license": "무료 공개 API(test key)",
             "url": "https://www.themealdb.com/"},
        ],
        "fetched": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "count": len(merged),
        "byCountry": dict(Counter(r["country"] for r in merged)),
    }
    json.dump({"meta": meta, "recipes": merged}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False,
              separators=(",", ":"))
    print("saved %s count=%d %.2fMB" % (OUT, len(merged), os.path.getsize(OUT) / 1048576))
    print("나라:", dict(Counter(r["country"] for r in merged)))
    print("분류:", dict(Counter(r["category"] for r in merged)))


if __name__ == "__main__":
    main()
