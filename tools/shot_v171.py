#!/usr/bin/env python3
"""v1.7.1 검수용 스크린샷 (390×844 DPR2): 홈 / 상세 상단 / 원본영상 / 하단 큰버튼
   python3 tools/shot_v171.py [outdir]"""
import http.server, socketserver, threading, functools, os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else "shots_v171"
os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d): os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")

def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s

def main():
    srv = serve(); port = srv.server_address[1]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        base = f"http://127.0.0.1:{port}/"

        pg.goto(base + "#/", wait_until="load"); pg.wait_for_timeout(1200)
        pg.screenshot(path=os.path.join(ROOT, OUT, "1_home.png"))
        pg.screenshot(path=os.path.join(ROOT, OUT, "1_home_full.png"), full_page=True)

        pg.goto(base + "#r/jeyuk", wait_until="load"); pg.wait_for_timeout(1000)
        pg.screenshot(path=os.path.join(ROOT, OUT, "2_detail_top.png"))
        info = pg.evaluate("""() => {
          const q = s => { const e=document.querySelector(s); if(!e) return null;
            const r=e.getBoundingClientRect(); return {top:Math.round(r.top), h:Math.round(r.height), bottom:Math.round(r.bottom)}; };
          return {split:q('.dsplit'), dacts:q('.dacts'), steps:q('.dsec--steps'),
                  firstStep:q('.steps2 .st'), videos:q('#secVideos'), big:q('.bigacts'),
                  ingItems:document.querySelectorAll('.ingcol .ingc').length,
                  vcards:document.querySelectorAll('.vch__card').length,
                  doc:document.documentElement.scrollHeight};
        }""")
        print(json.dumps(info, ensure_ascii=False))
        pg.evaluate("""() => { const e=document.getElementById('secVideos');
            window.scrollTo({top: e.getBoundingClientRect().top+scrollY-60}); }""")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(ROOT, OUT, "3_videos.png"))
        pg.evaluate("""() => { const e=document.querySelector('.bigacts');
            window.scrollTo({top: e.getBoundingClientRect().top+scrollY-420}); }""")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(ROOT, OUT, "4_bottom.png"))
        # 김치찌개 (참고 영상 있는 4개)
        pg.goto(base + "#r/kimchi-jjigae", wait_until="load"); pg.wait_for_timeout(900)
        pg.evaluate("""() => { const e=document.getElementById('secVideos');
            window.scrollTo({top: e.getBoundingClientRect().top+scrollY-60}); }""")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(ROOT, OUT, "5_videos_kimchi.png"))
        print("errors:", errs[:6])
        b.close()
    srv.shutdown()

main()
