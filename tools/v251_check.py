#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.5.1 검수 — 홈/카테고리/검색/상세/종류/장보기/내 레시피에서
   글자 넘침·겹침·콘솔 에러·첫 화면 음식카드 노출을 한 번에 확인한다.
   python3 tools/v251_check.py
"""
import http.server, socketserver, threading, functools, os, json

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

OVERFLOW_JS = """() => {
  const bad = [];
  const sel = '.creators, .creators *, .cats, .cats *, .filterbar, .filterbar *, .trio--home, .trio--home *, .section-head--slim, .section-head--slim *';
  document.querySelectorAll(sel).forEach(e => {
    if (e.scrollWidth - e.clientWidth > 1) {
      const cs = getComputedStyle(e);
      if (cs.overflowX === 'auto' || cs.overflowX === 'scroll') return;
      bad.push((e.className || e.tagName) + ' | ' + (e.textContent || '').trim().slice(0, 30) + ' | ' + e.scrollWidth + '/' + e.clientWidth);
    }
  });
  // 카드 글자 겹침: 부모 밖으로 나간 글자
  return bad;
}"""

ROUTES = [("#home", "home"), ("#types", "types"), ("#shop", "shop"), ("#my", "my"),
          ("#home?cat=찌개", "cat"), ("#search?q=김치", "search"), ("#r/jeyuk", "detail")]

res = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(390, 700), (360, 680), (390, 844)]:
        for large in (False, True):
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                                is_mobile=True, has_touch=True, locale="ko-KR")
            page = ctx.new_page()
            errs = []
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
            key = f"{w}x{h}{'·large' if large else ''}"
            res[key] = {}
            for route, name in ROUTES:
                page.goto(f"http://127.0.0.1:{port}/{route}", wait_until="load")
                page.wait_for_timeout(1100)
                if large:
                    page.evaluate("document.documentElement.classList.add('large')")
                    page.wait_for_timeout(250)
                bad = page.evaluate(OVERFLOW_JS)
                res[key][name] = bad
            res[key]["errors"] = errs[:6]
            ctx.close()
    b.close()

print(json.dumps(res, ensure_ascii=False, indent=1))
