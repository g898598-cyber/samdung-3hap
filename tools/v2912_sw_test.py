#!/usr/bin/env python3
"""v2.9.12 자동 업데이트(Service Worker) 로컬 업그레이드 경로 검증.
옛 버전(HEAD: sw.js v2.9.11 + index.html + app.js)을 먼저 서빙해 SW 를 설치·제어하게 한 뒤,
새 버전(작업트리)으로 바꿔 '다시 열기' 시 자동 새로고침·옛 캐시 삭제·no-store 최신 서빙을 확인한다.
GitHub Pages 와 같은 Cache-Control: max-age=600 을 붙여 HTTP 캐시까지 흉내 낸다."""
import os, sys, json, threading, subprocess, time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def old_blob(p):
    return subprocess.check_output(["git", "-C", ROOT, "show", "HEAD:" + p.lstrip("/")])


OLD = {"/sw.js": old_blob("sw.js"), "/index.html": old_blob("index.html"), "/assets/js/app.js": old_blob("assets/js/app.js")}
STATE = {"mode": "old", "hits": [], "patch": "", "sw": [], "docs": []}


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, *a):
        pass

    def end_headers(self):
        p = urlparse(self.path).path
        if p.endswith((".html", ".js", ".css", ".json")):
            self.send_header("Cache-Control", "public, max-age=600")
        super().end_headers()

    def do_GET(self):
        p = urlparse(self.path).path
        STATE["hits"].append(p)
        if self.headers.get("Sec-Fetch-Dest") == "document" or self.headers.get("Sec-Fetch-Mode") == "navigate":
            STATE["docs"].append((p + ("?" + urlparse(self.path).query if urlparse(self.path).query else ""), STATE["mode"]))
        if self.headers.get("Service-Worker") or p == "/sw.js":
            STATE["sw"].append((self.headers.get("Service-Worker"), self.headers.get("If-None-Match")))
        if STATE["mode"] == "old" and (p == "/" or p in OLD):
            key = "/index.html" if p == "/" else p
            body = OLD[key]
            ct = "text/html" if key.endswith(".html") else "application/javascript"
            self.send_response(200)
            self.send_header("Content-Type", ct + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if p in ("/", "/index.html") and STATE["patch"]:
            body = open(os.path.join(ROOT, "index.html"), "rb").read().replace(b"<body", ("<!--%s--><body" % STATE["patch"]).encode(), 1)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return super().do_GET()


srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/" % port

from playwright.sync_api import sync_playwright

res = {}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    errs, fails, navs = [], [], []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    pg.on("response", lambda r: fails.append("%s %s" % (r.status, r.url)) if r.status >= 400 else None)
    loads = []
    pg.on("load", lambda _: loads.append(1))
    cdp = ctx.new_cdp_session(pg)

    # 1) 옛 버전 접속 → 옛 SW 설치·제어
    pg.goto(URL, wait_until="load")
    for _ in range(40):
        pg.wait_for_timeout(500)
        ok = pg.evaluate("async()=>{ if(!('serviceWorker' in navigator)) return false; const reg=await navigator.serviceWorker.getRegistration(); return !!(reg && reg.active && navigator.serviceWorker.controller) }")
        if ok:
            break
    res["step1_old"] = pg.evaluate("async()=>{ const reg=await navigator.serviceWorker.getRegistration(); return {controller:!!navigator.serviceWorker.controller, active: reg&&reg.active&&reg.active.state, caches: await caches.keys(), appjs:[...document.scripts].map(s=>s.src).filter(s=>s.indexOf('app.js')>0)} }")
    loads.clear(); STATE["docs"].clear()

    # 2) 배포(서빙 전환) → 사용자가 앱을 다시 엶 (브라우저 HTTP 캐시는 비운 보통의 경우)
    STATE["mode"] = "new"
    cdp.send("Network.clearBrowserCache")
    pg.goto(URL + "?reopen=1", wait_until="load")
    pg.wait_for_timeout(6000)  # SW install→activate→claim→controllerchange→reload
    res["step2_after_update"] = pg.evaluate("async()=>{ const reg=await navigator.serviceWorker.getRegistration(); return {url:location.href, controller:!!navigator.serviceWorker.controller, caches: await caches.keys(), newCode: [...document.scripts].some(s=>s.src.indexOf('app.js?v=2912')>0), marker: document.documentElement.outerHTML.indexOf('s3hap-sw-reloaded')>=0, flag: (()=>{try{return sessionStorage.getItem('s3hap-sw-reloaded')}catch(e){return 'err'}})(), title:document.title} }")
    res["step2_doc_loads"] = len(loads)
    res["step2_docs"] = STATE["docs"]

    # 3) 루프 방지: 잠잠한 뒤 추가 새로고침 없는지
    loads.clear()
    pg.wait_for_timeout(3000)
    res["step3_loads_after_idle"] = len(loads)

    # 4) no-store 확인: HTTP 캐시가 신선(max-age=600)한 상태에서 서버 index.html 내용만 바꿈 → 다시 열면 즉시 새 내용이어야 함
    STATE["patch"] = "NOSTORE-PROBE-2912"
    pg.goto(URL + "?probe=1", wait_until="load")
    pg.wait_for_timeout(1500)
    res["step4_nostore"] = pg.evaluate("()=>document.documentElement.outerHTML.indexOf('NOSTORE-PROBE-2912')>=0")
    STATE["patch"] = ""

    # 5) visibilitychange / focus 시 reg.update() 호출 확인 (sw.js 요청 수)
    pg.wait_for_timeout(1500)
    n0 = len(STATE["sw"])
    pg.evaluate("()=>{ document.dispatchEvent(new Event('visibilitychange')); window.dispatchEvent(new Event('focus')); }")
    pg.wait_for_timeout(2000)
    n1 = len(STATE["sw"])
    pg.evaluate("()=>{ document.dispatchEvent(new Event('visibilitychange')); window.dispatchEvent(new Event('focus')); window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true})); }")
    pg.wait_for_timeout(2000)
    n2 = len(STATE["sw"])
    res["step5_sw_requests"] = {"before": n0, "after_first": n1, "after_second": n2}

    # 6) 오프라인 폴백: 네트워크 끊고 다시 열어도 캐시로 열리는지
    ctx.set_offline(True)
    try:
        pg.goto(URL + "?offline=1", wait_until="load", timeout=15000)
        pg.wait_for_timeout(1200)
        res["step6_offline"] = pg.evaluate("()=>({title:document.title, hasApp: !!document.querySelector('.pcat, #app, .phe2'), len: document.body.innerText.length})")
        res["step6_docs"] = STATE["docs"][-2:]
    except Exception as e:
        res["step6_offline"] = "ERR " + str(e)[:200]
    ctx.set_offline(False)

    res["errors"] = errs
    res["fails"] = [f for f in fails if "favicon" not in f][:10]
    b.close()
srv.shutdown()
print(json.dumps(res, ensure_ascii=False, indent=1))
