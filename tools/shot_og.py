#!/usr/bin/env python3
"""공유 카드(tools/og_share.html) 미리보기 — 1200×630 + 카톡 320px 축소 시뮬레이션.

  python3 tools/shot_og.py [out.png]
"""
import http.server, socketserver, threading, functools, os, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else "/workspace/downloads/og-share-v180.png"
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d):
    os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


MEASURE = """() => {
  const b = s => { const e=document.querySelector(s); if(!e) return null;
    const r=e.getBoundingClientRect();
    return {t:Math.round(r.top),l:Math.round(r.left),w:Math.round(r.width),h:Math.round(r.height),b:Math.round(r.bottom)}; };
  const out={};
  ['.brand','.badge','.hook','.l2','.chans','.points','.plate','.kids','.stack'].forEach(s=>out[s]=b(s));
  return out;
}"""


def main():
    httpd = serve()
    port = httpd.server_address[1]
    from playwright.sync_api import sync_playwright
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=2)
        pg.goto("http://127.0.0.1:%d/tools/og_share.html?count=2024" % port, wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(500)
        print(json.dumps(pg.evaluate(MEASURE), ensure_ascii=False, indent=1))
        pg.screenshot(path=OUT, clip={"x": 0, "y": 0, "width": 1200, "height": 630})
        br.close()
    httpd.shutdown()
    # 카톡 실제 축소(320px) 시뮬레이션
    from PIL import Image
    im = Image.open(OUT).convert("RGB")
    if im.size != (1200, 630):
        im = im.resize((1200, 630), Image.LANCZOS)
    im.save(OUT)
    small = im.resize((320, 168), Image.LANCZOS)
    small.save(os.path.splitext(OUT)[0] + "-320.png")
    small.resize((960, 504), Image.LANCZOS).save(os.path.splitext(OUT)[0] + "-320x3.png")
    print("saved", OUT, small.size)


if __name__ == "__main__":
    sys.exit(main())
