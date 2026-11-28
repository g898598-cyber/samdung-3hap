#!/usr/bin/env python3
"""삼둥이의3합 v1.1 · 브라우저 검수 + 스크린샷 (390x844, DPR 2)
   python3 tools/screenshot.py
   - 로컬 HTTP 서버를 같은 프로세스 안에서 띄워 실제 서비스 환경(fetch, SW)으로 확인
   - 100선 + 공개 아카이브 + 세계요리 + 없는 요리 영상카드 + 요리건강tv 까지 확인
"""
import http.server, socketserver, threading, functools, os, sys, json, time, re
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BROWSERS = "/workspace/.cache/ms-playwright"

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", BROWSERS)
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")


TARGET = sys.argv[sys.argv.index("--dir") + 1] if "--dir" in sys.argv else ROOT


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=TARGET)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd


def main():
    httpd = serve()
    port = httpd.server_address[1]
    from playwright.sync_api import sync_playwright

    errors, failed = [], []
    results = []
    shots = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(
            viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True,
            has_touch=True, locale="ko-KR",
            user_agent="Mozilla/5.0 (Linux; Android 14; SM-S911N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36",
        )
        page = ctx.new_page()

        def tap(sel, wait=250):
            loc = page.locator(sel).first
            loc.scroll_into_view_if_needed(timeout=6000)
            page.wait_for_timeout(60)
            loc.click(force=True, timeout=6000)
            page.wait_for_timeout(wait)

        def shot(name, wait=350):
            page.wait_for_timeout(wait)
            path = os.path.join(ROOT, name)
            page.screenshot(path=path)
            shots.append(name)

        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        page.on("requestfailed", lambda r: failed.append(r.url) if "127.0.0.1" in r.url else None)

        page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")
        page.wait_for_timeout(700)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)

        # ── 홈(100선) ──
        n_cards = page.locator(".card").count()
        results.append(("홈 카드 수 = 100", n_cards, n_cards == 100))
        brand = page.locator(".brand__word").inner_text()
        results.append(("로고", brand, "3합" in brand))
        n_cats = page.locator(".cat").count()
        results.append(("카테고리 타일 6개", n_cats, n_cats == 6))
        first_names = page.evaluate("Array.from(document.querySelectorAll('.card__name')).slice(0,3).map(e=>e.textContent)")
        results.append(("한식 대표 요리 먼저", first_names, first_names[0] == "제육볶음"))

        # 공개 아카이브 로드 대기
        page.wait_for_selector(".prow", timeout=15000)
        n_rows = page.locator(".prow").count()
        results.append(("공개 아카이브 첫 페이지", n_rows, n_rows == 24))
        pub_meta = page.evaluate("""() => fetch('data/public_recipes.json').then(r=>r.json()).then(d=>[d.meta.count, d.meta.byCountry['한식']])""")
        results.append(("공개 데이터 건수", pub_meta, pub_meta[0] > 1500))

        # 글씨 크기
        before = page.evaluate("getComputedStyle(document.documentElement).fontSize")
        tap("#scaleToggle", 300)
        after = page.evaluate("getComputedStyle(document.documentElement).fontSize")
        results.append(("글씨 크기 토글", f"{before} -> {after}", before != after))
        tap("#scaleToggle", 300)

        page.evaluate("window.scrollTo(0,0)")
        shot("preview_home.png")
        page.evaluate("window.scrollTo(0, 980)")
        shot("preview_home_scroll.png")

        # 더 보기
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(300)
        page.evaluate("document.querySelector('[data-act=\"more\"]').click()")
        page.wait_for_timeout(700)
        n_rows2 = page.locator(".prow").count()
        results.append(("공개 레시피 더 보기", f"{n_rows} -> {n_rows2}", n_rows2 > n_rows))

        # 세계요리(작게)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(300)
        wchips = page.locator(".wchip").count()
        results.append(("세계요리 보조칩 4개", wchips, wchips == 4))
        tap('[data-act="world"][data-world="중식"]', 700)
        n_cn = page.locator(".prow").count()
        cn_title = page.locator(".filterbar__title").inner_text()
        results.append(("중식 필터", f"{cn_title} / {n_cn}줄", "중식" in cn_title and n_cn > 0))
        shot("preview_world.png")
        tap('[data-act="world"][data-world=""]', 600)
        results.append(("한식으로 복귀", page.locator(".arch-head").count() > 0, page.locator(".arch-head").count() > 0))

        # 검색 (100선 + 공개)
        page.evaluate("window.scrollTo(0,0)")
        page.fill("#q", "양파")
        page.wait_for_timeout(600)
        n_search_cards = page.locator(".card").count()
        n_search_pub = page.locator(".prow").count()
        results.append(("'양파' 검색(100선)", n_search_cards, 0 < n_search_cards < n_cards))
        results.append(("'양파' 검색(공개)", n_search_pub, n_search_pub > 0))
        shot("preview_search.png")

        # 없는 요리 → 4인 원본영상 바로 보기
        page.fill("#q", "감바스")
        page.wait_for_timeout(700)
        has_card = page.locator(".watchcard").count() > 0
        rows = page.locator(".watchcard .video-row").count()
        href = page.evaluate("() => {const a=document.querySelector('.watchcard .video-row'); return a? a.href : ''}")
        tv_href = page.evaluate("() => {const a=[...document.querySelectorAll('.watchcard .video-row')].pop(); return a? a.href : ''}")
        results.append(("'감바스' 영상카드", f"{has_card} / {rows}줄", has_card and rows >= 4))
        results.append(("영상카드 링크", href[:58], href.startswith("https://www.youtube.com/")))
        results.append(("카드에 요리건강tv", unquote(tv_href)[:60], "요리건강tv" in unquote(tv_href)))
        shot("preview_watch.png")
        page.fill("#q", "")
        page.wait_for_timeout(500)

        # ── 100선 상세 ──
        page.evaluate("location.hash='#r/jeyuk'")
        page.wait_for_timeout(700)
        results.append(("상세 열림", page.evaluate("location.hash"), page.evaluate("location.hash") == "#r/jeyuk"))
        page.evaluate("window.scrollTo(0,0)")
        shot("preview_detail.png")
        page.evaluate("window.scrollTo(0, 700)")
        shot("preview_detail_ingredients.png")

        # 인분 조절기가 요리명 바로 옆(상단)에 있는지
        pos = page.evaluate("""() => {
            const h1 = document.querySelector('.detail__head h1');
            const pill = document.querySelector('.detail__head .servpill');
            if (!h1 || !pill) return null;
            const a = h1.getBoundingClientRect(), b = pill.getBoundingClientRect();
            return {dy: Math.abs((a.top + a.height/2) - (b.top + b.height/2)), right: b.right, name: h1.textContent};
        }""")
        results.append(("상단 인분 조절기(요리명 옆)", pos, bool(pos) and pos["dy"] < 24 and pos["right"] > 300))

        qty_before = page.locator(".ing-group--sauce .ing-row__qty").first.inner_text()
        page.evaluate("window.scrollTo(0, 820)")
        page.wait_for_timeout(250)
        y0 = page.evaluate("window.scrollY")
        page.evaluate("document.querySelector('[data-act=\"serv\"][data-d=\"1\"]').click()")
        page.wait_for_timeout(400)
        y1 = page.evaluate("window.scrollY")
        qty_after = page.locator(".ing-group--sauce .ing-row__qty").first.inner_text()
        serv = page.locator(".detail__head .servpill__val b").inner_text()
        results.append((f"인분 {serv} 양념 계산", f"{qty_before} -> {qty_after}", qty_before != qty_after))
        results.append(("인분 변경 시 스크롤 유지", f"{y0} -> {y1}", abs(y1 - y0) < 40))
        page.evaluate("document.querySelector('[data-act=\"serv\"][data-d=\"-1\"]').click()")
        page.wait_for_timeout(300)
        results.append(("2인분 복귀", page.locator(".detail__head .servpill__val b").inner_text(), page.locator(".detail__head .servpill__val b").inner_text() == "2"))

        # 1~6인분 수량 표기가 깔끔한지 (0.33개 · 66.67g 같은 소수 금지)
        texts, srv = [], 2
        for _ in range(4):
            page.evaluate("document.querySelector('.detail__head [data-act=\"serv\"][data-d=\"1\"]').click()")
            page.wait_for_timeout(160)
            texts += page.evaluate("Array.from(document.querySelectorAll('.ing-row__qty')).map(e=>e.textContent)")
        for _ in range(5):
            page.evaluate("document.querySelector('.detail__head [data-act=\"serv\"][data-d=\"-1\"]').click()")
            page.wait_for_timeout(160)
            texts += page.evaluate("Array.from(document.querySelectorAll('.ing-row__qty')).map(e=>e.textContent)")
        skanky = [t for t in texts if re.search(r"\d\.\d{2}", t) or re.search(r"(0\.33|0\.67|66\.67|33\.33|0\.83)", t)]
        results.append(("수량 표기 깔끔(1~6인분 %d개 값)" % len(texts), skanky[:6], len(skanky) == 0))
        sample = page.evaluate("Array.from(document.querySelectorAll('.ing-row__qty')).slice(0,6).map(e=>e.textContent)")
        results.append(("1인분 수량 예시", sample, True))
        page.evaluate("document.querySelector('.detail__head [data-act=\"serv\"][data-d=\"1\"]').click()")
        page.wait_for_timeout(200)

        sauce_color = page.evaluate("""() => {
            const el = document.querySelector('.ing-group--sauce .ing-row__qty');
            const cs = getComputedStyle(el); return cs.color + ' / ' + cs.fontWeight; }""")
        results.append(("양념 빨간 굵은 글씨", sauce_color, "217, 45, 32" in sauce_color and int(sauce_color.split("/")[1]) >= 700))

        n_videos = page.locator(".video-row").count()
        results.append(("원본영상 링크 4개", n_videos, n_videos >= 4))
        vid_hrefs = page.evaluate("Array.from(document.querySelectorAll('.video-row')).map(a=>a.href)")
        results.append(("유튜브 URL 형식", len(vid_hrefs), all(h.startswith("https://www.youtube.com/") for h in vid_hrefs)))

        tv_card = page.evaluate("() => {const a=[...document.querySelectorAll('.buy-row')].find(x=>x.textContent.indexOf('요리건강tv')>-1); return a? a.href : ''}")
        results.append(("요리건강tv 카드(config.tv.url)", unquote(tv_card)[:60], "요리건강tv" in unquote(tv_card)))

        # 타이머
        tap('[data-act="timer"]', 1300)
        t1 = page.locator("#timerTitle").inner_text()
        page.wait_for_timeout(1500)
        t2 = page.locator("#timerTitle").inner_text()
        results.append(("타이머 카운트다운", f"{t1} -> {t2}", t1 != t2 and ":" in t2))
        tap("#timerClose", 250)

        tap('[data-act="tip"][data-p="okjubu"]', 400)
        results.append(("옥주부 팁 탭", page.locator(".tipbox__who").inner_text(), "옥주부" in page.locator(".tipbox__who").inner_text()))
        tap('[data-act="tip"][data-p="chuchu"]', 350)

        tap('[data-act="add-shop"]', 2600)
        shop_n = page.evaluate("JSON.parse(localStorage.getItem('s3hap.v1')||'{}').shop?.length || 0")
        results.append(("장보기 담기", shop_n, shop_n > 10))

        page.evaluate("window.scrollTo(0, 1180)")
        shot("preview_detail_steps.png")
        page.evaluate("window.scrollTo(0, 2400)")
        shot("preview_detail_video.png")

        # ── 공개 레시피 상세 ──
        page.evaluate("location.hash='#home'")
        page.wait_for_timeout(600)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(400)
        page.locator(".prow").first.click(force=True)
        page.wait_for_timeout(700)
        pub_hash = page.evaluate("location.hash")
        n_steps = page.locator(".detail--pub .step").count()
        src = page.evaluate("() => {const a=document.querySelector('.srcline a'); return a? a.href : ''}")
        results.append(("공개 레시피 상세", f"{pub_hash} / {n_steps}단계", pub_hash.startswith("#p/") and n_steps >= 2))
        results.append(("공개 레시피 출처 링크", src[:60], src.startswith("http")))
        page.evaluate("window.scrollTo(0,0)")
        shot("preview_public_detail.png")

        # ── 장보기 화면 ──
        page.evaluate("location.hash='#shop'")
        page.wait_for_timeout(600)
        results.append(("장보기 목록 렌더", page.locator(".shop-item").count(), page.locator(".shop-item").count() > 0))
        shot("preview_shopping.png")

        page.evaluate("location.hash='#types'")
        page.wait_for_timeout(500)
        results.append(("요리 종류 세계요리 줄", page.locator(".wrow").count(), page.locator(".wrow").count() == 4))
        shot("preview_types.png")
        page.evaluate("location.hash='#my'")
        page.wait_for_timeout(500)
        shot("preview_my.png")

        tap("#scaleToggle", 300)
        page.evaluate("location.hash='#home'")
        page.wait_for_timeout(600)
        shot("preview_large_text.png")
        tap("#scaleToggle", 300)

        # 모든 이미지 경로가 실제로 열리는지(지연 로딩 포함) 서버에 직접 확인
        import urllib.request as _u
        srcs = page.evaluate("Array.from(new Set(Array.from(document.images).map(i=>i.getAttribute('src'))))")
        broken = []
        for src in srcs:
            try:
                with _u.urlopen(f"http://127.0.0.1:{port}/{src}", timeout=10) as r:
                    if r.status != 200:
                        broken.append(src)
            except Exception:
                broken.append(src)
        results.append(("깨진 이미지(경로 %d개 전수 확인)" % len(srcs), broken[:5], len(broken) == 0))
        # 화면에 실제로 그려진 이미지도 확인
        broken_view = page.evaluate("""() => Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0).map(i => i.src)""")
        results.append(("화면 내 깨진 이미지", broken_view, len(broken_view) == 0))
        n_imgs = page.evaluate("document.images.length")
        results.append(("화면 이미지 수", n_imgs, n_imgs > 0))

        browser.close()
    httpd.shutdown()

    bad = [r for r in results if not r[2]]
    print("=== 검수 결과 (390x844) ===")
    for name, val, ok in results:
        print(("  OK  " if ok else "  !!  ") + name + " : " + str(val)[:110])
    print("\n콘솔 오류:", errors[:6] if errors else "없음")
    print("실패 요청:", failed[:6] if failed else "없음")
    print("실패 항목:", bad if bad else "없음")
    print("스크린샷:", ", ".join(shots))
    return 0 if not bad and not failed and not errors else 1


if __name__ == "__main__":
    sys.exit(main())
