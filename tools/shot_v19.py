#!/usr/bin/env python3
"""v1.9.0 화면 검수용 스크린샷 (360 · 390)
   python3 tools/shot_v19.py
"""
import asyncio, os, sys
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
from playwright.async_api import async_playwright

import functools, http.server, socketserver, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "shots_v19")
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:%d/index.html" % httpd.server_address[1]


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
        for w in (360, 390):
            ctx = await b.new_context(viewport={"width": w, "height": 844}, device_scale_factor=2,
                                      is_mobile=True, has_touch=True, locale="ko-KR")
            pg = await ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
            await pg.goto(BASE + "#home", wait_until="networkidle")
            await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f"{OUT}/home_{w}.png")
            # 전체 홈(스크롤)
            await pg.screenshot(path=f"{OUT}/home_{w}_top.png", clip={"x": 0, "y": 0, "width": w, "height": 900})

            # 파티
            await pg.click('[data-act="cat"][data-cat="파티"]')
            await pg.wait_for_timeout(500)
            await pg.screenshot(path=f"{OUT}/party_{w}.png")
            await pg.click('[data-act="party"][data-party="크리스마스"]')
            await pg.wait_for_timeout(500)
            await pg.screenshot(path=f"{OUT}/party_xmas_{w}.png")

            # 꿀팁
            await pg.click('[data-act="cat"][data-cat="꿀팁"]')
            await pg.wait_for_timeout(500)
            await pg.screenshot(path=f"{OUT}/tips_{w}.png")
            await pg.click('.tipcard')
            await pg.wait_for_timeout(450)
            await pg.screenshot(path=f"{OUT}/tips_sheet_{w}.png")
            await pg.click('#tipCardClose')

            # 디저트
            await pg.click('[data-act="cat"][data-cat="디저트"]')
            await pg.wait_for_timeout(600)
            await pg.screenshot(path=f"{OUT}/dessert_{w}.png")

            # 상세 (바이럴 레시피)
            await pg.goto(BASE + "#r/dubai-cookie", wait_until="networkidle")
            await pg.wait_for_timeout(900)
            await pg.screenshot(path=f"{OUT}/detail_viral_{w}.png")
            # 짧은 영상 모달
            await pg.click('.shortcard')
            await pg.wait_for_timeout(1600)
            await pg.screenshot(path=f"{OUT}/detail_short_{w}.png")
            await pg.click('#shortClose')

            # 상세 (기존 레시피)
            await pg.goto(BASE + "#r/jeyuk", wait_until="networkidle")
            await pg.wait_for_timeout(800)
            await pg.screenshot(path=f"{OUT}/detail_{w}.png")

            # 가로 넘침 검사
            over = await pg.evaluate("""() => {
                const bad = [];
                const dw = document.documentElement.clientWidth;
                document.querySelectorAll('body *').forEach(el => {
                  const r = el.getBoundingClientRect();
                  if (r.width > 0 && (r.right > dw + 1.5 || r.left < -1.5)) {
                    const cs = getComputedStyle(el);
                    if (cs.position === 'fixed' || cs.overflow === 'hidden') return;
                    bad.push(el.className + ':' + Math.round(r.left) + '~' + Math.round(r.right));
                  }
                });
                return bad.slice(0, 12);
            }""")
            print(w, "overflow:", over)
            print(w, "errors:", errs[:6])
            await ctx.close()
        await b.close()


asyncio.run(main())
