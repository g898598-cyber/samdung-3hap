#!/usr/bin/env python3
"""전문 촬영 시리즈(Korean cuisine-*)에서 요리별 사진 자동 매칭 + 접촉시트
   python3 tools/series_match.py match
   python3 tools/series_match.py sheet 0
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "samdung-3hap/1.2 (recipe app; g898598@gmail.com)"
CACHE = os.path.join(ROOT, ".cache_series")

# 요리 id → 시리즈 파일명 조각(정규화 비교용). 앞에서부터 우선.
ALIAS = {
 "jeyuk": ["jeyukbokkeum", "jeyukbokkem"],
 "dubu-jorim": ["dubujorim"],
 "tteokbokki": ["tteokbokkgi", "tteokbokki"],
 "gyeranmari": ["gyeranmari"],
 "doenjang-jjigae": ["doenjangjjigae"],
 "eomuk-bokkeum": ["eomukbokkeum", "odengbokkeum"],
 "dakbokkeumtang": ["dakbokemtang", "dakbokkeumtang", "dakdoritang"],
 "sundubu-jjigae": ["sundubujjigae"],
 "japchae": ["japchae"],
 "kimchi-bokkeumbap": ["kimchibokkeumbap", "kimchibokkeumbab"],
 "sobulgogi": ["bulgogi"],
 "miyeokguk": ["miyeokguk"],
 "myeolchi-bokkeum": ["myeolchibokkeum"],
 "janchi-guksu": ["janchiguksu"],
 "galbi-jjim": ["galbijjim"],
 "dakgalbi": ["dakgalbi"],
 "jjimdak": ["jjimdak"],
 "bossam": ["bossam"],
 "tteokgalbi": ["tteokgalbi"],
 "gochujang-bulgogi": ["gochujangbulgogi"],
 "dwaeji-bulbaek": ["porkbulgogi", "dwaejibulgogi"],
 "samgyeopsal-kimchi": ["samgyeopsal"],
 "donkkaseu": ["donkkaseu", "tonkatsu"],
 "tangsuyuk": ["tangsuyuk"],
 "ojingeo-bokkeum": ["ojingeobokkeum"],
 "mapo-tofu": ["mapotofu"],
 "budae-jjigae": ["budaejjigae"],
 "yukgaejang": ["yukgaejang"],
 "gamjatang": ["gamjatang"],
 "galbitang": ["galbitang"],
 "samgyetang": ["samgyetang"],
 "sogogi-muguk": ["muguk"],
 "bukeo-guk": ["bukeoguk", "bugeoguk"],
 "siraegi-guk": ["siraegiguk"],
 "dongtae-jjigae": ["dongtaejjigae"],
 "cheonggukjang": ["cheonggukjang"],
 "sundaeguk": ["sundaeguk", "sundaegukbap"],
 "biji-jjigae": ["bijijjigae", "bijiguk"],
 "sigeumchi-namul": ["sigeumchinamul"],
 "kongnamul-muchim": ["kongnamul"],
 "gaji-bokkeum": ["gajibokkeum"],
 "oi-muchim": ["oimuchim"],
 "mu-saengchae": ["musaengchae"],
 "sogogi-jangjorim": ["jangjorim"],
 "yeongeun-jorim": ["yeongeunjorim"],
 "ueong-jorim": ["ueongjorim"],
 "godeungeo-gui": ["godeungeogui"],
 "galchi-jorim": ["galchijorim"],
 "kkakdugi": ["kkakdugi"],
 "donggeurangttaeng": ["donggeurangttaeng", "donggeurangtaeng"],
 "bibim-guksu": ["bibimguksu"],
 "kalguksu": ["kalguksu"],
 "sujebi": ["sujebi"],
 "kong-guksu": ["kongguksu"],
 "jjolmyeon": ["jjolmyeon"],
 "rabokki": ["rabokki"],
 "yaki-udon": ["yakiudon"],
 "ganjjajang": ["jajangmyeon", "ganjjajang", "jajang"],
 "mul-naengmyeon": ["mulnaengmyeon"],
 "bibim-naengmyeon": ["bibimnaengmyeon", "bibimnaengmyen"],
 "bibimbap": ["bibimbap"],
 "curry-rice": ["curryrice", "kare"],
 "omurice": ["omurice", "omurice"],
 "saewoo-bokkeumbap": ["saewoobokkeumbap"],
 "gyudon": ["gyudon"],
 "kimchi-jeon": ["kimchijeon"],
 "haemul-pajeon": ["haemulpajeon"],
 "gimbap": ["gimbap", "kimbap"],
 "tuna-jumeokbap": ["jumeokbap"],
 "dakgangjeong": ["dakgangjeong"],
 "dubu-jorim2": [],
}


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def match():
    series = json.load(open(os.path.join(ROOT, "data/commons_series.json")))
    rec = json.load(open(os.path.join(ROOT, "data/recipes.json")))
    out = {}
    for r in rec["recipes"]:
        rid = r["id"]
        aliases = ALIAS.get(rid, [])
        hits = []
        for name, meta in series.items():
            nn = norm(name)
            for rank, a in enumerate(aliases):
                if a and a in nn:
                    hits.append({"name": name.replace("_", " "), "rank": rank,
                                 "w": meta.get("w") or 0, "h": meta.get("h") or 0,
                                 "score": (10 - rank) * 10 + (2 if re.search(r"-0?1\.", name) else 0)
                                 + (meta.get("w") or 0) / 1000})
                    break
        hits.sort(key=lambda x: -x["score"])
        out[rid] = hits
        print(f"{rid:28s} {len(hits):2d} {hits[0]['name'] if hits else '-'}", flush=True)
    json.dump(out, open(os.path.join(ROOT, "data/series_match.json"), "w"), ensure_ascii=False, indent=1)


def download(per=2):
    m = json.load(open(os.path.join(ROOT, "data/series_match.json")))
    os.makedirs(CACHE, exist_ok=True)
    for rid, hits in m.items():
        for i, h in enumerate(hits[:per]):
            fn = os.path.join(CACHE, f"{rid}__s{i}.jpg")
            if os.path.exists(fn) and os.path.getsize(fn) > 8000:
                continue
            url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + \
                  urllib.parse.quote(h["name"].replace(" ", "_")) + "?width=1000"
            for t in range(3):
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": UA})
                    with urllib.request.urlopen(req, timeout=60) as resp, open(fn, "wb") as f:
                        f.write(resp.read())
                    break
                except Exception as e:
                    print("  retry", rid, i, e)
                    time.sleep(3)
            time.sleep(0.4)
    print("downloaded")


def sheet(n, per=10, cols=10):
    m = json.load(open(os.path.join(ROOT, "data/series_match.json")))
    rec = {r["id"]: r["name"] for r in json.load(open(os.path.join(ROOT, "data/recipes.json")))["recipes"]}
    ids = [r["id"] for r in json.load(open(os.path.join(ROOT, "data/recipes.json")))["recipes"]]
    chunk = ids[n * per:(n + 1) * per]
    tw, th, lab = 170, 170, 34
    W, H = cols * tw, len(chunk) * (th + lab) // (cols // 5)
    rows = (len(chunk) + 4) // 5
    W, H = 5 * tw, rows * (th + lab)
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    try:
        f1 = ImageFont.truetype(os.path.join(ROOT, "assets/fonts/Pretendard-Bold.otf"), 14)
    except Exception:
        f1 = ImageFont.load_default()
    for i, rid in enumerate(chunk):
        cx, cy = i % 5, i // 5
        x, y = cx * tw, cy * (th + lab)
        p = os.path.join(CACHE, f"{rid}__s0.jpg")
        try:
            t = Image.open(p).convert("RGB")
            w, h = t.size
            s = min(w, h)
            t = t.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((th - 4, th - 4))
            im.paste(t, (x + 2, y + 2))
        except Exception:
            d.text((x + 6, y + 40), "none", fill="red", font=f1)
        d.text((x + 3, y + th + 3), rec.get(rid, rid), fill="black", font=f1)
        d.rectangle([x, y, x + tw - 1, y + th + lab - 1], outline="#ddd")
    out = f"/workspace/work/shots/series{n}.png"
    im.save(out)
    print("saved", out, im.size)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "match":
        match()
    elif c == "download":
        download()
    else:
        sheet(int(sys.argv[2]))
