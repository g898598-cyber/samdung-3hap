#!/usr/bin/env python3
"""v1.1 신규 레시피 사진 생성 (병렬).

- data/image_prompts.json(part1에 있던 프롬프트) + data/image_prompts_extra.json 사용
- images 명령으로 생성한 뒤 900x900 JPEG(품질 82)로 줄여 assets/images/<id>.jpg 로 저장
사용: python3 tools/gen_images_v11.py [--workers 5] [--only id1,id2]
"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images")
STYLE = ("overhead Korean food photography, appetizing, glossy, natural window light, "
         "dark rustic wood table, high detail, no text, no watermark")


def load_prompts():
    p = {}
    for f in ("image_prompts.json", "image_prompts_extra.json"):
        path = os.path.join(ROOT, "data", f)
        if os.path.exists(path):
            p.update(json.load(open(path, encoding="utf-8")))
    return p


def gen(rid, prompt):
    dst = os.path.join(OUT, rid + ".jpg")
    if os.path.exists(dst):
        return rid, "skip"
    tmp_rel = "apps/samdung-3hap/.tmp_img/%s.jpg" % rid
    tmp = os.path.join("/workspace", tmp_rel)
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    cmd = ["images", prompt + ", " + STYLE, "--out", tmp_rel]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if r.returncode != 0 or not os.path.exists(tmp):
            return rid, "FAIL " + (r.stderr or r.stdout)[:80]
        from PIL import Image
        im = Image.open(tmp).convert("RGB")
        w, h = im.size
        s = min(w, h)
        im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
        im = im.resize((900, 900), Image.LANCZOS)
        im.save(dst, "JPEG", quality=82, optimize=True)
        os.remove(tmp)
        return rid, "ok"
    except Exception as e:
        return rid, "ERR " + str(e)[:80]


def main():
    workers, only = 5, None
    if "--workers" in sys.argv:
        workers = int(sys.argv[sys.argv.index("--workers") + 1])
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    prompts = load_prompts()
    recipes = json.load(open(os.path.join(ROOT, "data", "recipes.json"), encoding="utf-8"))["recipes"]
    todo = []
    for r in recipes:
        rid = r["id"]
        if only and rid not in only:
            continue
        if not os.path.exists(os.path.join(OUT, rid + ".jpg")) and rid in prompts:
            todo.append((rid, prompts[rid]))
    print("생성 대상:", len(todo), " 프롬프트 보유:", len(prompts))
    fails = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for rid, state in ex.map(lambda a: gen(*a), todo):
            print(" ", rid, state, flush=True)
            if state != "ok" and state != "skip":
                fails.append((rid, state))
    print("실패:", fails if fails else "없음")


if __name__ == "__main__":
    main()
