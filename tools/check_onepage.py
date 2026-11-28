#!/usr/bin/env python3
"""v1.2 검수 — 390x844에서 상세 화면이 스크롤 없이 한 화면에 들어오는지 확인.

  python3 tools/check_onepage.py [--dir www]
  · 콘솔 오류/깨진 이미지 수집, 상세 화면 scrollHeight 측정, 스크린샷 저장
"""
import http.server, socketserver, threading, functools, os, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = sys.argv[sys.argv.index("--dir") + 1] if "--dir" in sys.argv else os.path.join(ROOT, "www")
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=TARGET)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    httpd = serve()
    port = httpd.server_address[1]
    from playwright.sync_api import sync_playwright
    errors, bad_img, out = [], [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        page = ctx.new_page()
        page.on("console", lambda m: errors.append(m.type + ": " + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        page.goto("http://127.0.0.1:%d/index.html" % port, wait_until="networkidle")
        page.wait_for_timeout(1200)

        def measure(name, sel="#view"):
            h = page.evaluate("() => ({sh: document.documentElement.scrollHeight, vh: innerHeight, y: scrollY})")
            imgs = page.evaluate("() => Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0).map(i => i.src)")
            bad_img.extend(imgs)
            out.append((name, h["sh"], h["vh"], h["sh"] <= h["vh"]))
            page.screenshot(path=os.path.join(ROOT, "check_%s.png" % name))
            return h

        def go(hashv, wait=900):
            page.evaluate("(h) => { location.hash = h; }", hashv)
            page.wait_for_timeout(wait)

        # 1) 홈
        measure("home")
        # 2) 100선 상세 (제육볶음 · 6단계 13재료)
        go("#r/jeyuk")
        measure("detail_jeyuk")
        # 3) 100선 상세 (단계 많은 요리)
        go("#r/kimchi-jjigae")
        measure("detail_kimchi")
        # 4) 아코디언 열었을 때 (원본영상 / 3합 비법)
        page.evaluate("() => { const d = document.querySelectorAll('.dchip'); if (d[1]) d[1].open = true; }")
        page.wait_for_timeout(400)
        measure("detail_tips_open")
        page.evaluate("() => { document.querySelectorAll('.dchip').forEach(d => d.open = false); }")
        # 5) 공개 레시피 상세 (한국어 번역 확인) — 데이터 로드 대기
        page.wait_for_timeout(800)
        ids = page.evaluate("() => (window.PUB_DBG || []).slice(0,0)")
        for tid in ["tm-53373", "fs-3095", "tm-52952"]:
            go("#p/" + tid, 1100)
            measure("pub_" + tid)
        # 6) 요리 종류 / 검색
        go("#types"); measure("types")
        go("#home"); page.fill("#q", "파스타"); page.wait_for_timeout(900); measure("search")

        b.close()
    print("콘솔 오류:", len(errors))
    for e in errors[:12]:
        print("  ", e)
    print("깨진 이미지:", len(bad_img))
    for i in bad_img[:6]:
        print("  ", i)
    print("\n이름 · scrollHeight / viewport · 한 화면?")
    for n, sh, vh, ok in out:
        print("  %-18s %5d / %d  %s" % (n, sh, vh, "OK" if ok else "스크롤 필요"))


if __name__ == "__main__":
    main()
