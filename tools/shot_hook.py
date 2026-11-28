#!/usr/bin/env python3
"""홈 카드 노란 제목 검수 스크린샷
   python3 tools/shot_hook.py"""
import http.server, socketserver, threading, functools, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "shots_hook"); os.makedirs(OUT, exist_ok=True)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d): os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")

def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s

def main():
    srv = serve(); port = srv.server_address[1]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w, h in [(360, 800), (390, 844)]:
            for large in (False, True):
                ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                                    is_mobile=True, has_touch=True, locale="ko-KR")
                pg = ctx.new_page()
                pg.goto(f"http://127.0.0.1:{port}/#/", wait_until="load"); pg.wait_for_timeout(1200)
                if large:
                    pg.evaluate("() => document.documentElement.classList.add('large')"); pg.wait_for_timeout(400)
                tag = f"{w}x{h}" + ("_large" if large else "")
                pg.screenshot(path=os.path.join(OUT, f"home_{tag}.png"))
                # 문제였던 두 카드(김치찌개·간장치킨) 카드만 크게
                for rid in ("kimchi-jjigae", "ganjang-chicken"):
                    el = pg.query_selector(f'a.card__img[href="#r/{rid}"]')
                    if el:
                        pg.evaluate("""(rid) => { const a=document.querySelector('a.card__img[href="#r/'+rid+'"]'); a.scrollIntoView({block:'center'}); }""", rid); pg.wait_for_timeout(400)
                        card = pg.evaluate("""(rid) => {
                          const a=document.querySelector('a.card__img[href="#r/'+rid+'"]');
                          const c=a.closest('.card'); const r=c.getBoundingClientRect();
                          return {x:r.x,y:r.y,w:r.width,h:r.height}; }""", rid)
                        pg.screenshot(path=os.path.join(OUT, f"card_{rid}_{tag}.png"),
                                      clip={"x": card["x"], "y": card["y"], "width": card["w"], "height": card["h"]})
                ctx.close()
        b.close()
    print("saved →", OUT)

if __name__ == "__main__":
    main()
