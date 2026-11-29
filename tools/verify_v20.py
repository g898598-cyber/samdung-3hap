#!/usr/bin/env python3
"""v2.0.0 검수: 390·360 라이브/로컬 화면 + 뒤로가기 다단계 테스트
   python3 tools/verify_v20.py [--live]
"""
import http.server, socketserver, threading, functools, os, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

OUT = os.path.join(ROOT, "shots_v20")
os.makedirs(OUT, exist_ok=True)
LIVE = "https://g898598-cyber.github.io/samdung-3hap/"


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def run(base, width, tag, steps):
    from playwright.sync_api import sync_playwright
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": width, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        page = ctx.new_page()
        page.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        page.goto(base, wait_until="load")
        page.wait_for_timeout(1100)

        def shot(name, full=False):
            path = os.path.join(OUT, "%s_%d_%s.png" % (tag, width, name))
            page.screenshot(path=path, full_page=full)
            print("  shot", os.path.basename(path))

        def click(sel):
            page.click(sel)
            page.wait_for_timeout(420)

        if "home" in steps:
            shot("home")
        if "tips" in steps:
            click('[data-act="cat"][data-cat="꿀팁"]')
            page.wait_for_timeout(300)
            shot("tips")
            page.evaluate("() => { const r=document.querySelector('.cn__rail'); if(r) r.scrollLeft = r.querySelector('.cn__card').offsetWidth*1.1; }")
            page.wait_for_timeout(400)
            shot("tips2")
        if "party" in steps:
            click('[data-act="cat"][data-cat="파티"]')
            page.wait_for_timeout(250)
            shot("party")
            click('[data-act="party"][data-party="크리스마스"]')
            page.wait_for_timeout(300)
            shot("party_xmas")
            page.evaluate("() => window.scrollTo(0, 1500)")
            page.wait_for_timeout(500)
            shot("party_xmas2")
        if "detail" in steps:
            click('[data-act="cat"][data-cat="파티"]')
            page.wait_for_timeout(250)
            click('[data-act="party"][data-party="크리스마스"]')
            page.wait_for_timeout(300)
            # 첫 카드 열기
            page.click('.grid .card__img')
            page.wait_for_timeout(900)
            shot("detail")
            info = page.evaluate("""() => {
              const h = document.querySelector('[data-hero]');
              const i = h ? h.querySelector('iframe') : null;
              const p = h ? h.querySelector('.hmedia__play') : null;
              return { hash: location.hash, heroKind: h ? h.getAttribute('data-kind') : null,
                       hasFrame: !!i, frameSrc: i ? i.src.slice(0, 60) : null,
                       hasPlay: !!p, title: document.querySelector('.detail h1') ? document.querySelector('.detail h1').textContent : null };
            }""")
            print("  detail:", json.dumps(info, ensure_ascii=False))
            # 뒤로가기 3단계: 상세 → 크리스마스 → 파티 → 홈
            back_state = []
            for k in range(3):
                page.evaluate("history.back()")
                page.wait_for_timeout(600)
                back_state.append(page.evaluate("""() => {
                  const t = document.querySelector('.filterbar__title');
                  return { hash: location.hash, title: t ? t.textContent.trim() : null,
                           chips: document.querySelectorAll('.pchip.is-on').length,
                           isDetail: !!document.querySelector('.detail'),
                           cat: Array.from(document.querySelectorAll('.cat.is-on')).map(e=>e.textContent.trim()) };
                }"""))
                shot("back%d" % (k + 1))
            print("  back:", json.dumps(back_state, ensure_ascii=False))
        if "igdetail" in steps:
            page.goto("about:blank")
            page.goto(base + "#r/cream-wreath-dip", wait_until="load")
            page.wait_for_timeout(900)
            shot("igdetail")
            page.click('.hmedia__play')
            page.wait_for_timeout(1400)
            shot("igshort")
            fr = page.evaluate("() => { const f=document.querySelector('#shortFrame'); return f? f.src : null }")
            print("  ig frame:", fr)
        if "ytdetail" in steps:
            page.goto("about:blank")
            page.goto(base + "#r/jeyuk", wait_until="load")
            page.wait_for_timeout(1600)
            shot("ytdetail")
            info = page.evaluate("""() => { const h=document.querySelector('[data-hero]'); const i=h?h.querySelector('iframe'):null; return {frame: !!i, src: i? i.src.slice(0,80):null}; }""")
            print("  yt hero:", json.dumps(info, ensure_ascii=False))
        b.close()
    print("  console errors:", errs[:6] if errs else "none")
    return errs


def main():
    live = "--live" in sys.argv
    if live:
        base = LIVE
    else:
        httpd = serve()
        base = "http://127.0.0.1:%d/" % httpd.server_address[1]
    w = 390
    print("[%d] %s" % (w, base))
    run(base, w, "v20", ["home", "tips", "party", "detail", "igdetail", "ytdetail"])
    print("[360]")
    run(base, 360, "v20", ["tips", "party_xmas"])
    if not live:
        httpd.shutdown()


if __name__ == "__main__":
    main()
