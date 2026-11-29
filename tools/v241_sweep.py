#!/usr/bin/env python3
"""v2.4.1 전수 검사 — 공개 레시피 표본을 실제로 열어 사진 깨짐·가로 넘침이 0건인지 확인.
   python3 tools/v241_sweep.py [표본수=72]
"""
import http.server
import os
import socketserver
import sys
import threading
import functools
import json
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


JS = """() => {
  const card = document.querySelector('.phead');
  if (!card) return {err: 'no card'};
  const img = card.querySelector('.phead__img');
  const r = card.getBoundingClientRect();
  const bad = [];
  card.querySelectorAll('*').forEach(el => {
    const b = el.getBoundingClientRect();
    if (b.width && (b.right > r.right + 1.5 || b.left < r.left - 1.5)) bad.push(el.className || el.tagName);
  });
  return {
    hash: location.hash,
    bodyLen: document.getElementById('view').innerHTML.length,
    imgOk: img ? (img.complete && img.naturalWidth > 0) : false,
    src: img ? img.getAttribute('src') : null,
    tag: (card.querySelector('.phead__tag') || {}).textContent,
    overflow: bad,
    h: Math.round(r.height)
  };
}"""


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 72
    recs = json.load(open(os.path.join(ROOT, "data", "public_recipes.json"), encoding="utf-8"))["recipes"]
    random.seed(7)
    # 나라·분류가 골고루 섞이게 층화 표본
    buckets = {}
    for r in recs:
        buckets.setdefault((r["country"], r["category"]), []).append(r)
    sample = []
    per = max(1, n // len(buckets))
    for k, arr in buckets.items():
        sample += random.sample(arr, min(per, len(arr)))
    sample = sample[:n]

    httpd = serve()
    port = httpd.server_address[1]
    from playwright.sync_api import sync_playwright
    bad, rows = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        page = ctx.new_page()
        for i, r in enumerate(sample):
            # 앱은 해시만 바뀌면 기록 가드가 홈으로 되돌리므로, 문서를 새로 열어 딥링크로 들어간다
            page.goto(f"http://127.0.0.1:{port}/index.html?n={i}#p/{r['id']}", wait_until="load")
            try:
                page.wait_for_selector(".phead", timeout=6000)
            except Exception:
                pass
            page.wait_for_timeout(250)
            m = page.evaluate(JS)
            m["name"] = r["name"]
            rows.append(m)
            if m.get("err") or not m.get("imgOk") or m.get("overflow"):
                bad.append(m)
        b.close()

    print("표본 %d개 · 사진 깨짐/넘침 %d건" % (len(rows), len(bad)))
    for x in bad[:12]:
        print("  !!", x)
    tag = {}
    for x in rows:
        tag[x.get("tag")] = tag.get(x.get("tag"), 0) + 1
    print("  표시 분포:", tag)
    srcs = {}
    for x in rows:
        srcs[x.get("src")] = srcs.get(x.get("src"), 0) + 1
    print("  사진 종류 %d종" % len(srcs))
    print("RESULT:", "OK" if not bad else "문제 있음")


if __name__ == "__main__":
    main()
