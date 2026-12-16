#!/usr/bin/env python3
"""v2.9.5 개편 검수 — 로컬 390x844 캡처 (홈 / 꿀팁 / 비법소스 / 카테고리 전체)"""
import http.server, socketserver, threading, functools, os, json, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "shots_v295")
os.makedirs(OUT, exist_ok=True)


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


srv = serve()
port = srv.server_address[1]
base = "http://127.0.0.1:%d/" % port
from playwright.sync_api import sync_playwright
errs = []
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    pg.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    pg.goto(base, wait_until="load")
    pg.wait_for_timeout(1600)

    pg.screenshot(path=os.path.join(OUT, "home.png"))
    pg.screenshot(path=os.path.join(OUT, "home_full.png"), full_page=True)
    info = pg.evaluate("""() => {
      const out = {};
      out.tabsOnHome = document.querySelectorAll('.ptab').length;
      out.big = [...document.querySelectorAll('.pquick__b')].map(e => e.innerText.replace(/\\n/g,' ').trim());
      out.main = (document.querySelector('.pmain')||{}).innerText;
      out.tabs = [...document.querySelectorAll('.ptab')].map(e => e.innerText.trim());
      out.duo = [...document.querySelectorAll('.duo__c')].map(e => ({t:e.innerText.replace(/\\n/g,' ').trim(), yt:(e.querySelector('.duo__ph')||{}).href}));
      out.fab = (document.getElementById('xAiFab')||{}).innerText;
      out.fabBadge = (document.querySelector('#xAiFab b')||{}).innerText;
      // 사진 위에 어두운 필름이 남아 있는지 (꿀팁·오늘의 추천)
      const dark = [...document.querySelectorAll('.card__pop, .phero__shade')].length;
      out.darkOverlays = dark;
      return out;
    }""")
    print(json.dumps(info, ensure_ascii=False, indent=1))

    # 주방 꿀팁 (타일 클릭)
    pg.locator('.pquick__b[data-cat="꿀팁"]').click()
    pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(OUT, "tips.png"))
    pg.screenshot(path=os.path.join(OUT, "tips_full.png"), full_page=True)
    t = pg.evaluate("""() => ({pop: document.querySelectorAll('.card--tip .card__pop').length,
                               cards: document.querySelectorAll('.card--tip').length,
                               first: (document.querySelector('.card--tip')||{}).innerText})""")
    print("tips:", json.dumps(t, ensure_ascii=False))

    # 비법소스 (탭)
    pg.locator('.ptab[data-cat="비법소스"]').click()
    pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(OUT, "sauce.png"))
    pg.screenshot(path=os.path.join(OUT, "sauce_full.png"), full_page=True)
    s = pg.evaluate("""() => ({names: [...document.querySelectorAll('.sauce__nm')].slice(0,8).map(e=>e.innerText),
                               cards: document.querySelectorAll('.card--sauce').length})""")
    print("sauce:", json.dumps(s, ensure_ascii=False))

    # 메인 요리 큰 버튼
    pg.goto(base, wait_until="load"); pg.wait_for_timeout(1200)
    pg.locator('.pmain').click(); pg.wait_for_timeout(1100)
    pg.screenshot(path=os.path.join(OUT, "main.png"))
    print("main:", pg.evaluate("()=>(document.querySelector('.filterbar__title')||{}).innerText"))

    # 코스 추천 bot 버튼
    pg.goto(base, wait_until="load"); pg.wait_for_timeout(1200)
    pg.locator("#xAiFab").click(force=True); pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(OUT, "course.png"))
    print("after fab:", pg.url)
    b.close()
srv.shutdown()
print("errors:", errs[:8])
