#!/usr/bin/env python3
"""v1.5 검수용 스크린샷: 390x844, DPR2 (로컬 http 서버)"""
import http.server, socketserver, threading, functools, os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd

SHOTS = [
  ("#p/fs-981", "v15_pub_chicken.png", True, [], None),
  ("#p/fs-981", "v15_pub_chicken_ing.png", False, [], ".dsec"),

  # (route, out, full, taps, scroll_to)
  ("#r/dubu-jorim", "v15_dubu_4.png", True, ['[data-act="serv"][data-d="1"]']*2, None),
  ("#r/kimchi-jjigae", "v15_kimchi_2.png", True, [], ".dsec--steps"),
  ("#r/kimchi-jjigae", "v15_kimchi_4.png", True, ['[data-act="serv"][data-d="1"]']*2, ".dsec--steps"),
  ("#r/jeyuk", "v15_jeyuk_2.png", True, [], ".dsec--steps"),
  ("#types", "v15_types.png", False, [], None),
  ("#home", "v15_cat_meat.png", False, ['[data-cat="고기"]'], None),
  ("#home", "v15_search_chicken.png", False, ['[data-act="chicken"]'], None),
  ("#r/jeyuk", "v15_shop_after.png", False, ['[data-act="add-shop"]'], None),
]

def main():
    httpd = serve(); port = httpd.server_address[1]
    from playwright.sync_api import sync_playwright
    only = sys.argv[1] if len(sys.argv) > 1 else None
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        page = ctx.new_page()
        errs = []
        page.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        for route, out, full, taps, scroll in SHOTS:
            if only and only not in out: continue
            page.goto(f"http://127.0.0.1:{port}/#{route.lstrip('#')}", wait_until="load")
            page.wait_for_timeout(1100)
            for t in taps:
                page.click(t); page.wait_for_timeout(220)
            if scroll:
                page.evaluate("(sel)=>{const e=document.querySelector(sel); if(e) window.scrollTo(0, e.getBoundingClientRect().top+scrollY-40);}", scroll)
                page.wait_for_timeout(250)
            y = page.evaluate("()=>window.scrollY")
            path = os.path.join(ROOT, out)
            page.screenshot(path=path, full_page=full)
            print("saved", out, "scrollY", y, "errors", errs[:3])
        b.close()
    httpd.shutdown()

if __name__ == "__main__":
    main()
