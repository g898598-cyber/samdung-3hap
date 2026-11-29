#!/usr/bin/env python3
"""공유 카드(assets/images/og-share.png) 치킨 쪽 좌하단에 '삼둥3합' 브랜드 배지를 얹는다.

  python3 tools/og_badge.py            # assets/images/og-share.png 를 새로 만든다

- 기존 카드 그림(고화질 치킨·훅 카피·세쌍둥이)은 그대로 두고, 치킨 위 좌하단에만 배지를 합성한다.
  (2026-11-29 사용자 피드백: 좌상단 작은 배지 → 밑에 치킨 쪽에 큼직하게)
- 좌하단 여백은 1600×883 기준 (40, 666), 배지 395×144. 카톡 2:1 크롭(위아래 ~41px)에도
  잘리지 않도록 아래 여백을 73px 둔다.
- 배지는 tools/og_badge.html 을 헤드리스 크로미움으로 투명 배경으로 찍어(3배 해상도) 줄여 붙인다.
- 원본 카드가 바뀌면 이 스크립트를 다시 돌린다. (여러 번 돌려도 배지가 겹치지 않는다 —
  작업 전 og-share.base.png 가 없으면 현재 카드를 원본으로 복사해 둔다.
  og-share.base.png 는 .gitignore 에 있어 저장소에는 없다. 새로 받은 저장소에서 처음 돌릴 때는
  `git show aa12ad5:assets/images/og-share.png > assets/images/og-share.base.png` 로
  배지 없는 원본(v2.0.0 카드)을 먼저 만들어 둔다.)
"""
import http.server, socketserver, threading, functools, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARD = os.path.join(ROOT, "assets/images/og-share.png")
BASE = os.path.join(ROOT, "assets/images/og-share.base.png")
JPG = os.path.join(ROOT, "assets/images/og-share.jpg")
POS = (40, 666)         # 치킨 쪽 좌하단 (카드 1600×883 기준)
SCALE = 3               # 배지 렌더 배율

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


def main():
    from PIL import Image
    if not os.path.exists(BASE):
        Image.open(CARD).save(BASE)
        print("원본 카드 백업:", BASE)

    httpd = serve()
    port = httpd.server_address[1]
    from playwright.sync_api import sync_playwright
    shot = "/tmp/og_badge.png"
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 620, "height": 220}, device_scale_factor=SCALE)
        page.goto("http://127.0.0.1:%d/tools/og_badge.html" % port, wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(350)
        el = page.query_selector(".b")
        el.screenshot(path=shot, omit_background=True)
        b.close()
    httpd.shutdown()

    badge = Image.open(shot).convert("RGBA")
    # 3배로 찍은 배지를 원래 크기로 줄여 선명하게
    w, h = badge.width // SCALE, badge.height // SCALE
    badge = badge.resize((w, h), Image.LANCZOS)

    card = Image.open(BASE).convert("RGBA")
    x, y = POS
    layer = Image.new("RGBA", card.size, (0, 0, 0, 0))
    layer.paste(badge, (x, y))
    out = Image.alpha_composite(card, layer)

    out.convert("RGB").save(CARD, optimize=True)
    out.convert("RGB").save(JPG, quality=92, optimize=True)
    print("배지 %dx%d @ (%d,%d) · 카드 %dx%d 저장" % (w, h, x, y, card.width, card.height))
    print(" →", CARD)
    print(" →", JPG)


if __name__ == "__main__":
    sys.exit(main())
