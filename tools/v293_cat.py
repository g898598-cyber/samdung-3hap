import http.server, socketserver, threading, functools, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH","/workspace/.cache/ms-playwright")
_d="/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d): os.environ["LD_LIBRARY_PATH"]=_d+":"+os.environ.get("LD_LIBRARY_PATH","")
OUT=os.path.join(ROOT,"shots_v293")
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(("127.0.0.1",0),h); threading.Thread(target=srv.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{srv.server_address[1]}/"
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True,locale="ko-KR")
    pg=ctx.new_page(); pg.goto(base,wait_until="load"); pg.wait_for_timeout(1200)
    pg.get_by_role("button", name="간식", exact=True).first.click(); pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(OUT,"cat-snack.png"))
    print("cards:", pg.locator(".card__name").all_inner_texts()[:10])
    pg.goto(base+"#types",wait_until="load"); pg.wait_for_timeout(1000)
    pg.screenshot(path=os.path.join(OUT,"types.png"), full_page=True)
    b.close()
srv.shutdown()
