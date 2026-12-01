"""v2.7.1 라이브 검수 — 실제 GitHub Pages(390×844) 화면 캡처 + 뒤로가기 전수 확인.
   결과: /workspace/documents/play-store-release/review_v2.7.1/
"""
import os, json, time, sys
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
os.environ["LD_LIBRARY_PATH"] = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", "")

OUT = "/workspace/documents/play-store-release/review_v2.7.1"
os.makedirs(OUT, exist_ok=True)
BASE = "https://g898598-cyber.github.io/samdung-3hap/"

from playwright.sync_api import sync_playwright

errs, notes, shots, results = [], [], [], []


def check(name, ok, detail=""):
    results.append({"case": name, "ok": bool(ok), "detail": detail})


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
    pg.on("console", lambda m: errs.append("console: " + m.text[:160]) if m.type == "error" else None)

    def go(h, wait=1800):
        pg.goto(BASE + "index.html?x=%d#%s" % (int(time.time() * 1000), h), wait_until="load")
        pg.wait_for_timeout(wait)

    def shot(n):
        f = os.path.join(OUT, n + ".png")
        pg.screenshot(path=f)
        shots.append(f)

    def alive():
        return pg.evaluate("() => !!(document.getElementById('app') && document.getElementById('view'))")

    def vis(sel):
        return pg.evaluate("(s)=>{const e=document.querySelector(s); if(!e) return false; const st=getComputedStyle(e); const r=e.getBoundingClientRect(); return !e.hidden && st.display!=='none' && r.width>0 && r.height>0;}", sel)

    def hash_():
        return pg.evaluate("() => location.hash")

    # ── 01 홈 상단 ──────────────────────────────────────────
    go("home", 2200)
    ver = pg.evaluate("() => (window.APP_DATA && window.APP_DATA.meta) ? window.APP_DATA.meta.version : ''")
    sw = pg.evaluate("""async () => {
        const r = await fetch('sw.js', {cache:'no-store'}); const t = await r.text();
        const m = t.match(/s3hap-v[0-9.]+/); return m ? m[0] : '';
    }""")
    check("라이브 버전 v2.7.1 / SW s3hap-v2.7.1", ver == "2.7.1" and sw == "s3hap-v2.7.1", "ver=%s sw=%s" % (ver, sw))
    shot("01_home_top")
    cols = pg.evaluate("() => {const g=document.querySelector('#resultArea .grid'); return g? getComputedStyle(g).gridTemplateColumns : '';}")
    chips_gone = pg.evaluate("() => !document.querySelector('.x-chips') && !document.querySelector('.x-chrow')")
    check("홈: 채널 칩·채널별 줄 없음", chips_gone, "chips_gone=%s" % chips_gone)
    check("홈: 레시피 3열 그리드", cols.count("px") == 3, "cols=%s" % cols)
    over = pg.evaluate("""() => {
        const bad = [];
        document.querySelectorAll('.card__name').forEach(el => { if (el.scrollHeight > el.clientHeight + 1) bad.push(el.textContent.trim()); });
        const nx = document.documentElement.scrollWidth, vw = window.innerWidth;
        return {clipped: bad.slice(0, 5), nclip: bad.length, wide: nx > vw + 1};
    }""")
    check("홈: 글자 잘림 0 · 가로 넘침 0", over["nclip"] == 0 and not over["wide"], json.dumps(over, ensure_ascii=False))

    # ── 02 홈 3열 그리드 ─────────────────────────────────────
    pg.evaluate("()=>{const g=document.querySelector('#resultArea .grid'); if(g) window.scrollTo(0, g.getBoundingClientRect().top+window.scrollY-96);}")
    pg.wait_for_timeout(700)
    shot("02_home_grid_3col")

    # ── 03 방송채널 ─────────────────────────────────────────
    go("channels", 2000)
    vcards = pg.evaluate("() => document.querySelectorAll('.x-vcard').length")
    rails = pg.evaluate("() => document.querySelectorAll('.x-vrail').length")
    check("방송채널: 유튜브형 영상 카드", vcards > 20 and rails >= 3, "cards=%s rails=%s" % (vcards, rails))
    shot("03_channels")
    pg.evaluate("()=>window.scrollTo(0, 780)"); pg.wait_for_timeout(500)
    shot("04_channels_scroll")

    # ── 05 채널 한 곳 ───────────────────────────────────────
    go("ch/pyeon", 1900)
    check("채널 화면: 16:9 영상 그리드", pg.evaluate("() => document.querySelectorAll('.x-vgrid .x-vcard').length") >= 10,
          "n=%s" % pg.evaluate("() => document.querySelectorAll('.x-vgrid .x-vcard').length"))
    shot("05_channel_pyeon")

    # ── 06 채널 관리 ────────────────────────────────────────
    go("chlist", 1600)
    shot("06_chlist")

    # ── 07 홈에서 카드로 상세 들어가기 → 저장 모달 ────────────
    go("home", 2000)
    pg.click("a[href='#r/jeyuk']", timeout=8000); pg.wait_for_timeout(1600)
    check("홈 카드 → 레시피 상세", hash_() == "#r/jeyuk", "hash=%s" % hash_())
    shot("07_detail")
    pg.click("[data-act='x-dl']", timeout=8000); pg.wait_for_timeout(2200)
    check("레시피 저장 모달 열림", vis("#xDlSheet"), "")
    shot("08_download_modal")

    # ── 뒤로가기: 저장 모달만 닫히고 상세 유지 ────────────────
    pg.go_back(); pg.wait_for_timeout(900)
    check("뒤로가기 → 저장 모달만 닫힘(상세 유지)", (not vis("#xDlSheet")) and alive() and hash_() == "#r/jeyuk",
          "hash=%s" % hash_())
    shot("09_back_to_detail")
    pg.go_back(); pg.wait_for_timeout(1000)
    check("뒤로가기 → 홈", alive() and hash_() in ("#home", "", "#"), "hash=%s" % hash_())

    # ── 뒤로가기: 4버튼 화면들 ───────────────────────────────
    for name, href in [("공유하기", "#share"), ("방송채널", "#channels"), ("소통하기", "#talk"), ("AI 척척요리사", "#ai")]:
        go("home", 1600)
        pg.click("a[href='%s']" % href, timeout=8000); pg.wait_for_timeout(1200)
        op = hash_() == href
        pg.go_back(); pg.wait_for_timeout(900)
        check("%s → 뒤로: 홈" % name, op and alive() and hash_() in ("#home", "", "#"), "hash=%s" % hash_())

    # ── 뒤로가기: 챗봇 ──────────────────────────────────────
    go("home", 1600)
    pg.click("#xAiFab", force=True); pg.wait_for_timeout(700)
    op = vis("#xChatSheet")
    pg.go_back(); pg.wait_for_timeout(800)
    check("챗봇 → 뒤로: 채팅만 닫힘", op and (not vis("#xChatSheet")) and alive() and hash_() in ("#home", "", "#"),
          "hash=%s" % hash_())

    # ── 뒤로가기: 홈에서 한 번 = 종료 안내 ───────────────────
    go("home", 1600)
    pg.go_back(); pg.wait_for_timeout(700)
    tt = pg.evaluate("() => {const t=document.getElementById('toast'); return t? t.textContent : '';}")
    check("홈에서 뒤로: 종료 안내 + 앱 유지", alive() and "종료" in (tt or ""), "toast=%r" % tt)
    shot("10_home_root_back")

    b.close()

ok = sum(1 for r in results if r["ok"])
print(json.dumps({"passed": ok, "total": len(results), "results": results, "errors": errs[:10],
                  "shots": [os.path.basename(s) for s in shots], "notes": notes}, ensure_ascii=False, indent=1))
