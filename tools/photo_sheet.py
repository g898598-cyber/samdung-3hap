#!/usr/bin/env python3
"""후보를 요리별 접촉시트로 만든다 (검수용).
   python3 tools/photo_sheet.py pick     # 규칙으로 1차 선택 → data/photo_picks.json
   python3 tools/photo_sheet.py sheet N  # N번 시트(20요리×3후보) → work/shots/sheetN.png
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".cache_photos")
from fetch_food_photos import DISHES  # noqa

STOP = {"korean", "food", "cuisine", "the", "and", "with", "stir", "fry", "fries", "fried",
        "soup", "bowl", "rice", "egg", "pork", "beef", "chicken", "noodle", "noodles", "by",
        "in", "of", "a", "at", "jpg", "jpeg", "png", "file", "korea", "salad", "set", "lunch"}


def tokens(text):
    return {t for t in re.split(r"[^a-z0-9가-힣]+", (text or "").lower()) if len(t) > 2 and t not in STOP}


def norm(text):
    return re.sub(r"[^a-z0-9가-힣]+", "", (text or "").lower())


def matches(want_forms, blob):
    """want_forms: 정규화된 검색어 문자열들. blob과 부분 일치하면 관련 있음."""
    nb = norm(blob)
    for w in want_forms:
        if len(w) < 4:
            continue
        if w in nb:
            return True
        # 단어별 일치 (예: 'jeyuk' + 'bokkeum')
        parts = [x for x in re.split(r"[^a-z0-9가-힣]+", w) if len(x) > 3]
        if len(parts) > 1 and all(x in nb for x in parts):
            return True
    return False


def pick():
    cands = json.load(open(os.path.join(ROOT, "data/photo_candidates.json")))
    rec = json.load(open(os.path.join(ROOT, "data/recipes.json")))
    picks = {}
    for r in rec["recipes"]:
        rid = r["id"]
        ko, queries, cats = DISHES.get(rid, ("", [], []))
        want = set()
        for q in queries + cats:
            want |= tokens(q)
        want_forms = [norm(q) for q in (queries + cats + [ko])]
        best = []
        for n, c in enumerate(cands.get(rid, [])):
            if not os.path.exists(os.path.join(CACHE, f"{rid}__{n}.jpg")):
                continue
            blob = " ".join([c["title"], c.get("desc") or "", c.get("credit") or ""])
            if not matches(want_forms, blob):
                continue
            c["overlap"] = 1
            c["idx"] = n
            best.append(c)
        best.sort(key=lambda c: (-c["score"], c["idx"]))
        picks[rid] = best
    json.dump(picks, open(os.path.join(ROOT, "data/photo_picks.json"), "w"), ensure_ascii=False, indent=1)
    print("picked", sum(1 for v in picks.values() if v), "/100")


def sheet(n, per=8, cols=4):
    picks = json.load(open(os.path.join(ROOT, "data/photo_picks.json")))
    rec = json.load(open(os.path.join(ROOT, "data/recipes.json")))
    ids = [r["id"] for r in rec["recipes"]]
    names = {r["id"]: r["name"] for r in rec["recipes"]}
    chunk = ids[n * per:(n + 1) * per]
    tw, th = 265, 200
    lab = 24
    W = cols * tw + 150
    H = len(chunk) * (th + lab)
    sheet_img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(sheet_img)
    try:
        font = ImageFont.truetype("/workspace/apps/samdung-3hap/assets/fonts/Pretendard-Bold.otf", 20)
        fs = ImageFont.truetype("/workspace/apps/samdung-3hap/assets/fonts/Pretendard-Regular.otf", 15)
    except Exception:
        font = fs = ImageFont.load_default()
    for ri, rid in enumerate(chunk):
        y = ri * (th + lab)
        d.text((6, y + 8), f"{names[rid]}", fill="black", font=font)
        d.text((6, y + 34), rid, fill="gray", font=fs)
        for ci, c in enumerate(picks.get(rid, [])[:cols]):
            x = 150 + ci * tw
            p = os.path.join(CACHE, f"{rid}__{c['idx']}.jpg")
            try:
                im = Image.open(p).convert("RGB")
                im.thumbnail((tw - 6, th - 6))
                sheet_img.paste(im, (x + 3, y + 3))
            except Exception as e:
                d.text((x + 8, y + 40), f"ERR {e}", fill="red", font=fs)
            d.rectangle([x, y, x + tw - 1, y + th - 1], outline="#cccccc")
            d.text((x + 4, y + th + 2), f"#{c['idx']} s={c['score']:.0f} o={c['overlap']}", fill="#444", font=fs)
    out = f"/workspace/work/shots/sheet{n}.png"
    sheet_img.save(out)
    print("saved", out, sheet_img.size)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "pick":
        pick()
    else:
        sheet(int(sys.argv[2]))
