#!/usr/bin/env python3
"""v1.9.0 신규 32개 레시피 사진 내려받기 (위키미디어 커먼즈) + 출처 기록
   python3 tools/new_v19_photos.py
"""
import json, os, re, time, urllib.parse, urllib.request
from io import BytesIO
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "samdung-3hap/1.9 (recipe app photo sourcing; g898598@gmail.com)"}

FILES = {
    "chicken-mayo": "File:Tori Karaage Don With Onsen Tamago by Banej.jpg",
    "spam-mayo": "File:Spam served with rice.jpg",
    "ganjang-egg-rice": "File:Korean Chinese fried rice 3.jpg",
    "tuna-kimchi-rice": "File:Korean Kimchi fried rice.jpg",
    "vienna-roll": "File:Australian sausage roll 02.jpg",
    "lemon-tart": "File:Lemon Tart With Plate And Spoon.jpg",
    "burrata-salad": "File:Burrata salad with cherry tomatoes and rocket from La Mensa Grill and Bar Plaza88.jpg",
    "dubai-cookie": "File:Dubai chocolate on a plate 01.jpg",
    "strawberry-tanghulu": "File:Bingtanghulu.JPG",
    "croffle": "File:Croffle 1.jpg",
    "egg-tart": "File:Pastel de nata - Nazare 2021.jpg",
    "marshmallow-cookie": "File:Chocolate chip cookies on cutting board.jpg",
    "cup-tiramisu": "File:Tiramisu at Italian restaurant in Japan.jpg",
    "yogurt-cheesecake": "File:Baked cheesecake with Oreo - Spring Cafe 2026-11-16.jpg",
    "souffle-pancake": "File:Souffe pancakes (76651).jpg",
    "choco-strawberry": "File:Christmas fare - mince pies, chocolate biscuits and chocolate-dipped strawberries.jpg",
    "yakgwa": "File:Yakgwa 1.jpg",
    "bungeoppang": "File:Boong o bbang.jpg",
    "hotteok": "File:Hotteok 2.jpg",
    "garlic-baguette": "File:Garlic bread baguettes 1.jpg",
    "bread-pizza": "File:Pizza toast, at Benisika.jpg",
    "scone": "File:Baked scones with raisins.jpg",
    "cream-cheese-garlic-bread": "File:Korean cream cheese garlic bread.jpg",
    "tteokguk": "File:Tteokguk.jpg",
    "songpyeon": "File:Songpyeon.jpg",
    "strawberry-cake": "File:Strawberry cream cake - Rawlab 2025-08-31.jpg",
    "magic-soy": "File:Kikkoman soysauce.jpg",
    "jeyuk-sauce": "File:Gochujang (chilli paste).jpg",
    "tteokbokki-sauce": "File:Korean.snacks-Tteokbokki-08.jpg",
    "sesame-salt-sauce": "File:Sesame oil.jpg",
    "garlic-sauce": "File:Garlic bulbs and cloves.jpg",
    "mayak-egg": "File:Boiled eggs in soy sauce -Jangjolim- (6275954552).jpg",
}
# 파일이 없을 때 대신 쓸 후보
FALLBACK = {
    "mayak-egg": ["File:Soy egg.jpg", "File:Korean Braised or sauna EggsCNE.jpg"],
}


def api(params):
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=40))


def info(title):
    d = api({"action": "query", "format": "json", "titles": title, "prop": "imageinfo",
             "iiprop": "url|size|extmetadata", "iiurlwidth": "1200"})
    pages = d.get("query", {}).get("pages", {})
    for p in pages.values():
        if "imageinfo" not in p:
            return None
        ii = p["imageinfo"][0]
        em = ii.get("extmetadata", {})
        return {
            "title": p["title"],
            "thumb": ii.get("thumburl") or ii["url"],
            "width": ii.get("width"), "height": ii.get("height"),
            "artist": re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", "")).strip()[:80],
            "license": em.get("LicenseShortName", {}).get("value", ""),
            "page": ii.get("descriptionurl") or ("https://commons.wikimedia.org/wiki/" + urllib.parse.quote(p["title"].replace(" ", "_"))),
        }
    return None


def square(src, dst, size=900, q=82):
    im = Image.open(BytesIO(src)).convert("RGB")
    w, h = im.size
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    im = im.resize((size, size), Image.LANCZOS)
    im.save(dst, "JPEG", quality=q, optimize=True, progressive=True)


def main():
    out = os.path.join(ROOT, "assets", "images")
    os.makedirs(out, exist_ok=True)
    cred_path = os.path.join(ROOT, "data", "photo_credits.json")
    credits = json.load(open(cred_path, encoding="utf-8"))
    done, failed = 0, []
    for rid, title in FILES.items():
        dst = os.path.join(out, rid + ".jpg")
        meta = info(title)
        if not meta:
            for alt in FALLBACK.get(rid, []):
                meta = info(alt)
                if meta:
                    break
        if not meta:
            failed.append(rid)
            continue
        try:
            req = urllib.request.Request(meta["thumb"], headers=UA)
            raw = urllib.request.urlopen(req, timeout=60).read()
            square(raw, dst)
        except Exception as e:
            failed.append((rid, str(e)[:60]))
            continue
        credits[rid] = {
            "source": "Wikimedia Commons", "file": meta["title"],
            "artist": meta["artist"], "license": meta["license"], "page": meta["page"],
        }
        done += 1
        print("ok", rid, meta["title"], meta["license"])
        time.sleep(0.3)
    json.dump(credits, open(cred_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("완료", done, "실패", failed)


if __name__ == "__main__":
    main()
