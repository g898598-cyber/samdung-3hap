#!/usr/bin/env python3
"""v2.9.7 검수 — 홈 6×2 스티커 그리드 · 한 장 레시피 상세 · 다운로드 PNG 캡처"""
import http.server, socketserver, threading, functools, os, json, sys, base64

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "shots_v297")
os.makedirs(OUT, exist_ok=True)
MODES = [a for a in sys.argv[2:] if a in ("home", "detail", "png")] or ["home", "detail", "png"]
IDS = [a for a in sys.argv[2:] if a not in ("home", "detail", "png")]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    h = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


srv = serve()
base = "http://127.0.0.1:%d/" % srv.server_address[1]
from playwright.sync_api import sync_playwright

errs = []
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    pg.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))

    if "home" in MODES:
        pg.goto(base, wait_until="load")
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(OUT, "home.png"))
        pg.screenshot(path=os.path.join(OUT, "home_full.png"), full_page=True)
        info = pg.evaluate("""() => {
          const bs=[...document.querySelectorAll('.pcat')];
          return {
            n: bs.length,
            items: bs.map(e=>({t:e.innerText.trim(), w:Math.round(e.getBoundingClientRect().width), h:Math.round(e.getBoundingClientRect().height), cat:e.dataset.cat, on:e.classList.contains('is-on')})),
            tabs: document.querySelectorAll('.ptabs').length,
            labels: [...document.querySelectorAll('.pcat__l')].map(e=>({t:e.innerText, sw:e.scrollWidth, cw:e.clientWidth})),
            firstAfterGrid: (document.querySelector('.pcats').nextElementSibling || {}).className,
          };
        }""")
        print("HOME", json.dumps(info, ensure_ascii=False))
        # 오늘의 요리 달력 → 한 달 식단표 전체 화면
        pg.locator('.calcard').click()
        pg.wait_for_timeout(900)
        pg.screenshot(path=os.path.join(OUT, "calendar.png"))
        cal = pg.evaluate("""() => ({
          open: !document.getElementById('xCalSheet').hidden,
          title: (document.getElementById('xCalTitle')||{}).innerText,
          cells: document.querySelectorAll('.x-cal__c:not(.is-empty)').length,
          today: (document.querySelector('.x-cal__c.is-today')||{}).innerText.split(String.fromCharCode(10)).join(' | '),
          sel: (document.querySelector('.x-cal__c.is-sel')||{}).innerText,
          cell1: (document.querySelector('.x-cal__c:not(.is-empty)')||{}).innerText.split(String.fromCharCode(10)).join(' | '),
          dishBtns: document.querySelectorAll('.x-cal__d:not(.is-plain)').length, overflow: [...document.querySelectorAll('.x-cal__d')].filter(e=>e.scrollWidth>e.clientWidth+1).length, rows: Math.max(...[...document.querySelectorAll('.x-cal__c')].map(e=>e.getBoundingClientRect().height|0)),
        })""")
        print("CAL", json.dumps(cal, ensure_ascii=False))
        pg.locator('.x-cal__d:not(.is-plain)').first.click()
        pg.wait_for_timeout(1100)
        print("  dish-> ", pg.evaluate("()=>({hash:location.hash, title:(document.querySelector('.rc__title')||{}).innerText, calHidden:document.getElementById('xCalSheet').hidden})"))
        for cat in ["전체", "메인요리", "반찬", "밥", "국", "찌개", "면", "김치", "디저트", "세계요리", "비법소스", "꿀팁"]:
            pg.goto(base, wait_until="load")
            pg.wait_for_timeout(700)
            pg.locator('.pcat[data-cat="%s"]' % cat).click()
            pg.wait_for_timeout(800)
            print("  click", cat, "->", pg.evaluate("()=>({title:(document.querySelector('.filterbar__title')||{}).innerText, cards:document.querySelectorAll('.grid .card, .card--tip').length, on:[...document.querySelectorAll('.pcat.is-on')].map(e=>e.dataset.cat)})"))

    if "detail" in MODES:
        for rid in (IDS or ["yangnyeom-chicken", "jeyuk", "kimchi-jjigae"]):
            pg.goto(base + "?r=" + rid + "#r/" + rid, wait_until="load")
            pg.wait_for_timeout(1800)
            pg.screenshot(path=os.path.join(OUT, "detail-%s.png" % rid))
            pg.screenshot(path=os.path.join(OUT, "detail-%s-full.png" % rid), full_page=True)
            m = pg.evaluate("""() => {
              const c=document.querySelector('.tc3');
              if(!c) return null;
              const els=[...c.querySelectorAll('*')];
              let over=0;
              c.querySelectorAll('span,p,li,b,em,strong').forEach(e=>{ if(e.scrollWidth>e.clientWidth+1) over++; });
              const cw=c.getBoundingClientRect().width;
              return {text:c.innerText.slice(0,1200), w:Math.round(cw), h:Math.round(c.getBoundingClientRect().height), over:over, hasPowers:!!document.querySelector('.tc3__powers')};
            }""")
            print("DETAIL", rid, json.dumps(m, ensure_ascii=False))

    if "png" in MODES:
        for rid in (IDS or ["yangnyeom-chicken", "jeyuk", "kimchi-jjigae"]):
            pg.goto(base + "?r=" + rid + "#r/" + rid, wait_until="load")
            pg.wait_for_timeout(1500)
            data = pg.evaluate("""async (rid) => {
              const r = window.APP_DATA.recipes.concat([window.SNACK_WRAP||{}]).find(x=>x.id===rid);
              const cv = await window.S3X._build(r);
              return cv ? cv.toDataURL('image/png') : null;
            }""", rid)
            if data and data.startswith("data:image/png;base64,"):
                raw = base64.b64decode(data.split(",", 1)[1])
                path = os.path.join(OUT, "card-%s.png" % rid)
                open(path, "wb").write(raw)
                print("PNG", rid, path, len(raw))
            else:
                print("PNG FAIL", rid, str(data)[:200])
    print("errors", errs)
    b.close()
