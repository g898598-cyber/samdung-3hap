#!/usr/bin/env python3
"""문제 요리 2차 후보 수집 + 접촉시트 (검수용)
   python3 tools/deep_photos.py fetch
   python3 tools/deep_photos.py sheet 0
"""
import json, os, re, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from fetch_food_photos import search, category, meta, UA, LICENSE_OK  # noqa

DEEP = {
 "dubu-jorim": ["Dubu jorim", "두부조림", "Braised tofu korean", "Tofu jorim"],
 "doenjang-jjigae": ["Doenjang jjigae", "된장찌개", "Soybean paste stew"],
 "sobulgogi": ["Bulgogi", "소불고기", "Beef bulgogi"],
 "ori-jumulleok": ["오리주물럭", "Duck bulgogi", "Jumulleok", "오리불고기"],
 "dwaeji-bulbaek": ["돼지불백", "Dwaeji bulgogi", "돼지불고기"],
 "cheese-buldak": ["치즈불닭", "Buldak", "불닭", "Korean spicy chicken"],
 "kimchi-jjim": ["김치찜", "Gimchi jjim", "Mugeunji jjim", "Kimchi jjim"],
 "sausage-bokkeum": ["소시지볶음", "Sausage bokkeum", "Sausage stir fried vegetables"],
 "auk-guk": ["아욱국", "Auk guk", "Mallow soup korean", "아욱"],
 "chadol-doenjang-jjigae": ["Doenjang jjigae", "차돌된장찌개", "된장찌개"],
 "biji-jjigae": ["비지찌개", "Biji jjigae", "Biji guk", "비지"],
 "kongnamul-muchim": ["콩나물무침", "Kongnamul muchim", "Bean sprout side dish"],
 "gamjachae-bokkeum": ["감자채볶음", "감자볶음", "Gamja bokkeum", "Gamja chae"],
 "jinmichae-bokkeum": ["진미채볶음", "Ojingeochae bokkeum", "진미채"],
 "ueong-jorim": ["우엉조림", "Ueong jorim", "U-eong jorim"],
 "garlic-stem-bokkeum": ["마늘쫑볶음", "Garlic scape", "마늘종볶음", "Garlic stem bokkeum"],
 "donggeurangttaeng": ["동그랑땡", "Donggeurang ttaeng", "Korean meat patty"],
 "kimchi-udon": ["김치우동", "Kimchi udon", "Kimchi yaki udon"],
 "tuna-mayo-deopbap": ["참치마요덮밥", "Tuna mayo rice bowl", "참치마요"],
 "gimbap": ["Gimbap", "김밥", "Kimbap"],
 "gilgeori-toast": ["Gilgeori toast", "길거리 토스트", "Korean street toast"],
 "tteokbokki": ["Tteokbokki", "떡볶이"],
}
BAD = re.compile(r"(sign|logo|making|rolling|process|recipe|poster|advert|raw |ingredient"
                 r"|market|shop|store|box|package)", re.I)


def fetch():
    out = {}
    for rid, qs in DEEP.items():
        seen, rows = set(), []
        for q in qs:
            for p in search(q, limit=14):
                if p["title"] in seen or not p.get("imageinfo"):
                    continue
                seen.add(p["title"])
                ii = p["imageinfo"][0]
                md = ii.get("extmetadata") or {}
                w, h = ii.get("width", 0), ii.get("height", 0)
                if w < 500 or h < 380:
                    continue
                lic = meta(md, "LicenseShortName")
                if not LICENSE_OK.search(lic):
                    continue
                ar = w / h
                if ar < 0.65 or ar > 2.1:
                    continue
                s = 0
                if w >= 1200:
                    s += 3
                elif w >= 900:
                    s += 2
                if 0.95 <= ar <= 1.6:
                    s += 2
                if BAD.search(p["title"]):
                    s -= 5
                rows.append({"title": p["title"], "score": s, "url": ii.get("url"),
                             "thumb": ii.get("thumburl") or ii.get("url"), "w": w, "h": h,
                             "license": lic, "artist": meta(md, "Artist"),
                             "credit": meta(md, "Credit"), "desc": meta(md, "ImageDescription")[:240],
                             "page": ii.get("descriptionurl")})
        rows.sort(key=lambda x: -x["score"])
        out[rid] = rows[:8]
        print(f"{rid:26s} {len(rows):3d}  {rows[0]['title'] if rows else '-'}", flush=True)
    json.dump(out, open(os.path.join(ROOT, "data/photo_deep.json"), "w"), ensure_ascii=False, indent=1)
    # 내려받기
    d = os.path.join(ROOT, ".cache_deep")
    os.makedirs(d, exist_ok=True)
    for rid, rows in out.items():
        for n, c in enumerate(rows):
            fn = os.path.join(d, f"{rid}__d{n}.jpg")
            if os.path.exists(fn) and os.path.getsize(fn) > 8000:
                continue
            try:
                req = urllib.request.Request(c["thumb"] or c["url"], headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=60) as r, open(fn, "wb") as f:
                    f.write(r.read())
            except Exception as e:
                print("!!", rid, n, e)
    print("done")


def sheet(n, per=4, cols=4):
    deep = json.load(open(os.path.join(ROOT, "data/photo_deep.json")))
    rec = {r["id"]: r["name"] for r in json.load(open(os.path.join(ROOT, "data/recipes.json")))["recipes"]}
    ids = list(deep.keys())
    chunk = ids[n * per:(n + 1) * per]
    tw, th, lab = 250, 190, 22
    W, H = cols * tw + 150, len(chunk) * (th + lab)
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    try:
        f1 = ImageFont.truetype(os.path.join(ROOT, "assets/fonts/Pretendard-Bold.otf"), 17)
        f2 = ImageFont.truetype(os.path.join(ROOT, "assets/fonts/Pretendard-Regular.otf"), 13)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    for ri, rid in enumerate(chunk):
        y = ri * (th + lab)
        d.text((4, y + 6), rec.get(rid, rid), fill="black", font=f1)
        d.text((4, y + 28), rid, fill="gray", font=f2)
        for ci, c in enumerate(deep[rid][:cols]):
            x = 150 + ci * tw
            p = os.path.join(ROOT, ".cache_deep", f"{rid}__d{ci}.jpg")
            try:
                t = Image.open(p).convert("RGB")
                t.thumbnail((tw - 6, th - 6))
                im.paste(t, (x + 3, y + 3))
            except Exception:
                d.text((x + 6, y + 30), "none", fill="red", font=f2)
            d.rectangle([x, y, x + tw - 1, y + th - 1], outline="#ddd")
            d.text((x + 4, y + th + 1), f"d{ci}", fill="#444", font=f2)
    out = f"/workspace/work/shots/deep{n}.png"
    im.save(out)
    print("saved", out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "fetch":
        fetch()
    elif cmd == "sheet":
        sheet(int(sys.argv[2]))
