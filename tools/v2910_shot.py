#!/usr/bin/env python3
"""v2.9.10 로컬·라이브 검수 — 홈 A안(한 줄 후기) + 레시피 상세 메모·후기 + 한 달 식단표 상단 고정 배지
사용: python3 tools/v2910_shot.py [local|live]
"""
import os, sys, http.server, socketserver, threading, functools
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = sys.argv[1] if len(sys.argv) > 1 else "local"
OUT = os.path.join(ROOT, "shots_v2910")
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
    srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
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

    pg.goto(URL + "?v=2910-" + MODE + "&t=" + str(os.getpid()), wait_until="load", timeout=60000)
    pg.wait_for_timeout(2500)
    pg.evaluate("() => document.fonts.ready.then(() => true)")
    pg.wait_for_timeout(300)

    print("HOME", pg.evaluate("""() => {
      const q = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return {top:Math.round(r.top), bottom:Math.round(r.bottom), h:Math.round(r.height), w:Math.round(r.width)}; };
      const pcs = [...document.querySelectorAll('.pcat')];
      return {
        pcatCount: pcs.length,
        pcatBorders: [...new Set(pcs.map(e => getComputedStyle(e).borderTopWidth))],
        pcatBorderColor: [...new Set(pcs.map(e => getComputedStyle(e).borderTopColor))],
        pcatOnBg: (() => { const e = document.querySelector('.pcat.is-on'); return e ? getComputedStyle(e).backgroundColor + ' / ' + getComputedStyle(e).color : null; })(),
        pheTitle: (document.querySelector('.rv-head__t') || {}).innerText,
        rvCard: q('.rv-card'), cal: q('.rv-cal'),
        rvCardBorder: (() => { const e = document.querySelector('.rv-card'); return e ? getComputedStyle(e).borderTopWidth + ' ' + getComputedStyle(e).borderTopColor : null; })(),
        calBorder: (() => { const e = document.querySelector('.rv-cal'); return e ? getComputedStyle(e).borderTopWidth + ' ' + getComputedStyle(e).borderTopColor : null; })(),
        empty: (document.querySelector('.rv-empty') || {}).innerText,
        rvWrite: (document.querySelector('.rv-write') || {}).innerText,
        gridFirst: (document.querySelector('.grid .card__hook, .grid .card__t, .grid .card') || {}).innerText,
        imgFilter: (() => { const e = document.querySelector('.grid .card__img img'); return e ? getComputedStyle(e).filter : null; })(),
        bgmLabel: (document.getElementById('bgmLabel') || {}).innerText,
        bgmPressed: (document.getElementById('bgmToggle') || {}).getAttribute ? document.getElementById('bgmToggle').getAttribute('aria-pressed') : null,
        audioPaused: [...document.querySelectorAll('audio')].map(a => a.paused),
        hint: (document.querySelector('.phe__hint') || {}).innerText,
      };
    }"""))
    pg.screenshot(path=os.path.join(OUT, MODE + "-01-home-empty.png"))

    # ── 후기 작성 모달 ──
    pg.locator(".rv-write").click()
    pg.wait_for_timeout(400)
    print("MODAL open:", pg.evaluate("() => ({open: !!document.querySelector('#rvSheet:not([hidden])'), opts: document.querySelectorAll('#rvRecipe option').length})"))
    pg.select_option("#rvRecipe", "kimchi-jjigae")
    pg.fill("#rvText", "물 반 컵 줄이니 딱! 애들이 두 그릇 먹었어요")
    pg.screenshot(path=os.path.join(OUT, MODE + "-02-modal.png"))
    pg.locator(".rv-submit").click()
    pg.wait_for_timeout(700)
    print("AFTER SAVE", pg.evaluate("""() => ({
      modalOpen: !!document.querySelector('#rvSheet:not([hidden])'),
      items: [...document.querySelectorAll('.rv-list li')].map(e => e.innerText.replace(/\\n/g, ' | ')),
      empty: !!document.querySelector('.rv-empty'),
      ls: JSON.parse(localStorage.getItem('s3hap.reviews.v1') || '[]').length,
    })"""))
    pg.screenshot(path=os.path.join(OUT, MODE + "-03-home-after1.png"))

    # reload → persists
    pg.reload(wait_until="load")
    pg.wait_for_timeout(2200)
    print("RELOAD home items", pg.evaluate("() => [...document.querySelectorAll('.rv-list li')].map(e => e.innerText.replace(/\\n/g, ' | '))"))

    # ── 레시피 상세: 메모 + 인라인 후기 ──
    pg.goto(URL + "?v=2910d-" + MODE + "#r/kimchi-jjigae", wait_until="load", timeout=60000)
    pg.wait_for_timeout(2500)
    print("DETAIL block", pg.evaluate("""() => {
      const m = document.querySelector('.memo-card');
      const r = m ? m.getBoundingClientRect() : null;
      const ta = document.querySelector('#rvMemo');
      return { has: !!m, text: m ? m.innerText.slice(0, 200).replace(/\\n/g, ' | ') : '',
        feed: [...document.querySelectorAll('.memo-feed__item')].map(e => e.innerText),
        ta: ta ? ta.value : null, saved: (document.getElementById('rvMemoSaved') || {}).innerText };
    }"""))
    pg.evaluate("() => { const m = document.querySelector('.memo-card'); if (m) m.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(300)
    pg.fill("#rvMemo", "간장 반 스푼 줄이니 딱! 다음엔 5분 덜 끓이기")
    pg.wait_for_timeout(300)
    print("MEMO saved:", pg.evaluate("() => ({txt: document.getElementById('rvMemoSaved').innerText, ls: JSON.parse(localStorage.getItem('s3hap.memos.v1') || '{}')})"))
    pg.fill("#rvOne", "애들이 두 그릇 먹었어요 👍")
    pg.locator('[data-act="rv-send"]').click()
    pg.wait_for_timeout(700)
    print("INLINE review", pg.evaluate("() => ({feed: [...document.querySelectorAll('.memo-feed__item')].map(e => e.innerText), memo: (document.getElementById('rvMemo') || {}).value, count: JSON.parse(localStorage.getItem('s3hap.reviews.v1') || '[]').length})"))
    pg.evaluate("() => { const m = document.querySelector('.memo-card'); if (m) m.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT, MODE + "-04-detail-memo.png"))

    # home again (review + inline reflected)
    pg.goto(URL + "?v=2910h-" + MODE + "#home", wait_until="load", timeout=60000)
    pg.wait_for_timeout(2200)
    print("HOME 2 items", pg.evaluate("() => [...document.querySelectorAll('.rv-list li')].map(e => e.innerText.replace(/\\n/g, ' | '))"))
    pg.screenshot(path=os.path.join(OUT, MODE + "-05-home-2reviews.png"))

    # ── 한 달 식단표 배지 ──
    pg.locator(".rv-cal").click()
    pg.wait_for_timeout(700)
    print("CAL", pg.evaluate("""() => {
      const b = document.querySelector('.x-cal__badge');
      const wk = document.querySelector('.x-cal__wk');
      const br = b ? b.getBoundingClientRect() : null, wr = wk ? wk.getBoundingClientRect() : null;
      const grid = document.querySelector('.x-cal__grid');
      return { badge: b ? b.innerText : null, posAbove: br && wr ? br.bottom <= wr.top + 1 : null,
        badgeH: br ? Math.round(br.height) : null,
        hint: (document.querySelector('.x-cal__hint') || {}).innerText || null,
        oldHintGone: document.body.innerText.indexOf('요리 이름을 누르면') === -1,
        cells: document.querySelectorAll('.x-cal__c:not(.is-empty)').length,
        gridRows: grid ? getComputedStyle(grid).gridTemplateRows.split(' ').length : 0,
        clipped: [...document.querySelectorAll('.x-cal__c')].filter(c => c.scrollHeight > c.clientHeight + 2).length,
        today: (document.querySelector('.x-cal__c.is-today') || {}).innerText,
      };
    }"""))
    pg.screenshot(path=os.path.join(OUT, MODE + "-06-calendar-badge.png"))
    # 1월·7월에도 배지 고정
    pg.locator('[data-act="x-cal-next"]').click()
    pg.wait_for_timeout(350)
    print("CAL next", pg.evaluate("() => ({title: document.getElementById('xCalTitle').innerText, badge: (document.querySelector('.x-cal__badge') || {}).innerText, hint: (document.querySelector('.x-cal__hint') || {}).innerText})"))
    pg.locator('[data-act="x-cal-next"]').click()
    pg.wait_for_timeout(350)
    pg.screenshot(path=os.path.join(OUT, MODE + "-07-calendar-feb.png"))
    print("CAL feb", pg.evaluate("() => ({title: document.getElementById('xCalTitle').innerText, badge: (document.querySelector('.x-cal__badge') || {}).innerText, clipped: [...document.querySelectorAll('.x-cal__c')].filter(c => c.scrollHeight > c.clientHeight + 2).length})"))

    # 공개 레시피 상세에도 메모·후기 2칸이 붙는지
    pg.goto(URL + "?v=2910p-" + MODE + "#p/fs-3095", wait_until="load", timeout=60000)
    pg.wait_for_timeout(2500)
    print("PUB DETAIL", pg.evaluate("() => ({has: !!document.querySelector('.memo-card'), name: (document.querySelector('.memo-recipe b') || {}).innerText, feed: (document.querySelector('.memo-feed__none') || {}).innerText})"))
    pg.evaluate("() => { document.querySelectorAll('.dmemo, .memo-card').forEach(e => e.scrollIntoView && 0); const m = document.querySelector('.memo-card'); if (m) m.scrollIntoView({block: 'center'}); }")
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, MODE + "-08-pub-detail-memo.png"))

    print("errors", errs[:5])
    print("fails", [f for f in fails if "favicon" not in f][:5])
    b.close()
