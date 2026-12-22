#!/usr/bin/env python3
"""v2.9.11 로컬·라이브 검수 — 홈 상황별 가로 테마 줄 3줄
사용: python3 tools/v2911_shot.py [local|live]
"""
import os, sys, json, http.server, socketserver, threading, functools
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = sys.argv[1] if len(sys.argv) > 1 else "local"
OUT = os.path.join(ROOT, "shots_v2911")
os.makedirs(OUT, exist_ok=True)

if MODE == "live":
    URL = "https://g898598-cyber.github.io/samdung-3hap/"
else:
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=os.path.join(ROOT, "www")))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    URL = "http://127.0.0.1:%d/" % srv.server_address[1]

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale="ko-KR", timezone_id="Asia/Seoul")
    pg = ctx.new_page()
    errs, fails = [], []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    pg.on("response", lambda r: fails.append("%s %s" % (r.status, r.url)) if r.status >= 400 else None)

    pg.goto(URL + "?v=2911-" + MODE + "&t=" + str(os.getpid()), wait_until="load", timeout=60000)
    pg.wait_for_timeout(2600)
    pg.evaluate("() => document.fonts.ready.then(() => true)")
    pg.wait_for_timeout(300)

    print("HOME", json.dumps(pg.evaluate("""() => {
      const q = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return {top:Math.round(r.top), bottom:Math.round(r.bottom), h:Math.round(r.height), w:Math.round(r.width), l:Math.round(r.left), r:Math.round(r.right)}; };
      const pcs = [...document.querySelectorAll('.pcat')];
      const rows = [...document.querySelectorAll('.x-theme')];
      return {
        pcatCount: pcs.length,
        pcatBorders: [...new Set(pcs.map(e => getComputedStyle(e).borderTopWidth))],
        pcatBorderColor: [...new Set(pcs.map(e => getComputedStyle(e).borderTopColor))],
        phe: q('.phe'), themes: q('.x-themes'), filterbar: q('.filterbar'), grid: q('.grid'),
        rvCard: q('.rv-card'), cal: q('.rv-cal'),
        themeRows: rows.map(e => ({key:e.dataset.theme, title:e.querySelector('.x-theme__t').innerText, more:e.querySelector('.x-theme__more').innerText, n:e.querySelectorAll('.x-tcard').length})),
        heads: [...document.querySelectorAll('.x-theme__head')].map(e => q('.x-theme__head') && (()=>{const r=e.getBoundingClientRect(); return {top:Math.round(r.top),bottom:Math.round(r.bottom),h:Math.round(r.height)};})()),
        firstCards: [...rows[0].querySelectorAll('.x-tcard')].slice(0,4).map(e => ({n: e.querySelector('.x-tcard__n').innerText, m: e.querySelector('.x-tcard__m').innerText})),
        firstCards2: [...rows[1].querySelectorAll('.x-tcard')].slice(0,4).map(e => ({n: e.querySelector('.x-tcard__n').innerText, m: e.querySelector('.x-tcard__m').innerText})),
        firstCards3: [...rows[2].querySelectorAll('.x-tcard')].slice(0,4).map(e => ({n: e.querySelector('.x-tcard__n').innerText, m: e.querySelector('.x-tcard__m').innerText})),
        cardW: q('.x-tcard'), imgW: q('.x-tcard__img'),
        imgFilter: (() => { const e = document.querySelector('.x-tcard__img img'); return e ? getComputedStyle(e).filter : null; })(),
        favBtn: (() => { const e = document.querySelector('.x-tcard__fav'); return e ? (e.tagName + ' act=' + e.dataset.act + ' id=' + e.dataset.id) : null; })(),
        moreBtn: (() => { const e = document.querySelector('.x-theme__more'); return e ? (e.tagName + ' act=' + e.dataset.act + ' theme=' + e.dataset.theme) : null; })(),
        clipped: [...document.querySelectorAll('.x-theme__t, .x-theme__more, .x-tcard__n, .x-tcard__m')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => ({cls:e.className, txt:e.innerText, sw:e.scrollWidth, cw:e.clientWidth})),
        badImg: [...document.querySelectorAll('.x-tcard__img img')].filter(i => !(i.complete && i.naturalWidth > 0)).length,
        imgN: document.querySelectorAll('.x-tcard__img img').length,
        bodyW: document.body.scrollWidth, docW: document.documentElement.clientWidth,
        bgmPressed: document.getElementById('bgmToggle').getAttribute('aria-pressed'),
        audioPaused: [...document.querySelectorAll('audio')].map(a => a.paused),
        ogImage: (document.querySelector('meta[property="og:image"]') || {}).content,
      };
    }"""), ensure_ascii=False))
    pg.screenshot(path=os.path.join(OUT, MODE + "-01-home-844.png"))

    # 3줄 전체가 보이는 길게 캡처 (시안과 같은 390×1142)
    pg.set_viewport_size({"width": 390, "height": 1142})
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(OUT, MODE + "-02-home-1142.png"))
    pg.set_viewport_size({"width": 390, "height": 844})
    pg.wait_for_timeout(300)

    # ── 가로 스크롤 ──
    print("RAIL SCROLL", json.dumps(pg.evaluate("""() => {
      const rail = document.querySelector('.x-theme__rail');
      const before = rail.scrollLeft;
      rail.scrollLeft = 240;
      const after = rail.scrollLeft;
      return {before, after, scrollW: rail.scrollWidth, clientW: rail.clientWidth, bodyW: document.body.scrollWidth};
    }""")))

    # ── 카드 클릭 → 상세 ──
    pg.locator(".x-theme[data-theme='fast'] .x-tcard__img").first.click()
    pg.wait_for_timeout(700)
    print("CARD CLICK", json.dumps(pg.evaluate("""() => ({
      hash: location.hash,
      isDetail: document.body.classList.contains('is-detail'),
      title: document.title,
      top: (document.querySelector('.detail, #view') || {}).innerText ? document.querySelector('#view').innerText.slice(0, 80) : null,
    })"""), ensure_ascii=False))
    pg.screenshot(path=os.path.join(OUT, MODE + "-03-detail.png"))
    pg.go_back()
    pg.wait_for_timeout(700)
    print("BACK TO HOME", json.dumps(pg.evaluate("""() => ({
      hash: location.hash, themes: !!document.querySelector('.x-themes'), phe: !!document.querySelector('.phe'), y: Math.round(scrollY),
    })""")))

    # ── 찜 하트 (테마 카드) ──
    print("FAV before", pg.evaluate("""() => { const b = document.querySelector('.x-theme[data-theme="fast"] .x-tcard__fav'); return {id: b.dataset.id, on: b.classList.contains('is-on'), pressed: b.getAttribute('aria-pressed')}; }"""))
    pg.locator(".x-theme[data-theme='fast'] .x-tcard__fav").first.click()
    pg.wait_for_timeout(400)
    print("FAV after", json.dumps(pg.evaluate("""() => { const b = document.querySelector('.x-theme[data-theme="fast"] .x-tcard__fav'); const st = JSON.parse(localStorage.getItem('s3hap.v1') || '{}'); return {id: b.dataset.id, on: b.classList.contains('is-on'), pressed: b.getAttribute('aria-pressed'), storeFav: st.fav || [], toast: (document.getElementById('toast')||{}).innerText, hash: location.hash, isDetail: document.body.classList.contains('is-detail')}; }"""), ensure_ascii=False))
    pg.screenshot(path=os.path.join(OUT, MODE + "-04-fav.png"))

    # ── 레시피 N개 › 클릭 → 테마 목록 ──
    pg.locator(".x-theme[data-theme='fast'] .x-theme__more").click()
    pg.wait_for_timeout(700)
    print("THEME LIST(fast)", json.dumps(pg.evaluate("""() => {
      const cards = [...document.querySelectorAll('#resultArea .grid .card')];
      return {
        hash: location.hash,
        title: (document.querySelector('.filterbar__title') || {}).innerText,
        chip: (document.querySelector('.chip--theme') || {}).innerText,
        gridN: cards.length,
        names: cards.slice(0,4).map(c => c.querySelector('.card__name').innerText),
        themesGone: !document.querySelector('.x-themes'), pheGone: !document.querySelector('.phe'),
        bodyW: document.body.scrollWidth, docW: document.documentElement.clientWidth,
      };
    }"""), ensure_ascii=False))
    pg.screenshot(path=os.path.join(OUT, MODE + "-05-theme-list.png"))

    # 테마 목록에서 뒤로가기 → 홈(테마 줄 그대로)
    pg.go_back()
    pg.wait_for_timeout(700)
    print("BACK FROM LIST", json.dumps(pg.evaluate("""() => ({hash: location.hash, themes: !!document.querySelector('.x-themes'), gridTitle: (document.querySelector('.filterbar__title')||{}).innerText, chip: !!document.querySelector('.chip--theme')})"""), ensure_ascii=False))

    # 다른 테마 (soup) 도 확인
    pg.evaluate("() => document.querySelector('.x-theme[data-theme=\"soup\"] .x-theme__more').scrollIntoView()")
    pg.wait_for_timeout(200)
    pg.locator(".x-theme[data-theme='soup'] .x-theme__more").click()
    pg.wait_for_timeout(700)
    print("THEME LIST(soup)", json.dumps(pg.evaluate("""() => ({
      title: (document.querySelector('.filterbar__title') || {}).innerText,
      gridN: document.querySelectorAll('#resultArea .grid .card').length,
      chip: (document.querySelector('.chip--theme') || {}).innerText,
    })"""), ensure_ascii=False))
    pg.screenshot(path=os.path.join(OUT, MODE + "-07-soup-list.png"))
    pg.locator(".chip--theme").click()
    pg.wait_for_timeout(700)
    print("THEME CLEAR", json.dumps(pg.evaluate("""() => ({hash: location.hash, themes: !!document.querySelector('.x-themes'), gridTitle: (document.querySelector('.filterbar__title')||{}).innerText})"""), ensure_ascii=False))

    # ── 검색 중에는 테마 줄이 접히는지 (기존처럼 .phe 도 접힘) ──
    pg.fill("#q", "김치")
    pg.wait_for_timeout(500)
    print("SEARCH", json.dumps(pg.evaluate("""() => ({themesDisplay: getComputedStyle(document.querySelector('.x-themes')).display, pheDisplay: getComputedStyle(document.querySelector('.phe')).display, title: (document.querySelector('.filterbar__title')||{}).innerText})"""), ensure_ascii=False))
    pg.fill("#q", "")
    pg.wait_for_timeout(500)

    # ── 새로고침 후 찜 유지 · 자동재생 0 ──
    pg.reload(wait_until="load")
    pg.wait_for_timeout(2200)
    print("RELOAD", json.dumps(pg.evaluate("""() => ({favOn: document.querySelector('.x-tcard__fav.is-on') ? document.querySelector('.x-tcard__fav.is-on').dataset.id : null, bgmPressed: document.getElementById('bgmToggle').getAttribute('aria-pressed'), audioPaused: [...document.querySelectorAll('audio')].map(a=>a.paused), themes: document.querySelectorAll('.x-theme').length})"""), ensure_ascii=False))

    print("ERRS", json.dumps(errs[:8], ensure_ascii=False))
    print("FAILS", json.dumps(fails[:8], ensure_ascii=False))
    b.close()
