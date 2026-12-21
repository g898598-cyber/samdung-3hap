#!/usr/bin/env python3
"""v2.9.7 최종 QA — 검색·카테고리·인분변경·달력·레시피 이동·큰글씨"""
import http.server, socketserver, threading, functools, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps): os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
h = functools.partial(Q, directory=ROOT)
srv = socketserver.TCPServer(("127.0.0.1", 0), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = "http://127.0.0.1:%d/" % srv.server_address[1]
from playwright.sync_api import sync_playwright
errs = []
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    pg.on("console", lambda m: errs.append(m.type+": "+m.text) if m.type=="error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: "+str(e)))
    pg.goto(base, wait_until="load"); pg.wait_for_timeout(1400)
    # search
    pg.fill('#q', '김치'); pg.wait_for_timeout(900)
    print('search:', pg.evaluate("()=>({title:(document.querySelector('.filterbar__title')||{}).innerText, cards:document.querySelectorAll('.grid .card').length, phe:!!document.querySelector('.phe'), gridBtn:!!document.querySelector('.pcats')})"))
    pg.fill('#q', ''); pg.wait_for_timeout(700)
    # large font
    pg.locator('#scaleToggle').click(); pg.wait_for_timeout(400)
    print('large:', pg.evaluate("()=>document.documentElement.classList.contains('large')"))
    pg.locator('#scaleToggle').click(); pg.wait_for_timeout(300)
    # detail servings
    pg.goto(base + '?s=1#r/yangnyeom-chicken', wait_until='load'); pg.wait_for_timeout(1200)
    before = pg.evaluate("()=>document.querySelector('.rc__line').innerText")
    pg.locator('.dtop button').filter(has_text='').count()
    # find plus button
    plus = pg.locator('button[data-act="serv-plus"], button[aria-label*="인분 늘"]').first
    if plus.count() == 0:
        plus = pg.locator('.dserv button, .serv button').last
    print('serving buttons:', pg.evaluate("()=>[...document.querySelectorAll('.detail button')].filter(b=>/\\+|−|-/.test(b.innerText)).slice(0,6).map(b=>b.innerText+':'+(b.dataset.act||''))"))
    pg.goto(base + '?s=2#home', wait_until='load'); pg.wait_for_timeout(1200)
    # calendar -> dish -> back
    pg.locator('.calcard').click(); pg.wait_for_timeout(600)
    pg.locator('.x-cal__d:not(.is-plain)').nth(4).click(); pg.wait_for_timeout(900)
    print('cal dish:', pg.evaluate("()=>({hash:location.hash, title:(document.querySelector('.rc__title')||{}).innerText})"))
    pg.go_back(); pg.wait_for_timeout(900)
    print('after back:', pg.evaluate("()=>({hash:location.hash, home:!!document.querySelector('.pcats')})"))
    # fav click on calendar card? open calendar then esc
    pg.locator('.calcard').click(); pg.wait_for_timeout(500)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
    print('esc closed:', pg.evaluate("()=>document.getElementById('xCalSheet').hidden"))
    # bottom tabs
    for t in ['types','shop','my','home']:
        pg.locator('.tab[data-tab="%s"]' % t).click(); pg.wait_for_timeout(700)
    print('tabs ok hash:', pg.evaluate("()=>location.hash"))
    print('errors', errs)
    b.close()
