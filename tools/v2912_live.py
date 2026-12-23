#!/usr/bin/env python3
"""v2.9.12 라이브(gh-pages) 검증 — 새 SW 설치·캐시 키·옛 캐시 자동 삭제(모의)·오류 0건."""
import os, json
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "shots_v2912")
os.makedirs(OUT, exist_ok=True)
URL = "https://g898598-cyber.github.io/samdung-3hap/"
from playwright.sync_api import sync_playwright

res = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    errs, fails, loads = [], [], []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    pg.on("response", lambda r: fails.append("%s %s" % (r.status, r.url)) if r.status >= 400 else None)
    pg.on("load", lambda _: loads.append(1))
    pg.goto(URL, wait_until="load")
    ok = False
    for _ in range(40):
        pg.wait_for_timeout(500)
        ok = pg.evaluate("async()=>{ const reg=await navigator.serviceWorker.getRegistration(); return !!(reg && reg.active && reg.active.state==='activated' && navigator.serviceWorker.controller) }")
        if ok:
            break
    pg.wait_for_timeout(6000)  # 첫 설치 뒤 불필요한 새로고침(루프) 없는지 관찰
    res["fresh"] = pg.evaluate("""async()=>{ const reg=await navigator.serviceWorker.getRegistration(); return {
      controlled: !!navigator.serviceWorker.controller, active: reg && reg.active && reg.active.scriptURL,
      caches: await caches.keys(), flag: (()=>{try{return sessionStorage.getItem('s3hap-sw-reloaded')}catch(e){return 'err'}})(),
      appjs: [...document.scripts].map(s=>s.src).filter(s=>s.indexOf('app.js')>0),
      swCode: (await (await fetch('sw.js')).text()).match(/const VERSION = '[^']+'/)[0],
      swNoStore: (await (await fetch('sw.js')).text()).indexOf("cache: 'no-store'")>0,
      appHasUpdate: (await (await fetch('assets/js/app.js?v=2912')).text()).indexOf('controllerchange')>0,
      appHasUpdateViaCache: (await (await fetch('assets/js/app.js?v=2912')).text()).indexOf("updateViaCache: 'none'")>0,
      title: document.title, cats: document.querySelectorAll('.pcat').length } }""")
    res["fresh_loads"] = len(loads)
    pg.screenshot(path=os.path.join(OUT, "live-home.png"))

    # 옛 캐시 자동 삭제(라이브): 모의 옛 캐시 s3hap-v2.9.11 + 다른 앱 캐시 smd-v2.7.42 를 심고, SW 를 지웠다가 새로 설치되게 함
    pg.evaluate("""async()=>{ await caches.open('s3hap-v2.9.11').then(c=>c.put('/old', new Response('old'))); await caches.open('smd-v2.7.42').then(c=>c.put('/other', new Response('other'))); const rs=await navigator.serviceWorker.getRegistrations(); for (const r of rs) await r.unregister(); return await caches.keys(); }""")
    loads.clear()
    pg.goto(URL + "?reinstall=1", wait_until="load")
    for _ in range(40):
        pg.wait_for_timeout(500)
        ok = pg.evaluate("async()=>{ const reg=await navigator.serviceWorker.getRegistration(); return !!(reg && reg.active && reg.active.state==='activated' && navigator.serviceWorker.controller) }")
        if ok:
            break
    pg.wait_for_timeout(2500)
    res["reinstall"] = pg.evaluate("async()=>({caches: await caches.keys(), hasOld: (await caches.keys()).indexOf('s3hap-v2.9.11')>=0, siblingKept: (await caches.keys()).indexOf('smd-v2.7.42')>=0})")
    pg.evaluate("async()=>{ await caches.delete('smd-v2.7.42'); }")
    res["reinstall_loads"] = len(loads)
    res["errors"] = errs
    res["fails"] = [f for f in fails if "favicon" not in f][:10]
    b.close()
print(json.dumps(res, ensure_ascii=False, indent=1))
