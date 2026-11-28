#!/usr/bin/env python3
"""카카오톡·SNS 공유 미리보기 카드(1200×630)를 다시 만든다.

  python3 tools/make_og_share.py                      # → assets/images/og-share.png
  python3 tools/make_og_share.py downloads/og-share-v180.png   # 원하는 경로로도 저장

- 카드 디자인은 tools/og_share.html (이모지 없이 Pretendard·접시 치킨 사진·세쌍둥이 상체)
- 레시피 개수는 data/recipes.json + data/public_recipes.json 에서 자동 계산해
  `3합 레시피 2,024+` 의 숫자를 채운다.
- 같이 저장한 경로 옆에 `-320.png`(카톡 실제 축소 크기 320px) 시뮬레이션도 만든다.
- og:image 주소 뒤의 `?v=` 는 index.html 에서 직접 올린다(카카오 캐시 무효화).
"""
import http.server, socketserver, threading, functools, os, json, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = os.path.join(ROOT, "assets/images/og-share.png")
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")


def recipe_count():
    total = 0
    for name in ("data/recipes.json", "data/public_recipes.json"):
        p = os.path.join(ROOT, name)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            total += len(d if isinstance(d, list) else d.get("recipes", d.get("items", [])))
    return total


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    n = recipe_count()
    httpd = serve()
    port = httpd.server_address[1]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        page.goto("http://127.0.0.1:%d/tools/og_share.html?count=%d" % (port, n), wait_until="networkidle")
        page.wait_for_timeout(700)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)
        page.screenshot(path=OUT)
        b.close()
    httpd.shutdown()
    # 다른 경로로 저장했으면 카톡 실제 축소 크기(320px) 시뮬레이션도 같이 (글씨 확인용)
    if OUT != DEFAULT:
        from PIL import Image
        im = Image.open(OUT).convert("RGB")
        im.resize((320, 168), Image.LANCZOS).save(os.path.splitext(OUT)[0] + "-320.png")
    print("og-share.png 저장 · 레시피 %s가지 · %s" % (format(n, ","), OUT))


if __name__ == "__main__":
    sys.exit(main())
