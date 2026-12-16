#!/usr/bin/env python3
"""v2.9.5 회귀 검수 — 타일별 카테고리·상세·검색·탭 이동이 그대로 동작하는지"""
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
    pg.goto(base, wait_until="load"); pg.wait_for_timeout(1500)

    for cat in ["반찬", "디저트", "세계요리", "메인요리", "꿀팁"]:
        pg.goto(base, wait_until="load"); pg.wait_for_timeout(1100)
        big = pg.locator('.pquick__b[data-cat="%s"], .pmain[data-cat="%s"]' % (cat, cat))
        if big.count():
            big.first.click()
        else:
            pg.locator('.ptab[data-cat="%s"]' % cat).click()
        pg.wait_for_timeout(1000)
        info = pg.evaluate("""() => ({tabs: document.querySelectorAll('.ptab').length,
            on: (document.querySelector('.ptab.is-on')||{}).innerText,
            title: (document.querySelector('.filterbar__title')||{}).innerText,
            cards: document.querySelectorAll('#resultArea .card').length,
            tips: document.querySelectorAll('.card--tip').length})""")
        print(cat, json.dumps(info, ensure_ascii=False), pg.url.split("/")[-1])
        pg.screenshot(path=os.path.join(OUT, "cat-%s.png" % cat))

    # 상세 진입 + 뒤로
    pg.goto(base, wait_until="load"); pg.wait_for_timeout(1100)
    pg.locator('.duo__b').first.click(); pg.wait_for_timeout(1000)
    u1 = pg.url
    pg.screenshot(path=os.path.join(OUT, "detail.png"))
    pg.go_back(); pg.wait_for_timeout(900)
    print("detail:", u1.split("/")[-1], "->", pg.url.split("/")[-1])

    # 검색
    pg.goto(base + "#home", wait_until="load"); pg.wait_for_timeout(900)
    pg.locator('#q').fill("김치"); pg.locator('#q').press("Enter"); pg.wait_for_timeout(1200)
    print("search cards:", pg.evaluate("()=>document.querySelectorAll('#resultArea .card').length"), "tabs:", pg.evaluate("()=>document.querySelectorAll('.ptab').length"))
    pg.screenshot(path=os.path.join(OUT, "search.png"))

    # 장보기 / 내 레시피
    for t in ["shop", "my", "types"]:
        pg.goto(base + "#" + t, wait_until="load"); pg.wait_for_timeout(900)
        print(t, "ok", pg.evaluate("()=>document.querySelectorAll('.view > *').length"))
    b.close()
srv.shutdown()
print("errors:", errs[:8])
