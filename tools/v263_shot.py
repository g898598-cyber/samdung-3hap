#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.3 검수 — 390×844 모바일 화면으로 홈 12개 순서 · 김치 · 디저트 소분류를 찍는다.

  python3 tools/v263_shot.py            # 저장소 파일을 라이브 주소에 갈아끼워 찍기
  python3 tools/v263_shot.py live       # 실제 라이브(gh-pages) 화면 찍기
"""
import mimetypes
import os
import sys

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d):
    os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")

from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "shots_v263")
BASE = "https://g898598-cyber.github.io/samdung-3hap/"
TAG = "live" if "live" in sys.argv else "local"
LOCAL = "live" not in sys.argv
os.makedirs(OUT, exist_ok=True)


def serve(route):
    url = route.request.url
    rel = url[len(BASE):].split("?")[0].split("#")[0] or "index.html"
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(path):
        return route.fulfill(status=404, body="not found")
    ext = os.path.splitext(path)[1]
    ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
    if ext == ".js":
        ctype = "application/javascript; charset=utf-8"
    elif ext in (".json", ".webmanifest"):
        ctype = "application/json; charset=utf-8"
    elif ext == ".html":
        ctype = "text/html; charset=utf-8"
    elif ext == ".css":
        ctype = "text/css; charset=utf-8"
    return route.fulfill(status=200, path=path, content_type=ctype)


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale="ko-KR",
                        service_workers="block")
    pg = ctx.new_page()
    errs, fails = [], []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("requestfailed", lambda r: fails.append(r.url))
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    if LOCAL:
        pg.route(BASE + "**", serve)

    seq = [0]

    def go(hash_, wait=2200):
        seq[0] += 1
        pg.goto(BASE + "?v=263-" + str(seq[0]) + hash_, wait_until="load")
        pg.wait_for_timeout(wait)

    # ① 홈 — 12개 카테고리 순서
    go("#home", 2600)
    pg.screenshot(path=os.path.join(OUT, TAG + "_01_home.png"))
    cats = pg.evaluate("""() => [...document.querySelectorAll('.cats--grid .cat__label')].map(e=>e.textContent.trim())""")
    print("카테고리:", cats)
    print("12개?", len(cats) == 12, "· 8번째:", cats[7] if len(cats) > 7 else "-")

    # ② 김치
    go("#home", 1200)
    pg.click('.cat[data-cat="김치"]')
    pg.wait_for_timeout(1400)
    info = pg.evaluate("""() => {
      const c = document.querySelector('#resultArea .count');
      const cards = [...document.querySelectorAll('#resultArea .card__dish')].slice(0,8).map(e=>e.textContent);
      const bad = [...document.querySelectorAll('#resultArea img')].filter(i=>i.complete && i.naturalWidth===0).length;
      return {count: c && c.textContent, first: cards, broken: bad,
              title: (document.querySelector('.section-head h2')||{}).textContent};
    }""")
    print("김치:", info)
    pg.screenshot(path=os.path.join(OUT, TAG + "_02_kimchi_top.png"))
    pg.evaluate("document.querySelector('#resultArea').scrollIntoView({block:'start'})")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT, TAG + "_03_kimchi_grid.png"))
    pg.evaluate("window.scrollBy(0,700)")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT, TAG + "_04_kimchi_grid2.png"))
    # 썸네일 글씨 잘림 검사 (keep-all)
    clip = pg.evaluate("""() => [...document.querySelectorAll('#resultArea .card__hook, #resultArea .card__dish')]
        .filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.trim()).slice(0,10)""")
    print("썸네일 글씨 넘침:", clip)

    # ③ 디저트 — 소분류 칩
    go("#home", 1200)
    pg.click('.cat[data-cat="디저트"]')
    pg.wait_for_timeout(1400)
    dinfo = pg.evaluate("""() => {
      const chips = [...document.querySelectorAll('.pchips .pchip')].map(e=>e.textContent.trim());
      const c = document.querySelector('#resultArea .count');
      return {chips: chips, count: c && c.textContent,
              title: (document.querySelector('.section-head h2')||{}).textContent};
    }""")
    print("디저트:", dinfo)
    pg.screenshot(path=os.path.join(OUT, TAG + "_05_dessert_chips.png"))
    for lab, name in (("설 음식", "06_dessert_seol"), ("추석 음식", "07_dessert_chuseok"), ("크리스마스 음식", "08_dessert_xmas")):
        pg.click('.pchips .pchip:has-text("%s")' % lab)
        pg.wait_for_timeout(1100)
        r = pg.evaluate("""() => ({n: (document.querySelector('#resultArea .count')||{}).textContent,
            title: (document.querySelector('.section-head h2')||{}).textContent,
            broke: [...document.querySelectorAll('#resultArea img')].filter(i=>i.complete&&i.naturalWidth===0).length})""")
        print(lab, r)
        pg.screenshot(path=os.path.join(OUT, TAG + "_" + name + ".png"))

    # ④ 상세 — 김치 한 개 (사진·재료·영상 카드)
    go("#r/silbi-kimchi", 2600)
    pg.screenshot(path=os.path.join(OUT, TAG + "_09_detail_kimchi.png"))
    b.close()
    print("console errors:", errs[:8])
    print("failed requests:", [f for f in fails if 'youtube' not in f][:5])
    print("저장:", OUT)
