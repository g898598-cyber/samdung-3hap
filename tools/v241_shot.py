#!/usr/bin/env python3
"""v2.4.1 검수 — 공개 레시피 상세(반반 카드) 스크린샷 + 글자 넘침 측정.
   python3 tools/v241_shot.py 390 360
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
IDS = ["fs-566", "fs-567", "fs-275", "fs-3095", "tm-53345", "fs-3270"]

MEASURE = """() => {
  const out = {pic:null, ing:null, issues:[]};
  const card = document.querySelector('.phead');
  if (!card) return {error:'no .phead'};
  const pic = card.querySelector('.phead__pic');
  const img = card.querySelector('.phead__img');
  const list = card.querySelector('.phead__list');
  const r = card.getBoundingClientRect();
  out.card = {w: Math.round(r.width), h: Math.round(r.height)};
  out.pic = {w: Math.round(pic.getBoundingClientRect().width), h: Math.round(pic.getBoundingClientRect().height)};
  out.img = img ? {natural: img.naturalWidth + 'x' + img.naturalHeight,
                   shown: Math.round(img.getBoundingClientRect().width) + 'x' + Math.round(img.getBoundingClientRect().height),
                   complete: img.complete} : 'none';
  const li = list.querySelector('li');
  out.ing = li ? {n: list.querySelectorAll('li').length,
                  fs: getComputedStyle(li).fontSize,
                  scrollH: list.scrollHeight, clientH: list.clientHeight} : null;
  // 가로 넘침 검사
  card.querySelectorAll('*').forEach(el => {
    const b = el.getBoundingClientRect();
    if (b.width && (b.right > r.right + 1 || b.left < r.left - 1)) out.issues.push('overflow-x: ' + el.className);
  });
  document.querySelectorAll('.ing2 .ingc').forEach(el => {
    if (el.scrollWidth > el.clientWidth + 1) out.issues.push('body-ing-clip: ' + el.textContent.slice(0, 18));
  });
  out.bodyFont = (document.querySelector('.ing2 .ingc') || {}) ? getComputedStyle(document.querySelector('.ing2 .ingc')).fontSize : null;
  return out;
}"""


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    widths = [int(a) for a in sys.argv[1:] if a.isdigit()] or [390]
    os.makedirs(OUT, exist_ok=True)
    httpd = serve()
    port = httpd.server_address[1]
    from playwright.sync_api import sync_playwright
    report = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for W in widths:
            ctx = b.new_context(viewport={"width": W, "height": 844}, device_scale_factor=2,
                                is_mobile=True, has_touch=True, locale="ko-KR")
            for pid in IDS:
                page = ctx.new_page()
                errs = []
                page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda e: errs.append('pageerror: ' + str(e)))
                page.goto(f"http://127.0.0.1:{port}/index.html#p/{pid}", wait_until="load")
                page.wait_for_timeout(1800)
                page.screenshot(path=f"{OUT}/{W}_{pid}_top.png")
                m = page.evaluate(MEASURE)
                m["errors"] = errs
                report[f"{W}_{pid}"] = m
                page.close()
        b.close()
    print(json.dumps(report, ensure_ascii=False, indent=1))
    json.dump(report, open(os.path.join(OUT, "_report_%s.json" % "_".join(map(str, widths))), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
