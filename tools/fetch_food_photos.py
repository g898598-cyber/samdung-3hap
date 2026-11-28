#!/usr/bin/env python3
"""집밥 100선 실제 요리 사진 수집 (위키미디어 커먼즈)
   python3 tools/fetch_food_photos.py harvest     # 후보 수집 → data/photo_candidates.json
   python3 tools/fetch_food_photos.py download    # 상위 후보 내려받기 → .cache_photos/
"""
import json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://commons.wikimedia.org/w/api.php"
UA = "samdung-3hap/1.2 (recipe app photo sourcing; contact: g898598@gmail.com)"

# 요리 id → (한국어 이름, 커먼즈 검색어들, 커먼즈 분류 후보)
DISHES = {
    "jeyuk": ("제육볶음", ["Jeyuk bokkeum", "Jeyuk-bokkeum", "Dwaeji bokkeum", "spicy pork stir fry korean"], ["Jeyuk bokkeum"]),
    "kimchi-jjigae": ("김치찌개", ["Kimchi jjigae", "Kimchi stew"], ["Kimchi jjigae"]),
    "dubu-jorim": ("두부조림", ["Dubu jorim", "Braised tofu korean"], ["Dubu jorim"]),
    "tteokbokki": ("떡볶이", ["Tteokbokki"], ["Tteokbokki"]),
    "gyeranmari": ("계란말이", ["Gyeranmari", "Rolled omelette korean", "Gyeran mari"], ["Gyeranmari"]),
    "doenjang-jjigae": ("된장찌개", ["Doenjang jjigae", "Soybean paste stew"], ["Doenjang jjigae"]),
    "eomuk-bokkeum": ("어묵볶음", ["Eomuk bokkeum", "Fish cake stir fry", "Odeng bokkeum"], ["Eomuk bokkeum"]),
    "ganjang-gyeranbap": ("간장계란밥", ["Ganjang gyeranbap", "Soy sauce egg rice"], ["Ganjang gyeranbap"]),
    "dakbokkeumtang": ("닭볶음탕", ["Dakbokkeumtang", "Dak bokkeum tang", "Spicy braised chicken korean"], ["Dakbokkeumtang"]),
    "sundubu-jjigae": ("순두부찌개", ["Sundubu jjigae", "Soft tofu stew"], ["Sundubu jjigae"]),
    "japchae": ("잡채", ["Japchae"], ["Japchae"]),
    "kimchi-bokkeumbap": ("김치볶음밥", ["Kimchi bokkeumbap", "Kimchi fried rice"], ["Kimchi bokkeumbap"]),
    "sobulgogi": ("소불고기", ["Bulgogi"], ["Bulgogi"]),
    "miyeokguk": ("미역국", ["Miyeokguk", "Seaweed soup korean"], ["Miyeokguk"]),
    "myeolchi-bokkeum": ("멸치볶음", ["Myeolchi bokkeum", "Anchovy stir fry korean"], ["Myeolchi bokkeum"]),
    "janchi-guksu": ("잔치국수", ["Janchi guksu", "Janchi-guksu"], ["Janchi guksu"]),
    "gamja-jorim": ("감자조림", ["Gamja jorim", "Braised potato korean"], ["Gamja jorim"]),
    "kongnamul-guk": ("콩나물국", ["Kongnamul guk", "Bean sprout soup korean"], ["Kongnamul guk"]),
    "galbi-jjim": ("갈비찜", ["Galbi jjim", "Galbijjim"], ["Galbi jjim"]),
    "dakgalbi": ("닭갈비", ["Dakgalbi", "Dak galbi"], ["Dakgalbi"]),
    "jjimdak": ("안동찜닭", ["Andong jjimdak", "Jjimdak"], ["Andong jjimdak", "Jjimdak"]),
    "bossam": ("보쌈수육", ["Bossam", "Bossam kimchi"], ["Bossam"]),
    "tteokgalbi": ("떡갈비", ["Tteokgalbi", "Tteok galbi"], ["Tteokgalbi"]),
    "gochujang-bulgogi": ("고추장불고기", ["Gochujang bulgogi", "Spicy pork bulgogi"], ["Gochujang bulgogi"]),
    "dwaeji-bulbaek": ("돼지불백", ["Dwaeji bulbaek", "Dwaeji bulgogi", "Pork bulgogi"], ["Dwaeji bulgogi"]),
    "cheese-buldak": ("치즈불닭", ["Buldak", "Cheese buldak", "Fire chicken"], ["Buldak"]),
    "samgyeopsal-kimchi": ("삼겹살김치볶음", ["Samgyeopsal kimchi", "Grilled pork belly kimchi"], ["Samgyeopsal"]),
    "kimchi-jjim": ("돼지김치찜", ["Kimchi jjim", "Kimchi steamed pork"], ["Kimchi jjim"]),
    "donkkaseu": ("돈가스", ["Donkkaseu", "Donkatsu", "Tonkatsu"], ["Tonkatsu", "Donkkaseu"]),
    "tangsuyuk": ("탕수육", ["Tangsuyuk", "Tang su yuk"], ["Tangsuyuk"]),
    "la-galbi": ("LA갈비구이", ["LA galbi", "Galbi gui", "Grilled beef ribs korean"], ["LA galbi", "Galbi gui"]),
    "jjukkumi-bokkeum": ("쭈꾸미볶음", ["Jjukkumi bokkeum", "Webfoot octopus stir fry"], ["Jjukkumi bokkeum"]),
    "ojingeo-bokkeum": ("오징어볶음", ["Ojingeo bokkeum", "Squid stir fry korean"], ["Ojingeo bokkeum"]),
    "hambak-steak": ("함박스테이크", ["Hambak steak", "Hamburg steak"], ["Hamburg steak"]),
    "kkanpunggi": ("깐풍기", ["Kkanpunggi", "Kkanpung chicken"], ["Kkanpunggi"]),
    "dwaeji-duruchigi": ("돼지고기두루치기", ["Duruchigi", "Dwaeji duruchigi"], ["Duruchigi"]),
    "mapo-tofu": ("마파두부", ["Mapo tofu"], ["Mapo tofu"]),
    "budae-jjigae": ("부대찌개", ["Budae jjigae", "Army stew"], ["Budae jjigae"]),
    "yukgaejang": ("육개장", ["Yukgaejang"], ["Yukgaejang"]),
    "gamjatang": ("감자탕", ["Gamjatang", "Gamja tang"], ["Gamjatang"]),
    "galbitang": ("갈비탕", ["Galbitang", "Galbi tang"], ["Galbitang"]),
    "samgyetang": ("삼계탕", ["Samgyetang", "Ginseng chicken soup"], ["Samgyetang"]),
    "sogogi-muguk": ("소고기무국", ["Sogogi muguk", "Beef radish soup"], ["Muguk"]),
    "bukeo-guk": ("북엇국", ["Bukeo guk", "Bugeo guk", "Dried pollack soup"], ["Bugeo guk"]),
    "auk-guk": ("아욱된장국", ["Auk guk", "Mallow soup korean"], ["Auk guk"]),
    "dongtae-jjigae": ("동태찌개", ["Dongtae jjigae", "Pollack stew korean"], ["Dongtae jjigae"]),
    "cheonggukjang": ("청국장찌개", ["Cheonggukjang"], ["Cheonggukjang"]),
    "chamchi-kimchi-jjigae": ("참치김치찌개", ["Tuna kimchi jjigae", "Chamchi kimchi jjigae"], ["Kimchi jjigae"]),
    "sundaeguk": ("순대국", ["Sundaeguk", "Sundae guk"], ["Sundaeguk"]),
    "biji-jjigae": ("비지찌개", ["Biji jjigae", "Biji guk"], ["Biji jjigae", "Biji guk"]),
    "sigeumchi-namul": ("시금치나물", ["Sigeumchi namul", "Spinach namul"], ["Sigeumchi namul"]),
    "kongnamul-muchim": ("콩나물무침", ["Kongnamul muchim", "Bean sprout muchim"], ["Kongnamul muchim"]),
    "gosari-namul": ("고사리나물", ["Gosari namul", "Bracken namul"], ["Gosari namul"]),
    "gaji-bokkeum": ("가지볶음", ["Gaji bokkeum", "Stir fried eggplant korean"], ["Gaji bokkeum"]),
    "hobak-bokkeum": ("애호박볶음", ["Hobak bokkeum", "Aehobak bokkeum"], ["Hobak bokkeum"]),
    "oi-muchim": ("오이무침", ["Oi muchim", "Cucumber salad korean"], ["Oi muchim"]),
    "mu-saengchae": ("무생채", ["Mu saengchae", "Musaengchae"], ["Mu saengchae"]),
    "gamjachae-bokkeum": ("감자채볶음", ["Gamjachae bokkeum", "Stir fried potato korean"], ["Gamjachae bokkeum"]),
    "sogogi-jangjorim": ("소고기장조림", ["Jangjorim", "Beef jangjorim"], ["Jangjorim"]),
    "jinmichae-bokkeum": ("진미채볶음", ["Jinmichae bokkeum", "Dried squid stir fry korean"], ["Jinmichae bokkeum"]),
    "yeongeun-jorim": ("연근조림", ["Yeongeun jorim", "Lotus root jorim"], ["Yeongeun jorim"]),
    "miyeokjulgi-bokkeum": ("미역줄기볶음", ["Miyeokjulgi bokkeum", "Seaweed stem stir fry"], ["Miyeok julgi bokkeum"]),
    "quail-jangjorim": ("메추리알장조림", ["Quail egg jangjorim", "MeChuri al jangjorim"], ["Quail egg jangjorim"]),
    "godeungeo-gui": ("고등어구이", ["Godeungeo gui", "Grilled mackerel korean"], ["Godeungeo gui"]),
    "galchi-jorim": ("갈치조림", ["Galchi jorim", "Braised hairtail"], ["Galchi jorim"]),
    "kkakdugi": ("깍두기", ["Kkakdugi"], ["Kkakdugi"]),
    "donggeurangttaeng": ("동그랑땡", ["Donggeurangttaeng", "Korean meat patty"], ["Donggeurangttaeng"]),
    "bibim-guksu": ("비빔국수", ["Bibim guksu", "Spicy cold noodles korean"], ["Bibim guksu"]),
    "kalguksu": ("칼국수", ["Kalguksu", "Kal guksu"], ["Kalguksu"]),
    "sujebi": ("수제비", ["Sujebi"], ["Sujebi"]),
    "kong-guksu": ("콩국수", ["Kongguksu", "Kong guksu"], ["Kongguksu"]),
    "jjolmyeon": ("쫄면", ["Jjolmyeon"], ["Jjolmyeon"]),
    "rabokki": ("라볶이", ["Rabokki", "Rappoki"], ["Rabokki"]),
    "yaki-udon": ("야끼우동", ["Yaki udon"], ["Yaki udon"]),
    "ganjjajang": ("간짜장", ["Ganjjajang", "Jajangmyeon"], ["Jajangmyeon"]),
    "mul-naengmyeon": ("물냉면", ["Mul naengmyeon", "Naengmyeon"], ["Naengmyeon"]),
    "kimchi-udon": ("김치볶음우동", ["Kimchi udon", "Kimchi bokkeum udon"], ["Kimchi udon"]),
    "bibim-naengmyeon": ("비빔냉면", ["Bibim naengmyeon"], ["Bibim naengmyeon"]),
    "bibimbap": ("비빔밥", ["Bibimbap", "Bibimbab"], ["Bibimbap"]),
    "tuna-mayo-deopbap": ("참치마요덮밥", ["Tuna mayo rice bowl", "Chamchi mayo deopbap"], ["Tuna mayo rice"]),
    "jeyuk-deopbap": ("제육덮밥", ["Jeyuk deopbap", "Spicy pork rice bowl"], ["Jeyuk deopbap"]),
    "curry-rice": ("카레라이스", ["Curry rice japanese", "Kare raisu"], ["Curry rice"]),
    "omurice": ("오므라이스", ["Omurice", "Omurice korean"], ["Omurice"]),
    "saewoo-bokkeumbap": ("새우볶음밥", ["Shrimp fried rice"], ["Shrimp fried rice"]),
    "gyudon": ("규동", ["Gyudon"], ["Gyudon"]),
    "kimchi-jeon": ("김치전", ["Kimchi jeon", "Kimchijeon"], ["Kimchi jeon"]),
    "haemul-pajeon": ("해물파전", ["Haemul pajeon", "Seafood pancake korean"], ["Pajeon"]),
    "gimbap": ("김밥", ["Gimbap", "Kimbap"], ["Gimbap"]),
    "tuna-jumeokbap": ("참치주먹밥", ["Jumeokbap", "Rice ball korean"], ["Jumeokbap"]),
    "gilgeori-toast": ("길거리토스트", ["Korean street toast", "Gilgeori toast"], ["Korean toast"]),
    "dakgangjeong": ("닭강정", ["Dakgangjeong", "Dak gangjeong"], ["Dakgangjeong"]),
    "dwaeji-galbi-jjim": ("돼지갈비찜", ["Dwaeji galbijjim", "Pork galbijjim", "Dwaeji galbi", "Galbi jjim"], ["Galbijjim", "Dwaeji galbi"]),
    "ori-jumulleok": ("오리주물럭", ["Jumulleok", "Duck bulgogi", "Ori bulgogi", "Smoked duck korean"], ["Jumulleok", "Duck meat dishes"]),
    "sausage-bokkeum": ("소시지야채볶음", ["Sausage bokkeum", "Soseji bokkeum", "Sausage stir fry", "Korean sausage"], ["Sausage bokkeum"]),
    "siraegi-guk": ("시래기된장국", ["Siraegi", "Siraegi guk", "Dried radish greens", "Siraegi doenjang"], ["Siraegi"]),
    "chadol-doenjang-jjigae": ("차돌된장찌개", ["Chadolbaegi", "Chadol doenjang", "Beef brisket doenjang jjigae"], ["Doenjang jjigae", "Chadolbaegi"]),
    "ueong-jorim": ("우엉조림", ["Ueong jorim", "Burdock root korean", "U-eong jorim", "Burdock jorim"], ["Ueong jorim", "Burdock root dishes"]),
    "garlic-stem-bokkeum": ("마늘쫑볶음", ["Garlic scape", "Manuljjong", "Garlic stem", "Garlic shoot bokkeum"], ["Garlic scapes"]),
    "yeolmu-guksu": ("열무김치국수", ["Yeolmu", "Young radish kimchi", "Yeolmu kimchi"], ["Yeolmu"]),
    "tteok-ramyeon": ("떡라면", ["Ramyeon", "Ramyeon with rice cake", "Tteok ramyun"], ["Ramyeon"]),
}

BAD_WORDS = re.compile(
    r"(logo|icon|map|diagram|sign|signboard|menu board|packag|label|box|carton|"
    r"market|shop|store|restaurant|street|advert|poster|stamp|coin|illustration|"
    r"drawing|painting|cartoon|recipe card|nutrition|process|making|ingredients?\.|"
    r"raw |uncooked|living|person|hand|chopstick only|empty|plate only|"
    r"jpg\.jpg)", re.I)

GOOD_SERIES = re.compile(r"(korean food|korea agro|한국농수산|kogl|mafra|food in korea)", re.I)
LICENSE_OK = re.compile(r"(cc0|public domain|cc[ -]by|kogl|공공누리|attribution)", re.I)


def api(params):
    params = dict(params)
    params.setdefault("format", "json")
    params.setdefault("formatversion", "2")
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def search(q, limit=12):
    try:
        d = api({"action": "query", "generator": "search", "gsrsearch": q + " filetype:bitmap",
                 "gsrnamespace": 6, "gsrlimit": limit, "prop": "imageinfo",
                 "iiprop": "url|size|extmetadata", "iiurlwidth": 1200})
    except Exception as e:
        print("  ! search fail", q, e)
        return []
    pgs = (d.get("query") or {}).get("pages") or []
    return pgs if isinstance(pgs, list) else list(pgs.values())


def category(cat, limit=30):
    try:
        d = api({"action": "query", "generator": "categorymembers", "gcmtitle": "Category:" + cat,
                 "gcmtype": "file", "gcmlimit": limit, "prop": "imageinfo",
                 "iiprop": "url|size|extmetadata", "iiurlwidth": 1200})
    except Exception as e:
        print("  ! cat fail", cat, e)
        return []
    pgs = (d.get("query") or {}).get("pages") or []
    return pgs if isinstance(pgs, list) else list(pgs.values())


def meta(md, key):
    v = (md or {}).get(key)
    if not v:
        return ""
    return re.sub(r"<[^>]+>", "", str(v.get("value", ""))).strip()


def score(p, dish_cats):
    ii = p["imageinfo"][0]
    md = ii.get("extmetadata") or {}
    title = p["title"].replace("File:", "")
    w, h = ii.get("width", 0), ii.get("height", 0)
    if w < 700 or h < 450:
        return -99
    ar = w / max(h, 1)
    if ar < 0.70 or ar > 2.0:
        return -99
    s = 0.0
    lic = meta(md, "LicenseShortName")
    if not LICENSE_OK.search(lic):
        return -99
    cats = meta(md, "Categories")
    desc = meta(md, "ImageDescription")
    credit = meta(md, "Credit")
    blob = " ".join([title, cats, desc, credit])
    if BAD_WORDS.search(blob):
        s -= 6
    if GOOD_SERIES.search(blob):
        s += 5
    if re.search(r"kogl|공공누리", lic + " " + blob, re.I):
        s += 3
    for c in dish_cats:
        if c.lower() in cats.lower():
            s += 7
            break
    if re.search(r"korean food", title, re.I):
        s += 3
    # 해상도
    if w >= 1400:
        s += 3
    elif w >= 1000:
        s += 2
    elif w >= 800:
        s += 1
    else:
        s -= 1
    # 4:3~1:1 선호(카드가 4:3)
    if 1.25 <= ar <= 1.45:
        s += 2
    elif 1.0 <= ar <= 1.6:
        s += 1
    else:
        s -= 1
    # 파일명이 요리명 그 자체면 가산
    if re.match(r"^[A-Za-z \-']+\.(jpg|jpeg|png)$", title):
        s += 1
    return s


def harvest():
    rec = json.load(open(os.path.join(ROOT, "data/recipes.json")))
    ids = [r["id"] for r in rec["recipes"]]
    out = {}
    cachep = os.path.join(ROOT, "data/photo_candidates.json")
    if os.path.exists(cachep):
        out = json.load(open(cachep))
    for i, rid in enumerate(ids, 1):
        if rid in out and out[rid]:
            continue
        ko, queries, cats = DISHES.get(rid, ("", [], []))
        seen, cands = set(), []
        pool = []
        for c in cats:
            pool += [("cat:" + c, p) for p in category(c)]
        for q in queries:
            pool += [("search:" + q, p) for p in search(q)]
        if ko:
            pool += [("search:" + ko, p) for p in search(ko)]
        for src, p in pool:
            t = p["title"]
            if t in seen or not p.get("imageinfo"):
                continue
            seen.add(t)
            sc = score(p, cats)
            if sc <= -50:
                continue
            ii = p["imageinfo"][0]
            md = ii.get("extmetadata") or {}
            cands.append({
                "title": t, "score": sc, "src": src,
                "url": ii.get("url"), "thumb": ii.get("thumburl") or ii.get("url"),
                "w": ii.get("width"), "h": ii.get("height"),
                "license": meta(md, "LicenseShortName"),
                "artist": meta(md, "Artist"), "credit": meta(md, "Credit"),
                "desc": meta(md, "ImageDescription")[:300],
                "page": ii.get("descriptionurl"),
            })
        cands.sort(key=lambda x: -x["score"])
        out[rid] = cands[:10]
        print(f"[{i:3d}/100] {rid:26s} {len(cands):3d} cands  top={cands[0]['title'] if cands else '-'}", flush=True)
        if i % 10 == 0:
            json.dump(out, open(cachep, "w"), ensure_ascii=False, indent=1)
        time.sleep(0.15)
    json.dump(out, open(cachep, "w"), ensure_ascii=False, indent=1)
    print("saved", cachep)


def download():
    cands = json.load(open(os.path.join(ROOT, "data/photo_candidates.json")))
    d = os.path.join(ROOT, ".cache_photos")
    os.makedirs(d, exist_ok=True)
    rec = json.load(open(os.path.join(ROOT, "data/recipes.json")))
    for r in rec["recipes"]:
        rid = r["id"]
        for n, c in enumerate(cands.get(rid, [])[:4]):
            fn = os.path.join(d, f"{rid}__{n}.jpg")
            if os.path.exists(fn) and os.path.getsize(fn) > 8000:
                continue
            url = c["thumb"] or c["url"]
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=60) as resp, open(fn, "wb") as f:
                    f.write(resp.read())
                print("ok", os.path.basename(fn), os.path.getsize(fn))
            except Exception as e:
                print("!!", rid, n, e)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "harvest"
    {"harvest": harvest, "download": download}[cmd]()
