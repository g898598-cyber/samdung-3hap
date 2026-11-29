#!/usr/bin/env python3
"""조리도구 상품 사진 받기 — 위키미디어 커먼즈(자유 이용) 실사 사진을 600×600으로 맞춘다.

  python3 tools/fetch_tool_photos.py            # 없는 것만 받는다
  python3 tools/fetch_tool_photos.py --force    # 전부 다시
결과: assets/images/shop/t01.jpg …  + data/tool_credits.json (저작자·라이선스·원문)
"""
import json, os, sys, urllib.parse, urllib.request, io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets/images/shop")
CRED = os.path.join(ROOT, "data/tool_credits.json")
UA = "Samdung3Hap/2.1 (recipe app tool photos; contact: pstk3@naver.com)"

# id, 이름, 커먼즈 검색어(앞에서부터 시도), 라이선스 선호
TOOLS = [
    ("t01", "뚝배기 2인용", ["Korean earthenware pot ttukbaegi", "ttukbaegi", "Korean earthen pot cooking"]),
    ("t02", "무쇠 궁중팬 28cm", ["cast iron skillet", "cast iron pan food", "wok cooking"]),
    ("t03", "논스틱 프라이팬 24cm", ["frying pan eggs", "frying pan", "nonstick pan food"]),
    ("t04", "스테인리스 냄비 20cm", ["saucepan stainless", "saucepan", "Le Creuset saucepans"]),
    ("t05", "큰 냄비 24cm", ["stock pot kitchen", "cooking pot soup", "large saucepan"]),
    ("t06", "2단 찜기", ["bamboo steamers", "food steamer pot", "steaming dumplings"]),
    ("t07", "에어프라이어 5L", ["air fryer", "air fryer kitchen"]),
    ("t08", "미니 오븐 15L", ["toaster oven", "small oven baking"]),
    ("t09", "스텐 국자", ["ladle soup kitchen", "kitchen ladle", "ladle metal"]),
    ("t10", "실리콘 주걱", ["spatula kitchen", "silicone spatula", "rubber spatula"]),
    ("t11", "스텐 집게", ["kitchen tongs", "tongs food", "barbecue tongs"]),
    ("t12", "주방가위", ["kitchen scissors", "scissors kitchen"]),
    ("t13", "채칼", ["vegetable slicer kitchen", "cheese slicer", "grater kitchen"]),
    ("t14", "체 · 거름망", ["colander kitchen", "sieve strainer", "kitchen sieve"]),
    ("t15", "유리 볼 세트", ["glass bowl kitchen", "mixing bowl", "bowl empty glass"]),
    ("t16", "계량스푼 · 계량컵", ["measuring spoons", "measuring cups", "measuring cup"]),
    ("t17", "소스병 3개", ["squeeze bottle kitchen", "condiment bottle", "sauce dispenser"]),
    ("t18", "밀폐용기 세트", ["food storage containers", "tupperware containers", "plastic containers food"]),
    ("t19", "밀대(롤링핀)", ["rolling pin dough", "rolling pin"]),
    ("t20", "머핀틀 12구", ["muffin tin", "muffin pan", "cupcake tray"]),
    ("t21", "짤주머니 세트", ["piping bag icing", "pastry bag"]),
    ("t22", "쿠키 식힘망", ["cooling rack baking", "wire rack cookies", "wire cooling rack"]),
    ("t23", "석쇠 · 그릴팬", ["grill grate barbecue", "charcoal grill grate", "grill pan"]),
    ("t24", "튀김망 · 기름받이", ["deep fryer basket", "frying basket", "oil strainer"]),
    ("t25", "압력솥", ["pressure cooker", "pressure cooker kitchen"]),
    ("t26", "김발", ["sushi mat bamboo", "makisu", "bamboo rolling mat sushi"]),
    ("t27", "주방 저울", ["digital kitchen scale", "kitchen scale", "weighing scale food"]),
]


def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def search(q):
    d = api({"action": "query", "format": "json", "generator": "search",
             "gsrsearch": "filetype:bitmap " + q, "gsrnamespace": "6", "gsrlimit": "8",
             "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": "900"})
    pages = (d.get("query") or {}).get("pages") or {}
    out = []
    for p in pages.values():
        ii = (p.get("imageinfo") or [{}])[0]
        if not ii.get("thumburl"):
            continue
        md = ii.get("extmetadata") or {}
        lic = (md.get("LicenseShortName") or {}).get("value", "")
        if "Fair use" in lic or "Non-free" in lic:
            continue
        out.append({
            "title": p.get("title", ""),
            "thumb": ii["thumburl"],
            "page": ii.get("descriptionurl") or "",
            "license": lic,
            "artist": (md.get("Artist") or {}).get("value", ""),
            "w": ii.get("width") or 0,
            "h": ii.get("height") or 0,
        })
    # 가로·세로가 너무 작은 것 제외
    return [x for x in out if x["w"] >= 500 and x["h"] >= 400]


def grab(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def square(data, size=600):
    from PIL import Image
    im = Image.open(io.BytesIO(data)).convert("RGB")
    w, h = im.size
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2))
    return im.resize((size, size), Image.LANCZOS)


def main():
    force = "--force" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    cred = {}
    if os.path.exists(CRED):
        cred = json.load(open(CRED, encoding="utf-8"))
    done = 0
    for tid, name, queries in TOOLS:
        dest = os.path.join(OUT, tid + ".jpg")
        if os.path.exists(dest) and not force and tid in cred:
            continue
        got = None
        for q in queries:
            try:
                cands = search(q)
            except Exception as e:
                print("  검색 실패", q, e)
                continue
            for c in cands[:4]:
                try:
                    data = grab(c["thumb"])
                    im = square(data)
                    im.save(dest, quality=88, optimize=True)
                    got = c
                    break
                except Exception as e:
                    print("  내려받기 실패", c["title"], e)
            if got:
                break
        if not got:
            print("!! 사진 없음:", tid, name)
            continue
        cred[tid] = {"name": name, "source": "Wikimedia Commons", "artist": got["artist"],
                     "license": got["license"], "page": got["page"], "title": got["title"]}
        done += 1
        print("ok", tid, name, "←", got["title"][:60], "|", got["license"])
    json.dump(cred, open(CRED, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("받은 사진", done, "장")


if __name__ == "__main__":
    sys.exit(main())
