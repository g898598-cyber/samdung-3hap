#!/usr/bin/env python3
"""v2.4.0 검수용 스크린샷 — 로컬 서버 + 헤드리스 크로미움.
   python3 tools/v240_shot.py 390 360        # 두 너비로 주요 화면을 찍는다
   화면: 홈(상단) / 꿀팁 그리드 / 비법소스 그리드 / 메인요리 그리드 / 요리 상세 / 큰 글씨 홈
"""
import http.server, os, socketserver, sys, threading, functools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
OUT = os.path.join(ROOT, "shots_v240")


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    widths = [int(a) for a in sys.argv[1:] if a.isdigit()] or [390]
    httpd = serve()
    port = httpd.server_address[1]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for W in widths:
            ctx = b.new_context(viewport={"width": W, "height": 844}, device_scale_factor=2,
                                is_mobile=True, has_touch=True, locale="ko-KR")
            page = ctx.new_page()
            errs = []
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.goto(f"http://127.0.0.1:{port}/index.html#home", wait_until="load")
            page.wait_for_timeout(1200)
            page.screenshot(path=f"{OUT}/{W}_home.png")

            for cat, name in [("꿀팁", "tips"), ("비법소스", "sauce"), ("메인요리", "main")]:
                page.click(f'[data-act="cat"][data-cat="{cat}"]')
                page.wait_for_timeout(700)
                page.evaluate("window.scrollTo(0, document.querySelector('#resultArea').getBoundingClientRect().top + scrollY - 120)")
                page.wait_for_timeout(400)
                page.screenshot(path=f"{OUT}/{W}_{name}.png")
                # 격자 전체가 보이게 한 장 더 (긴 화면)
                el = page.query_selector("#resultArea")
                if el:
                    el.screenshot(path=f"{OUT}/{W}_{name}_full.png")

            # 큰 글씨 모드
            page.select_option if False else None
            page.click('#scaleToggle')
            page.wait_for_timeout(500)
            page.click('[data-act="cat"][data-cat="전체"]')
            page.wait_for_timeout(600)
            page.evaluate("window.scrollTo(0,0)")
            page.screenshot(path=f"{OUT}/{W}_large_home.png")
            page.click('#scaleToggle')
            page.wait_for_timeout(300)

            # 꿀팁 카드 하나 눌러 시트 확인
            page.click('[data-act="cat"][data-cat="꿀팁"]')
            page.wait_for_timeout(600)
            page.click('[data-act="tipcard"][data-i="4"]')
            page.wait_for_timeout(500)
            page.screenshot(path=f"{OUT}/{W}_tip_sheet.png")
            page.keyboard.press("Escape")
            page.wait_for_timeout(300)

            # 요리 상세 (새로 넣은 메인요리)
            page.goto(f"http://127.0.0.1:{port}/index.html#r/dongpoyuk", wait_until="load")
            page.wait_for_timeout(1400)
            page.screenshot(path=f"{OUT}/{W}_detail_dongpoyuk.png")
            page.goto(f"http://127.0.0.1:{port}/index.html#r/magic-soy", wait_until="load")
            page.wait_for_timeout(1400)
            page.screenshot(path=f"{OUT}/{W}_detail_magicsoy.png")

            # 헤더 한 줄 검사
            info = page.evaluate("""() => {
              const h = document.querySelector('.appbar');
              const brand = document.querySelector('.brand').getBoundingClientRect();
              const acts = document.querySelector('.appbar__acts').getBoundingClientRect();
              const music = document.querySelector('#bgmToggle').getBoundingClientRect();
              const scale = document.querySelector('#scaleToggle').getBoundingClientRect();
              return {appbarScroll: h.scrollWidth, appbarClient: h.clientWidth,
                      brandRight: Math.round(brand.right), actsLeft: Math.round(acts.left),
                      actsRight: Math.round(acts.right), musicW: Math.round(music.width),
                      scaleW: Math.round(scale.width),
                      overflow: h.scrollWidth > h.clientWidth + 1,
                      wrapped: Math.abs(music.top - scale.top) > 2 || music.height > 44};
            }""")
            print(W, "header", info)
            print(W, "console errors:", errs[:5])
            ctx.close()
        b.close()


if __name__ == "__main__":
    main()
