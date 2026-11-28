#!/usr/bin/env python3
"""v1.1: 새로 추가한 레시피의 '4인 채널 요리 검색' 링크를 data/youtube_links.json 에 채운다.

- 기존 18개 레시피의 검증된 영상 링크는 건드리지 않는다.
- 새 레시피는 각 채널의 검색 주소(@handle/search?query=요리명)로 연결한다.
  · 추추의 한끼식사  https://www.youtube.com/@chuchu_cook/search?query=...
  · 뚝딱이형        https://www.youtube.com/@1mincook/search?query=...
  · 옥주부          https://www.youtube.com/@옥주부-odj/search?query=...
  · 어남선생        개인 채널이 없어 유튜브 통합 검색(어남선생 류수영 <요리> 레시피)
- --verify 로 링크가 실제 200을 돌려주는지 표본 확인한다.
"""
import json, os, sys, urllib.parse, urllib.request, urllib.error, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YT = os.path.join(ROOT, "data", "youtube_links.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

PEOPLE = {
    "chuchu": {"name": "추추의 한끼식사", "handle": "@chuchu_cook"},
    "eonam": {"name": "어남선생 류수영", "handle": None},
    "ttakdaki": {"name": "1분 요리 뚝딱이형", "handle": "@1mincook"},
    "okjubu": {"name": "옥주부(정종철)", "handle": "@옥주부-odj"},
}


def url_for(person, dish):
    p = PEOPLE[person]
    if p["handle"]:
        return "https://www.youtube.com/%s/search?query=%s" % (urllib.parse.quote(p["handle"], safe="@"), urllib.parse.quote(dish))
    return "https://www.youtube.com/results?search_query=" + urllib.parse.quote("어남선생 류수영 " + dish + " 레시피")


def entry(person, dish):
    p = PEOPLE[person]
    return {
        "type": "search",
        "title": "%s에서 '%s' 영상 찾기" % (p["name"], dish),
        "url": url_for(person, dish),
    }


def check(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9"},
                                 method="GET")
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            head = r.read(4000).decode("utf-8", "ignore")
            return r.status, head
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return "ERR", str(e)[:60]


def main():
    data = json.load(open(YT, encoding="utf-8"))
    recipes = json.load(open(os.path.join(ROOT, "data", "recipes.json"), encoding="utf-8"))["recipes"]
    added = 0
    for r in recipes:
        e = data["recipes"].setdefault(r["id"], {})
        for person in ("chuchu", "eonam", "ttakdaki", "okjubu"):
            if person not in e:
                e[person] = entry(person, r["name"])
                added += 1
    data["generated"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    json.dump(data, open(YT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n_video = sum(1 for r in data["recipes"].values() for v in r.values() if v.get("type") == "video")
    n_search = sum(1 for r in data["recipes"].values() for v in r.values() if v.get("type") != "video")
    print("링크 추가:", added, " 전체:", len(data["recipes"]), "요리 · 영상", n_video, "· 검색", n_search)

    if "--verify" in sys.argv:
        samples = []
        for rid in ("galbi-jjim", "budae-jjigae", "bibimbap", "ganjjazang"):
            for person in ("chuchu", "eonam", "ttakdaki", "okjubu"):
                if rid in data["recipes"]:
                    samples.append((rid, person, data["recipes"][rid][person]["url"]))
        with ThreadPoolExecutor(max_workers=4) as ex:
            for (rid, person, url), (code, head) in zip(samples, ex.map(lambda s: check(s[2]), samples)):
                title = ""
                i = head.find("<title>")
                if i > -1:
                    title = head[i + 7:head.find("</title>", i)][:40]
                print("  %s %-26s %s %s" % (code, url[:70], person, title))


if __name__ == "__main__":
    main()
