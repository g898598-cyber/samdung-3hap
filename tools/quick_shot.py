#!/usr/bin/env python3
"""빠른 검수용: 로컬 서버 + 390x844 DPR2 스크린샷
   python3 tools/quick_shot.py '#r/jeyuk' out.png [full]
   python3 tools/quick_shot.py '#r/jeyuk' out.png --scrollto=steps
"""
import http.server, socketserver, threading, functools, os, sys, json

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


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    route = args[0] if args else "/"
    out = args[1] if len(args) > 1 else "shot.png"
    full = "--full" in flags
    store = "--store" in flags
    tap = None
    for f in flags:
        if f.startswith("--tap="):
            tap = f.split("=", 1)[1]
        if f.startswith("--set="):
            # --set="favs:k1,k2" or "serv:2"
            pass
    httpd = serve()
    port = httpd.server_address[1]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        page = ctx.new_page()
        msgs = []
        page.on("console", lambda m: msgs.append(m.type + ": " + m.text) if m.type == "error" else None)
        page.goto(f"http://127.0.0.1:{port}/#{route.lstrip('#')}", wait_until="load")
        page.wait_for_timeout(900)
        page.evaluate("() => { const e=document.querySelector('.detail'); return e? e.scrollHeight: 0 }")
        info = page.evaluate("""() => {
            const d = document.querySelector('.detail');
            const q = s => { const e = document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return {t:Math.round(r.top+scrollY), h:Math.round(r.height)}; };
            return {doc: document.documentElement.scrollHeight, detail: d?d.scrollHeight:null,
                    ing: q('.dsec'), steps: q('.dsec--steps'), more: q('.dmore'),
                    ingCount: document.querySelectorAll('.ingc').length};
        }""")
        print(json.dumps(info, ensure_ascii=False))
        if tap:
            page.click(tap)
            page.wait_for_timeout(500)
        path = os.path.join(ROOT, out)
        page.screenshot(path=path, full_page=full)
        print("saved", path, "errors:", msgs[:5])
        b.close()
    httpd.shutdown()


if __name__ == "__main__":
    main()
