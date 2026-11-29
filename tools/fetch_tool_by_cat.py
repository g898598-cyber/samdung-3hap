#!/usr/bin/env python3
"""조리도구 사진 — 커먼즈 '분류(Category)'에서 받는다 (검색보다 정확).

  python3 tools/fetch_tool_by_cat.py t02 t09 t10 ...
인자 없이 실행하면 CATS 에 있는 것 전부.
결과: assets/images/shop/tXX.jpg (600×600) + data/tool_credits.json 갱신
"""
import json, os, sys, urllib.parse, urllib.request, io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets/images/shop")
CRED = os.path.join(ROOT, "data/tool_credits.json")
UA = "Samdung3Hap/2.1 (recipe app tool photos; contact: pstk3@naver.com)"

# id → (이름, [분류 후보...])
CATS = {
    "t02": ("무쇠 궁중팬 28cm", ["Cast iron skillets", "Cast-iron cookware"]),
    "t05": ("큰 냄비 24cm", ["Stock pots", "Cooking pots", "Saucepans"]),
    "t09": ("스텐 국자", ["Ladles", "Kitchen ladles"]),
    "t10": ("실리콘 주걱", ["Spatulas", "Kitchen spatulas"]),
    "t11": ("스텐 집게", ["Kitchen tongs", "Tongs"]),
    "t13": ("채칼", ["Mandolines", "Graters", "Kitchen slicers"]),
    "t17": ("소스병 3개", ["Squeeze bottles", "Condiment bottles"]),
    "t18": ("밀폐용기 세트", ["Food storage containers", "Plastic food containers"]),
    "t23": ("석쇠 · 그릴팬", ["Barbecue grills", "Grill pans"]),
    "t24": ("튀김망 · 기름받이", ["Frying baskets", "Deep fryers"]),
    "t26": ("김발", ["Makisu", "Sushi mats", "Bamboo mats"]),
}


def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def cat_files(cat):
    d = api({"action": "query", "format": "json", "generator": "categorymembers",
             "gcmtitle": "Category:" + cat, "gcmtype": "file", "gcmlimit": "24",
             "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": "900"})
    pages = (d.get("query") or {}).get("pages") or {}
    out = []
    for p in pages.values():
        ii = (p.get("imageinfo") or [{}])[0]
        if not ii.get("thumburl"):
            continue
        if not p.get("title", "").lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        md = ii.get("extmetadata") or {}
        lic = (md.get("LicenseShortName") or {}).get("value", "")
        if "Fair use" in lic or "Non-free" in lic:
            continue
        if (ii.get("width") or 0) < 600 or (ii.get("height") or 0) < 450:
            continue
        out.append({"title": p["title"], "thumb": ii["thumburl"],
                    "page": ii.get("descriptionurl") or "", "license": lic,
                    "artist": (md.get("Artist") or {}).get("value", "")})
    return out


def square(data, size=600):
    from PIL import Image
    im = Image.open(io.BytesIO(data)).convert("RGB")
    w, h = im.size
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2))
    return im.resize((size, size), Image.LANCZOS)


def grab(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    ids = sys.argv[1:] or list(CATS)
    cred = json.load(open(CRED, encoding="utf-8")) if os.path.exists(CRED) else {}
    for tid in ids:
        name, cats = CATS[tid]
        got = None
        for c in cats:
            try:
                cands = cat_files(c)
            except Exception as e:
                print("  분류 실패", c, e)
                continue
            for cand in cands[:6]:
                try:
                    im = square(grab(cand["thumb"]))
                    im.save(os.path.join(OUT, tid + ".jpg"), quality=88, optimize=True)
                    got = cand
                    break
                except Exception as e:
                    print("  받기 실패", cand["title"], e)
            if got:
                break
        if not got:
            print("!! 없음", tid, name, cats)
            continue
        cred[tid] = {"name": name, "source": "Wikimedia Commons", "artist": got["artist"],
                     "license": got["license"], "page": got["page"], "title": got["title"]}
        print("ok", tid, name, "←", got["title"][:70], "|", got["license"])
    json.dump(cred, open(CRED, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    sys.exit(main())
