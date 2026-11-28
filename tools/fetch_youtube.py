#!/usr/bin/env python3
"""삼둥이의3합 - 4인 유튜브 원본영상 링크 수집/검증 스크립트.

- 채널 검색 페이지(@handle/search?query=요리명)를 읽어 실제 영상 ID와 제목을 뽑고
- oEmbed API로 영상이 실제 존재하는지 검증한 뒤 data/youtube_links.json 으로 저장한다.
- 영상을 못 찾은 (요리 × 사람) 조합은 채널 검색 URL로 대체한다(항상 열리는 링크).
"""
import json, re, sys, time, urllib.parse, urllib.request, os, html

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
HDRS = {"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8"}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".cache_yt")
os.makedirs(CACHE, exist_ok=True)

PEOPLE = {
    "chuchu":  {"name": "추추의 한끼식사",       "handle": "@chuchu_cook",   "color": "#E8571F"},
    "eonam":   {"name": "어남선생 류수영",       "handle": None,             "color": "#1F6FEB"},
    "ttakdaki":{"name": "1분요리 뚝딱이형",      "handle": "@1mincook",      "color": "#0E9F6E"},
    "okjubu":  {"name": "옥주부(정종철)",        "handle": "@옥주부-odj",     "color": "#B45309"},
}

# 요리 id -> 검색어(정확도용) 및 제목 매칭 키워드
DISHES = {
    "jeyuk":              ("제육볶음", ["제육"]),
    "kimchi-jjigae":      ("김치찌개", ["김치찌개", "김치 찌개"]),
    "dubu-jorim":         ("두부조림", ["두부조림", "두부 조림"]),
    "tteokbokki":         ("떡볶이",   ["떡볶이"]),
    "gyeranmari":         ("계란말이", ["계란말이", "달걀말이"]),
    "doenjang-jjigae":    ("된장찌개", ["된장찌개", "된장 찌개"]),
    "eomuk-bokkeum":      ("어묵볶음", ["어묵볶음", "어묵볶", "오뎅볶"]),
    "ganjang-gyeranbap":  ("간장계란밥", ["계란밥", "간장밥", "계란 간장"]),
    "dakbokkeumtang":     ("닭볶음탕", ["닭볶음탕", "닭도리탕", "찜닭"]),
    "sundubu-jjigae":     ("순두부찌개", ["순두부"]),
    "japchae":            ("잡채",     ["잡채"]),
    "kimchi-bokkeumbap":  ("김치볶음밥", ["김치볶음밥", "김치 볶음밥"]),
    "sobulgogi":          ("소불고기", ["불고기"]),
    "miyeokguk":          ("미역국",   ["미역국"]),
    "myeolchi-bokkeum":   ("멸치볶음", ["멸치볶음", "멸치볶", "잔멸치"]),
    "janchi-guksu":       ("잔치국수", ["잔치국수", "국수"]),
    "gamja-jorim":        ("감자조림", ["감자조림", "감자 조림"]),
    "kongnamul-guk":      ("콩나물국", ["콩나물국", "콩나물 국"]),
}


def fetch(url, cache_key):
    path = os.path.join(CACHE, cache_key + ".html")
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        return open(path, encoding="utf-8", errors="ignore").read()
    req = urllib.request.Request(url, headers=HDRS)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read().decode("utf-8", errors="ignore")
    open(path, "w", encoding="utf-8").write(data)
    time.sleep(0.4)
    return data


def _unesc(s):
    try:
        return json.loads('"' + s.replace('"', '\\"').replace('\\\\"', '\\"') + '"')
    except Exception:
        try:
            return s.encode().decode('unicode_escape')
        except Exception:
            return s


def parse_videos(page):
    """(videoId, title) 목록을 등장 순서대로 돌려준다. (여러 렌더러 형태 대응)"""
    out = []
    for m in re.finditer(r'"videoId":"([A-Za-z0-9_-]{11})"', page):
        vid = m.group(1)
        win = page[m.end():m.end() + 1500]
        t = ""
        mt = re.search(r'"title":\{"runs":\[\{"text":"((?:[^"\\]|\\.)*)"', win)
        if mt:
            t = _unesc(mt.group(1))
        if not t:
            ma = re.search(r'"accessibilityText":"((?:[^"\\]|\\.)*)"', win)
            if ma:
                t = _unesc(ma.group(1))
        out.append((vid, t))
    seen, uniq = {}, []
    for vid, title in out:
        if vid not in seen:
            seen[vid] = len(uniq)
            uniq.append((vid, title))
        elif len(title) > len(uniq[seen[vid]][1]):
            uniq[seen[vid]] = (vid, title)
    return uniq


def oembed(vid):
    url = "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=%s&format=json" % vid
    try:
        req = urllib.request.Request(url, headers=HDRS)
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


def channel_search_url(person, query):
    p = PEOPLE[person]
    return "https://www.youtube.com/%s/search?query=%s" % (p["handle"], urllib.parse.quote(query))


def find_for(person, dish_id):
    query, keywords = DISHES[dish_id]
    if person == "eonam":
        # 어남선생은 개인 채널이 없어 KBS '신상출시 편스토랑' 공식 영상으로 연결
        q = "어남선생 류수영 %s 레시피" % query
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(q)
        page = fetch(url, "search_eonam_%s" % dish_id)
        cands = []
        for vid, title in parse_videos(page):
            if "어남선생" in title and any(k in title for k in keywords + [query]):
                cands.append((vid, title))
        fallback = "https://www.youtube.com/results?search_query=" + urllib.parse.quote("어남선생 류수영 " + query + " 레시피")
        return cands, fallback

    url = channel_search_url(person, query)
    if person == "okjubu":
        # 한글 핸들은 퍼센트 인코딩해서 요청
        url = "https://www.youtube.com/%s/search?query=%s" % (
            urllib.parse.quote(PEOPLE[person]["handle"]), urllib.parse.quote(query))
    page = fetch(url, "%s_%s" % (person, dish_id))
    allv = parse_videos(page)
    exact = [c for c in allv if any(k in c[1] for k in keywords)]
    # '말고', 먹방(mukbang)류는 레시피 영상이 아니므로 뒤로 밀어 둔다
    bad = ("말고", "먹방", "mukbang", "MUKBANG", "리뷰")
    good = [c for c in exact if not any(b in c[1] for b in bad)]
    return (good + [c for c in exact if c not in good]) or allv[:3], channel_search_url(person, query)


OVERRIDES = {
    # (요리, 사람) -> ("video", videoId) 또는 ("search", 검색어)
    ("doenjang-jjigae", "eonam"): ("video", "k5_Kz_XXymY"),
    ("dakbokkeumtang", "eonam"): ("video", "DO5V72HepS8"),
    ("sobulgogi", "eonam"): ("video", "0nwnQ_K2O4w"),
    ("jeyuk", "okjubu"): ("video", "hyITVVWyFic"),
    ("gyeranmari", "okjubu"): ("search", "옥주부 계란말이 레시피"),
    ("ganjang-gyeranbap", "okjubu"): ("search", "옥주부 간장계란밥"),
    ("janchi-guksu", "okjubu"): ("search", "옥주부 잔치국수"),
    ("kongnamul-guk", "okjubu"): ("search", "옥주부 콩나물국"),
}


def main(only=None):
    result = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "recipes": {}}
    missing = []
    for dish in DISHES:
        if only and dish not in only:
            continue
        entry = {}
        for person in PEOPLE:
            ov = OVERRIDES.get((dish, person))
            if ov and ov[0] == "video":
                info = oembed(ov[1])
                if info and info.get("title"):
                    entry[person] = {"type": "video", "videoId": ov[1], "title": info.get("title"),
                                     "author": info.get("author_name"),
                                     "url": "https://www.youtube.com/watch?v=%s" % ov[1]}
                    continue
            if ov and ov[0] == "search":
                entry[person] = {"type": "search", "title": "%s에서 '%s' 영상 찾기" % (PEOPLE[person]["name"], DISHES[dish][0]),
                                 "url": "https://www.youtube.com/results?search_query=" + urllib.parse.quote(ov[1])}
                continue
            cands, fallback = find_for(person, dish)
            picked = None
            for vid, title in cands[:6]:
                info = oembed(vid)
                if info and info.get("title"):
                    picked = {"type": "video", "videoId": vid,
                              "title": info.get("title"),
                              "author": info.get("author_name"),
                              "url": "https://www.youtube.com/watch?v=%s" % vid}
                    break
            if picked:
                entry[person] = picked
            else:
                entry[person] = {"type": "search", "title": "%s에서 '%s' 영상 찾기" % (PEOPLE[person]["name"], DISHES[dish][0]),
                                 "url": fallback}
                missing.append((dish, person))
        result["recipes"][dish] = entry
        print(dish, {k: (v.get("videoId") or "SEARCH") for k, v in entry.items()}, flush=True)
    if only:
        # 병합 모드
        path = os.path.join(ROOT, "data", "youtube_links.json")
        if os.path.exists(path):
            old = json.load(open(path, encoding="utf-8"))
            old["recipes"].update(result["recipes"])
            result = old
    json.dump(result, open(os.path.join(ROOT, "data", "youtube_links.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("missing:", missing)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
