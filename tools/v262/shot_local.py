#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.2 검수용 — 저장소 파일을 라이브 주소(https://g898598-cyber.github.io/samdung-3hap/)로
   갈아끼워 390×844 모바일 화면을 찍는다 (배포 전 로컬 확인)."""
import os, sys, mimetypes
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d):
    os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "shots_v262")
BASE = "https://g898598-cyber.github.io/samdung-3hap/"
TAG = sys.argv[1] if len(sys.argv) > 1 else "local"
LOCAL = "--live" not in sys.argv
os.makedirs(OUT, exist_ok=True)


def serve(route):
    url = route.request.url
    rel = url[len(BASE):].split("?")[0].split("#")[0] or "index.html"
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(path):
        return route.fulfill(status=404, body="not found")
    ext = os.path.splitext(path)[1]
    ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
    if ext in (".js",):
        ctype = "application/javascript; charset=utf-8"
    elif ext in (".json", ".webmanifest"):
        ctype = "application/json; charset=utf-8"
    elif ext in (".html",):
        ctype = "text/html; charset=utf-8"
    elif ext in (".css",):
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

    def go(hash_, wait=2500):
        seq[0] += 1
        pg.goto(BASE + "?v=262-" + str(seq[0]) + hash_, wait_until="load")
        pg.wait_for_timeout(wait)

    # ① 홈 상단 — 12개 카테고리 버튼 순서
    go("#home", 3000)
    pg.screenshot(path=f"{OUT}/{TAG}_01_home_top.png")
    cats = pg.evaluate("""() => [...document.querySelectorAll('.cats--grid .cat__label')].map(e=>e.textContent.trim())""")
    print("순서:", cats)

    # ② 홈 카드 — 지코바 흰 접시 · 밝아진 사진 (카테고리 줄 아래까지 스크롤)
    pg.evaluate("document.querySelector('.filterbar').scrollIntoView({block:'start'})")
    pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/{TAG}_02_home_cards.png")
    pg.evaluate("window.scrollBy(0,520)")
    pg.wait_for_timeout(500)
    pg.screenshot(path=f"{OUT}/{TAG}_03_home_cards2.png")

    # ③ 상세 상단 — 실제 요리 영상
    go("#r/jeyuk", 3500)
    pg.screenshot(path=f"{OUT}/{TAG}_04_detail_top.png")
    info = pg.evaluate("""() => {
      const box=document.querySelector('[data-hero]');
      const f=document.querySelector('.hmedia__frame');
      const hm=document.querySelector('.hmedia__poster');
      const ing=document.querySelector('.dsec--ing');
      const sc=document.querySelector('.shortcard');
      return {kind:box&&box.getAttribute('data-kind'), vid:box&&box.getAttribute('data-vid'),
        playing:box&&box.getAttribute('data-playing'),
        frame:f?f.src.slice(0,120):null,
        posterOpacity:hm?getComputedStyle(hm).opacity:null,
        ingTop: ing?Math.round(ing.getBoundingClientRect().top):null,
        shortcard: !!sc};
    }""")
    print("상세:", info)
    # 재료 위치 확인용 — 스크롤 없이 844 안에 재료 첫 줄이 보이는지
    pg.screenshot(path=f"{OUT}/{TAG}_05_detail_ing.png")
    b.close()
    print("errors:", errs[:5])
    print("failed:", fails[:5])
    print("저장:", OUT)
