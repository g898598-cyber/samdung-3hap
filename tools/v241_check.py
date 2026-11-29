#!/usr/bin/env python3
"""v2.4.1 검수 — 반반 카드 동작(인분·큰글씨·사진깨짐·넘침)을 실제로 눌러 확인한다.
   python3 tools/v241_check.py
"""
import http.server
import os
import socketserver
import sys
import threading
import functools
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
OUT = os.path.join(ROOT, "shots_v241")
IDS = ["fs-566", "fs-275", "fs-3270", "tm-53345", "fs-3095"]


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


JS_MEASURE = """() => {
  const card = document.querySelector('.phead');
  const list = card.querySelector('.phead__list');
  const img = card.querySelector('.phead__img');
  const r = card.getBoundingClientRect();
  const bad = [];
  card.querySelectorAll('*').forEach(el => {
    const b = el.getBoundingClientRect();
    if (b.width && (b.right > r.right + 1.5 || b.left < r.left - 1.5)) bad.push(el.className || el.tagName);
  });
  const li = list.querySelector('li');
  return {
    card: [Math.round(r.width), Math.round(r.height)],
    first: li ? li.textContent : null,
    lan: list.querySelectorAll('li').length,
    fs: li ? getComputedStyle(li).fontSize : null,
    scrollable: list.scrollHeight > list.clientHeight + 2,
    morePill: !!document.querySelector('.phead__ing.is-more'),
    imgOk: !img || (img.complete && img.naturalWidth > 0),
    noimg: card.querySelector('.phead__pic').classList.contains('is-noimg'),
    tag: (card.querySelector('.phead__tag') || {}).textContent,
    chibi: (card.querySelector('.phead__chibi img') || {}).getAttribute ? card.querySelector('.phead__chibi img').getAttribute('src') : null,
    bodyFont: document.querySelector('.ing2 .ingc') ? getComputedStyle(document.querySelector('.ing2 .ingc')).fontSize : null,
    overflow: bad
  };
}"""


def main():
    httpd = serve()
    port = httpd.server_address[1]
    report = {}
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for W in (390, 360):
            ctx = b.new_context(viewport={"width": W, "height": 844}, device_scale_factor=2,
                                is_mobile=True, has_touch=True, locale="ko-KR")
            for pid in IDS:
                page = ctx.new_page()
                errs = []
                page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda e: errs.append('pageerror: ' + str(e)))
                page.goto(f"http://127.0.0.1:{port}/index.html#p/{pid}", wait_until="load")
                page.wait_for_timeout(1600)
                row = {"base": page.evaluate(JS_MEASURE)}
                # 4인분으로 올려 수량이 따라 바뀌는지
                page.click('.servpill [data-d="1"]')
                page.wait_for_timeout(350)
                page.click('.servpill [data-d="1"]')
                page.wait_for_timeout(600)
                row["four"] = page.evaluate(JS_MEASURE)
                # 큰 글씨 모드
                page.evaluate("document.documentElement.classList.add('large')")
                page.wait_for_timeout(400)
                row["large"] = page.evaluate(JS_MEASURE)
                page.screenshot(path=f"{OUT}/{W}_{pid}_large.png")
                page.evaluate("document.documentElement.classList.remove('large')")
                # 사진이 깨졌을 때 폴백
                page.evaluate("""() => { const i = document.querySelector('.phead__img'); if (i) i.src = 'assets/images/__none__.jpg'; }""")
                page.wait_for_timeout(900)
                row["broken"] = page.evaluate(JS_MEASURE)
                page.screenshot(path=f"{OUT}/{W}_{pid}_broken.png")
                row["errors"] = errs
                report[f"{W}_{pid}"] = row
                page.close()
        b.close()
    os.makedirs(OUT, exist_ok=True)
    json.dump(report, open(os.path.join(OUT, "_check.json"), "w"), ensure_ascii=False, indent=1)
    ok = True
    for k, v in report.items():
        for mode in ("base", "four", "large", "broken"):
            m = v[mode]
            if m["overflow"] or (mode != "broken" and not m["imgOk"]) or v["errors"]:
                ok = False
                print("!!", k, mode, m["overflow"], m["imgOk"], v["errors"])
    print(json.dumps(report, ensure_ascii=False, indent=1)[:4000])
    print("RESULT:", "OK" if ok else "문제 있음")


if __name__ == "__main__":
    main()
