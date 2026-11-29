#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.5.1 검수 — 홈 첫 화면 배치 측정(뷰포트별) + 스크린샷
   python3 tools/v251_measure.py [shot]
"""
import http.server, socketserver, threading, functools, os, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
port = httpd.server_address[1]

from playwright.sync_api import sync_playwright

SHOT = "shot" in sys.argv
SHOTS = os.path.join(ROOT, "shots_v251")
os.makedirs(SHOTS, exist_ok=True)
SIZES = [(390, 844), (390, 700), (360, 680), (393, 759)]
out = {}

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in SIZES:
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        page = ctx.new_page()
        errs = []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.goto(f"http://127.0.0.1:{port}/", wait_until="load")
        page.wait_for_timeout(1500)
        info = page.evaluate("""() => {
          const r = s => { const e=document.querySelector(s); if(!e) return null;
            const b=e.getBoundingClientRect(); return {top:Math.round(b.top), bot:Math.round(b.bottom), h:Math.round(b.height)}; };
          const cards=[...document.querySelectorAll('#resultArea .card')].slice(0,2).map(e=>{const b=e.getBoundingClientRect();return {top:Math.round(b.top),bot:Math.round(b.bottom)}});
          const overflow=[...document.querySelectorAll('.creators *, .cats *, .filterbar *, .trio--home *')].filter(e=>e.scrollWidth-e.clientWidth>1).map(e=>e.className+'|'+e.textContent.trim().slice(0,24)+'|'+e.scrollWidth+'/'+e.clientWidth);
          const s=document.querySelector('.creators__s'); const sb=s.getBoundingClientRect();
          const av=[...document.querySelectorAll('.creator')].map(e=>{const b=e.getBoundingClientRect();return [Math.round(b.width),Math.round(b.height)]});
          return {appbar:r('.appbar'), search:r('.search'), hero:r('.trio--home'), creators:r('.creators'),
                  head:r('.creators__head'), row:r('.creators__row'), cats:r('.cats'), filterbar:r('.filterbar'),
                  shead:r('.section-head--slim'), cards, tabbar:r('.tabbar'), innerH: innerHeight,
                  subW:[Math.round(sb.width), s.scrollWidth, Math.round(sb.height)], avatars:av,
                  overflow, errs:[],
                  subText: s.textContent};
        }""")
        info["console"] = errs
        out[f"{w}x{h}"] = info
        if SHOT:
            page.screenshot(path=os.path.join(SHOTS, f"local_{w}x{h}.png"))
            page.evaluate("document.documentElement.classList.add('large')")
            page.wait_for_timeout(400)
            page.screenshot(path=os.path.join(SHOTS, f"local_{w}x{h}_large.png"))
        ctx.close()
    b.close()

print(json.dumps(out, ensure_ascii=False, indent=1))
