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
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page(); errs=[]
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(base, wait_until="load"); pg.wait_for_timeout(1300)
    pg.fill('#q', '김치'); pg.wait_for_timeout(800)
    print('hidden while search:', pg.evaluate("()=>({phe:getComputedStyle(document.querySelector('.phe')).display, pcats:getComputedStyle(document.querySelector('.pcats')).display})"))
    pg.goto(base + '?s=1#r/yangnyeom-chicken', wait_until='load'); pg.wait_for_timeout(1200)
    print('before:', pg.evaluate("()=>document.querySelector('.rc__sub').innerText+' || '+document.querySelectorAll('.rc__line')[0].innerText.slice(0,60)"))
    pg.locator('button[aria-label="인분 늘리기"]').click(); pg.wait_for_timeout(700)
    print('after +1:', pg.evaluate("()=>document.querySelector('.rc__sub').innerText+' || '+document.querySelectorAll('.rc__line')[0].innerText.slice(0,60)"))
    # PNG at 3 servings
    import base64
    data = pg.evaluate("""async () => { const r = S3HAP.byId('yangnyeom-chicken'); const cv = await window.S3X._build(r); return cv.toDataURL('image/png'); }""")
    open(os.path.join(ROOT,'shots_v297','card-yangnyeom-3serv.png'),'wb').write(base64.b64decode(data.split(',',1)[1]))
    print('errors', errs); b.close()
