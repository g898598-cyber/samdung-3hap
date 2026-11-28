#!/usr/bin/env python3
"""집밥 100선 사진 최종 확정 → assets/images/ 반영 + 출처 기록
   python3 tools/build_photos.py fetch     # 원본 내려받기(.cache_final)
   python3 tools/build_photos.py compose   # 900x900 크롭 → assets/images/*.jpg
   python3 tools/build_photos.py credits   # data/photo_credits.json + CREDITS.md
"""
import io, json, os, re, sys, time, urllib.parse, urllib.request
from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "samdung-3hap/1.2 (recipe app photo sourcing; g898598@gmail.com)"
FINAL = os.path.join(ROOT, ".cache_final")
API = "https://commons.wikimedia.org/w/api.php"

# 값이 "series:파일명" 이면 커먼즈 전문 촬영 시리즈, "local:경로" 면 이미 받아 둔 후보 파일
PICK = {
 "jeyuk": "series:Korean_cuisine-Jeyuk_bokkeum-01.jpg",
 "kimchi-jjigae": "series:Korean_stew-Kimchi_jjigae-01.jpg",
 "dubu-jorim": "series:Korean_cuisine-Dubu_jorim-01.jpg",
 "tteokbokki": "series:Korean.cuisine-Tteokbokkgi-01.jpg",
 "gyeranmari": "local:.cache_photos/gyeranmari__2.jpg",
 "doenjang-jjigae": "series:Korean_stew-Doenjang_jjigae-01.jpg",
 "eomuk-bokkeum": "local:.cache_photos/eomuk-bokkeum__2.jpg",
 "ganjang-gyeranbap": "local:.cache_photos/ganjang-gyeranbap__2.jpg",
 "dakbokkeumtang": "series:Korean.food-Dakbokemtang-01.jpg",
 "sundubu-jjigae": "series:Korean.food-Sundubu.jjigae-01.jpg",
 "japchae": "series:Korean_cuisine-Japchae-01.jpg",
 "kimchi-bokkeumbap": "local:.cache_series/kimchi-bokkeumbap__s0.jpg",
 "sobulgogi": "series:Korean.food-Bulgogi-01.jpg",
 "miyeokguk": "series:Korean_soup-Miyeokguk-01.jpg",
 "myeolchi-bokkeum": "local:.cache_series/myeolchi-bokkeum__s0.jpg",
 "janchi-guksu": "local:.cache_photos/janchi-guksu__0.jpg",
 "gamja-jorim": "local:.cache_photos/gamja-jorim__0.jpg",
 "kongnamul-guk": "series:Korean_soup-Kongnamul_guk-01.jpg",
 "galbi-jjim": "local:.cache_series/galbi-jjim__s0.jpg",
 "dakgalbi": "local:.cache_photos/dakgalbi__2.jpg",
 "jjimdak": "local:.cache_series/jjimdak__s0.jpg",
 "dwaeji-galbi-jjim": "local:.cache_photos/dwaeji-galbi-jjim__1.jpg",
 "bossam": "local:.cache_photos/bossam__0.jpg",
 "tteokgalbi": "local:.cache_series/tteokgalbi__s0.jpg",
 "ori-jumulleok": "local:.cache_deep/ori-jumulleok__d0.jpg",
 "gochujang-bulgogi": "local:.cache_photos/gochujang-bulgogi__1.jpg",
 "dwaeji-bulbaek": "series:Korean.cuisine-Pork.bulgogi-01.jpg",
 "cheese-buldak": "series:Cheese_dakgalbi_20200314-01.jpg",
 "samgyeopsal-kimchi": "local:.cache_photos/samgyeopsal-kimchi__1.jpg",
 "kimchi-jjim": "local:.cache_deep/kimchi-jjim__d2.jpg",
 "donkkaseu": "local:.cache_photos/donkkaseu__2.jpg",
 "tangsuyuk": "local:.cache_photos/tangsuyuk__3.jpg",
 "la-galbi": "local:.cache_photos/la-galbi__3.jpg",
 "jjukkumi-bokkeum": "local:.cache_photos/jjukkumi-bokkeum__1.jpg",
 "ojingeo-bokkeum": "local:.cache_photos/ojingeo-bokkeum__0.jpg",
 "hambak-steak": "local:.cache_photos/hambak-steak__2.jpg",
 "kkanpunggi": "local:.cache_photos/kkanpunggi__1.jpg",
 "dwaeji-duruchigi": "local:.cache_photos/dwaeji-duruchigi__2.jpg",
 "mapo-tofu": "local:.cache_photos/mapo-tofu__0.jpg",
 "budae-jjigae": "series:Korean.cuisine-Budae.jjigae-01.jpg",
 "yukgaejang": "series:Korean.cuisine-Yukgaejang-02.jpg",
 "gamjatang": "series:Korean_soup-Gamjatang-01.jpg",
 "galbitang": "series:Korean_soup-Galbitang-01.jpg",
 "samgyetang": "series:Korean_soup-Samgyetang-01.jpg",
 "sogogi-muguk": "local:.cache_photos/sogogi-muguk__0.jpg",
 "bukeo-guk": "series:Korean_soup-Bukeoguk-01.jpg",
 "siraegi-guk": "series:Korean_soup-Siraegiguk-01.jpg",
 "dongtae-jjigae": "local:.cache_photos/dongtae-jjigae__0.jpg",
 "cheonggukjang": "local:.cache_photos/cheonggukjang__1.jpg",
 "chamchi-kimchi-jjigae": "local:.cache_photos/chamchi-kimchi-jjigae__0.jpg",
 "sundaeguk": "series:Korean_soup-Sundaeguk-01.jpg",
 "chadol-doenjang-jjigae": "series:Korean_cuisine-Doenjang_jjigae_and_banchan.jpg",
 "biji-jjigae": "local:.cache_deep/biji-jjigae__d1.jpg",
 "sigeumchi-namul": "series:Korean.cuisine-Sigeumchi_namul-01.jpg",
 "kongnamul-muchim": "series:Korean.cuisine-Kongnamul-01.jpg",
 "gosari-namul": "local:.cache_photos/gosari-namul__1.jpg",
 "gaji-bokkeum": "local:.cache_photos/gaji-bokkeum__0.jpg",
 "hobak-bokkeum": "local:.cache_photos/hobak-bokkeum__0.jpg",
 "oi-muchim": "series:Korean_cuisine-Oimuchim-01.jpg",
 "mu-saengchae": "series:생채.jpg",
 "gamjachae-bokkeum": "local:.cache_deep/gamjachae-bokkeum__d2.jpg",
 "sogogi-jangjorim": "local:.cache_photos/sogogi-jangjorim__1.jpg",
 "jinmichae-bokkeum": "series:Korean_cuisine-Ojingeochae_bokkeum-01.jpg",
 "yeongeun-jorim": "local:.cache_photos/yeongeun-jorim__2.jpg",
 "ueong-jorim": "series:Korean_cuisine-Ueong_jorim-01.jpg",
 "miyeokjulgi-bokkeum": "local:.cache_photos/miyeokjulgi-bokkeum__0.jpg",
 "quail-jangjorim": "local:.cache_photos/quail-jangjorim__0.jpg",
 "godeungeo-gui": "local:.cache_photos/godeungeo-gui__2.jpg",
 "galchi-jorim": "local:.cache_photos/galchi-jorim__1.jpg",
 "kkakdugi": "series:Korean.food-kkakdugi-01.jpg",
 "donggeurangttaeng": "local:.cache_deep/donggeurangttaeng__d0.jpg",
 "garlic-stem-bokkeum": "local:.cache_deep/garlic-stem-bokkeum__d3.jpg",
 "bibim-guksu": "series:Korean_noodles-Bibim_guksu-01.jpg",
 "kalguksu": "local:.cache_photos/kalguksu__2.jpg",
 "sujebi": "series:Korean.cuisine-Sujebi-01.jpg",
 "kong-guksu": "series:Korean_noodles-Kongguksu-01.jpg",
 "jjolmyeon": "local:.cache_photos/jjolmyeon__1.jpg",
 "rabokki": "series:Korean_food-Rabokki-01.jpg",
 "yaki-udon": "local:.cache_photos/yaki-udon__0.jpg",
 "ganjjajang": "series:Korean.cuisine-Jajangmyeon-01.jpg",
 "mul-naengmyeon": "series:Korean.cuisine-Mul.naengmyeon-01.jpg",
 "yeolmu-guksu": "series:Gimchi-mari-guksu_1.jpg",
 "kimchi-udon": "local:.cache_deep/kimchi-udon__d0.jpg",
 "bibim-naengmyeon": "series:Korean.food-Bibim.naengmyen-01.jpg",
 "tteok-ramyeon": "local:.cache_photos/tteok-ramyeon__2.jpg",
 "bibimbap": "series:Korean_cuisine-Bibimbap-01.jpg",
 "tuna-mayo-deopbap": "local:.cache_deep/tuna-mayo-deopbap__d0.jpg",
 "jeyuk-deopbap": "local:.cache_photos/jeyuk-deopbap__1.jpg",
 "curry-rice": "local:.cache_photos/curry-rice__1.jpg",
 "omurice": "local:.cache_photos/omurice__2.jpg",
 "saewoo-bokkeumbap": "local:.cache_photos/saewoo-bokkeumbap__1.jpg",
 "gyudon": "local:.cache_photos/gyudon__0.jpg",
 "kimchi-jeon": "local:.cache_photos/kimchi-jeon__2.jpg",
 "haemul-pajeon": "series:Korean_pancake-Haemul_pajeon-01.jpg",
 "gimbap": "series:Korean.food-Kimbap-03.jpg",
 "tuna-jumeokbap": "local:.cache_photos/tuna-jumeokbap__0.jpg",
 "gilgeori-toast": "local:.cache_deep/gilgeori-toast__d0.jpg",
 "dakgangjeong": "local:.cache_photos/dakgangjeong__0.jpg",
}
# 실제 사진이 없어 그대로 두는 요리(생성 이미지 유지)
KEEP_AI = ["sausage-bokkeum", "auk-guk"]


def local_path(val):
    return os.path.join(ROOT, val.split(":", 1)[1])


def series_title(key):
    return "File:" + key.replace("_", " ")


def fetch_one(key, dest):
    title = "File:" + key
    url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(key) + "?width=1500"
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = r.read()
            if len(data) < 5000:
                raise IOError("too small %d" % len(data))
            with open(dest, "wb") as f:
                f.write(data)
            return True
        except Exception as e:
            print("   retry", key, e)
            time.sleep(2 + attempt * 3)
    return False


def fetch():
    os.makedirs(FINAL, exist_ok=True)
    rec = json.load(open(os.path.join(ROOT, "data/recipes.json")))
    ok = 0
    for r in rec["recipes"]:
        rid = r["id"]
        if rid in KEEP_AI:
            continue
        val = PICK.get(rid)
        if not val:
            print("!! no pick", rid)
            continue
        dest = os.path.join(FINAL, rid + ".jpg")
        if os.path.exists(dest) and os.path.getsize(dest) > 20000:
            ok += 1
            continue
        kind, ref = val.split(":", 1)
        if kind == "series":
            print("fetch", rid, ref, flush=True)
            if fetch_one(ref, dest):
                ok += 1
            time.sleep(0.6)
        else:
            src = os.path.join(ROOT, ref)
            if os.path.exists(src):
                Image.open(src).convert("RGB").save(dest, quality=95)
                ok += 1
            else:
                print("!! missing local", rid, src)
    print("fetched", ok)


def compose(size=900):
    """가운데 정사각 크롭 + 살짝 밝고 선명하게 → assets/images/{id}.jpg"""
    img_dir = os.path.join(ROOT, "assets/images")
    rec = json.load(open(os.path.join(ROOT, "data/recipes.json")))
    n = 0
    for r in rec["recipes"]:
        rid = r["id"]
        if rid in KEEP_AI:
            continue
        src = os.path.join(FINAL, rid + ".jpg")
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGB")
        w, h = im.size
        s = min(w, h)
        left = (w - s) // 2
        top = max(0, int((h - s) * 0.45))
        im = im.crop((left, top, left + s, top + s)).resize((size, size), Image.LANCZOS)
        im = ImageEnhance.Brightness(im).enhance(1.04)
        im = ImageEnhance.Contrast(im).enhance(1.05)
        im = ImageEnhance.Color(im).enhance(1.05)
        im.save(os.path.join(img_dir, rid + ".jpg"), quality=84, optimize=True, progressive=True)
        n += 1
    print("composed", n)


def credits():
    rec = json.load(open(os.path.join(ROOT, "data/recipes.json")))
    ids = [r["id"] for r in rec["recipes"]]
    names = {r["id"]: r["name"] for r in rec["recipes"]}
    # 시리즈 파일 메타데이터 일괄 조회
    titles = {}
    for rid in ids:
        val = PICK.get(rid)
        if val and val.startswith("series:"):
            titles[rid] = "File:" + val.split(":", 1)[1]
    meta = {}
    tl = list(titles.values())
    for i in range(0, len(tl), 20):
        chunk = tl[i:i + 20]
        p = {"action": "query", "titles": "|".join(chunk), "prop": "imageinfo",
             "iiprop": "extmetadata|url", "format": "json", "formatversion": "2"}
        url = API + "?" + urllib.parse.urlencode(p)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        d = json.loads(urllib.request.urlopen(req, timeout=60).read().decode())
        for pg in (d.get("query") or {}).get("pages", []):
            md = ((pg.get("imageinfo") or [{}])[0].get("extmetadata") or {})
            def g(k):
                v = md.get(k) or {}
                return re.sub(r"<[^>]+>", "", str(v.get("value", ""))).strip()
            meta[pg["title"]] = {"artist": g("Artist"), "license": g("LicenseShortName"),
                                 "credit": g("Credit"), "page": ((pg.get("imageinfo") or [{}])[0].get("descriptionurl") or "")}
        time.sleep(0.8)
    # 로컬 후보의 메타데이터
    pool = {}
    for fn in ["photo_candidates.json", "photo_picks.json", "photo_deep.json"]:
        p = os.path.join(ROOT, "data", fn)
        if not os.path.exists(p):
            continue
        d = json.load(open(p))
        for rid, rows in d.items():
            for c in rows:
                pool[(rid, c.get("title"))] = c
    out = {}
    for rid in ids:
        val = PICK.get(rid)
        if rid in KEEP_AI:
            out[rid] = {"name": names[rid], "source": "생성 이미지(AI)", "artist": "삼둥이의3합",
                        "license": "앱 자체 제작", "page": ""}
            continue
        if not val:
            continue
        kind, ref = val.split(":", 1)
        if kind == "series":
            t = "File:" + ref
            m = meta.get(t) or meta.get(t.replace("_", " ")) or {}
            out[rid] = {"name": names[rid], "source": "Wikimedia Commons",
                        "file": t, "artist": m.get("artist", ""), "license": m.get("license", ""),
                        "page": m.get("page", "https://commons.wikimedia.org/wiki/" + t.replace(" ", "_"))}
        else:
            # 어떤 후보였는지 찾기 (인덱스로 역추적)
            src_path = ref
            d1 = json.load(open(os.path.join(ROOT, "data/photo_candidates.json")))
            d2 = json.load(open(os.path.join(ROOT, "data/photo_deep.json")))
            info = None
            m = re.search(r"__(\d+)\.jpg$", src_path)
            md = re.search(r"__d(\d+)\.jpg$", src_path)
            ms = re.search(r"__s(\d+)\.jpg$", src_path)
            if "__d" in src_path and md:
                rows = d2.get(rid) or []
                if int(md.group(1)) < len(rows):
                    info = rows[int(md.group(1))]
            elif ms:
                sm = json.load(open(os.path.join(ROOT, "data/series_match.json")))
                rows = sm.get(rid) or []
                if int(ms.group(1)) < len(rows):
                    h = rows[int(ms.group(1))]
                    info = {"title": "File:" + h["name"].replace(" ", "_"), "artist": "", "license": "",
                            "page": "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(h["name"].replace(" ", "_"))}
            elif m:
                rows = d1.get(rid) or []
                if int(m.group(1)) < len(rows):
                    info = rows[int(m.group(1))]
            out[rid] = {"name": names[rid], "source": "Wikimedia Commons",
                        "file": (info or {}).get("title", ""),
                        "artist": (info or {}).get("artist", ""),
                        "license": (info or {}).get("license", ""),
                        "page": (info or {}).get("page", "")}
    json.dump(out, open(os.path.join(ROOT, "data/photo_credits.json"), "w"), ensure_ascii=False, indent=1)
    lines = ["# 사진 출처 (집밥 100선)", "",
             "음식 사진은 Wikimedia Commons의 자유 이용(CC0·CC BY·CC BY-SA·KOGL) 사진을 내려받아",
             "앱 카드에 맞게 정사각으로 잘라 씁니다. 아래 표의 출처를 표시합니다.", "",
             "| 요리 | 출처 | 라이선스 | 원본 |", "|---|---|---|---|"]
    for rid in ids:
        c = out.get(rid)
        if not c:
            continue
        lines.append("| %s | %s | %s | %s |" % (c["name"], (c.get("artist") or "-").replace("|", "/"),
                                                c.get("license") or "-", c.get("page") or "-"))
    open(os.path.join(ROOT, "data/PHOTO_CREDITS.md"), "w").write("\n".join(lines) + "\n")
    print("credits", len(out))


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"fetch": fetch, "compose": compose, "credits": credits}[cmd]()
