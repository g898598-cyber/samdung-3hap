#!/usr/bin/env python3
"""v1.7.1 경계 검수: 320px · 큰 글씨 · 공개 레시피 상세"""
import http.server, socketserver, threading, functools, os, sys, json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=sys.argv[1] if len(sys.argv)>1 else ".cache_v171"
os.makedirs(os.path.join(ROOT,OUT),exist_ok=True)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH","/workspace/.cache/ms-playwright")
d="/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(d): os.environ["LD_LIBRARY_PATH"]=d+":"+os.environ.get("LD_LIBRARY_PATH","")
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
socketserver.TCPServer.allow_reuse_address=True
s=socketserver.TCPServer(("127.0.0.1",0),h); threading.Thread(target=s.serve_forever,daemon=True).start()
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,tag in [(320,"320"),(390,"390large")]:
        ctx=b.new_context(viewport={"width":w,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True,locale="ko-KR")
        pg=ctx.new_page()
        pg.goto(f"http://127.0.0.1:{s.server_address[1]}/#r/jeyuk",wait_until="load"); pg.wait_for_timeout(900)
        if tag.endswith("large"): pg.evaluate("document.documentElement.classList.add('large')"); pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(ROOT,OUT,f"e_top_{tag}.png"))
        pg.evaluate("() => { const e=document.getElementById('secVideos'); window.scrollTo({top:e.getBoundingClientRect().top+scrollY-60}); }")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(ROOT,OUT,f"e_videos_{tag}.png"))
        info=pg.evaluate("""() => ({doc:document.documentElement.scrollHeight, over: [...document.querySelectorAll('.vch__card,.dsplit,.bigacts')].map(e=>Math.round(e.getBoundingClientRect().width))})""")
        print(tag, json.dumps(info))
        ctx.close()
    ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True,locale="ko-KR")
    pg=ctx.new_page()
    pg.goto(f"http://127.0.0.1:{s.server_address[1]}/#/shop",wait_until="load"); pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(ROOT,OUT,"e_shop.png"))
    pg.goto(f"http://127.0.0.1:{s.server_address[1]}/#/world",wait_until="load"); pg.wait_for_timeout(900)
    pg.screenshot(path=os.path.join(ROOT,OUT,"e_world.png"))
    ctx.close(); b.close()
s.shutdown()
