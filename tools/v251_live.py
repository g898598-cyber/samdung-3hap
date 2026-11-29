#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.5.1 라이브 확인 — GitHub Pages 배포본에서 390×700 / 390×844 첫 화면 캡처 + 음식카드 노출 측정.
   work/samdung-3hap-git/shots_v251/live_390x700.png · live_390x844.png
"""
import os, json, urllib.request

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d):
    os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")

OUT = "/workspace/work/samdung-3hap-git/shots_v251"
BASE = "https://g898598-cyber.github.io/samdung-3hap/"
os.makedirs(OUT, exist_ok=True)


def http_code(url):
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "User-Agent": "curl/8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read()
    except Exception as e:
        return str(e), b""


for path in ["index.html", "sw.js", "assets/css/app.css", "assets/js/app.js", "assets/js/data.js"]:
    code, body = http_code(BASE + path + "?v=251check")
    extra = ""
    if path == "sw.js" and body:
        for line in body.decode("utf-8", "ignore").splitlines():
            if "const VERSION" in line:
                extra = line.strip()
    print(path, code, extra)

from playwright.sync_api import sync_playwright

res = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H in [(390, 700), (390, 844), (360, 680)]:
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        pg = ctx.new_page()
        errs, fails = [], []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("requestfailed", lambda r: fails.append(r.url))
        pg.goto(BASE + f"?v=251{W}#home", wait_until="load")
        pg.wait_for_timeout(3000)
        info = pg.evaluate("""() => {
          const r = s => { const e=document.querySelector(s); if(!e) return null;
            const b=e.getBoundingClientRect(); return {top:Math.round(b.top), bot:Math.round(b.bottom), h:Math.round(b.height)}; };
          const cards=[...document.querySelectorAll('#resultArea .card')].slice(0,2).map(e=>{const b=e.getBoundingClientRect();return {top:Math.round(b.top),bot:Math.round(b.bottom)}});
          return {tabbar:r('.tabbar'), cards, creators:r('.creators'), cats:r('.cats'), filterbar:r('.filterbar'),
                  foot:(document.querySelector('.foot p:nth-of-type(1)')||{}).innerText, innerH: innerHeight};
        }""")
        info["visibleCard"] = (info["tabbar"]["top"] - info["cards"][0]["top"]) if info["cards"] else None
        info["errors"] = errs
        info["failed"] = fails[:5]
        res[f"{W}x{H}"] = info
        if (W == 390):
            pg.screenshot(path=f"{OUT}/live_{W}x{H}.png")
        ctx.close()
    b.close()

print(json.dumps(res, ensure_ascii=False, indent=1))
