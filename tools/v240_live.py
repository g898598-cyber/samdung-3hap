#!/usr/bin/env python3
"""v2.4.0 라이브(gh-pages) 검수 — 390·360 스크린샷 + 콘솔 오류·실패 요청·깨진 이미지 확인."""
import os, sys
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d):
    os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")
OUT = "/workspace/work/samdung-3hap-git/shots_v240"
BASE = "https://g898598-cyber.github.io/samdung-3hap/"

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch()
    for W in [390, 360]:
        ctx = b.new_context(viewport={"width": W, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        pg = ctx.new_page()
        errs, fails = [], []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("requestfailed", lambda r: fails.append(r.url))
        pg.goto(BASE + "?v=240#home", wait_until="load")
        pg.wait_for_timeout(2500)
        pg.screenshot(path=f"{OUT}/live{W}_home.png")

        for cat, name in [("꿀팁", "tips"), ("비법소스", "sauce"), ("메인요리", "main")]:
            pg.click(f'[data-act="cat"][data-cat="{cat}"]')
            pg.wait_for_timeout(900)
            pg.evaluate("window.scrollTo(0, document.querySelector('#resultArea').getBoundingClientRect().top + scrollY - 130)")
            pg.wait_for_timeout(600)
            pg.screenshot(path=f"{OUT}/live{W}_{name}.png")

        # 메인요리 아래쪽(새로 넣은 고기·생선)
        pg.evaluate("window.scrollTo(0, 2500)")
        pg.wait_for_timeout(900)
        pg.screenshot(path=f"{OUT}/live{W}_main2.png")

        # 깨진 이미지 전수 확인
        broken = pg.evaluate("""() => {
          const out = [];
          document.querySelectorAll('img').forEach(i => { if (i.complete && i.naturalWidth === 0) out.push(i.src); });
          return out;
        }""")
        # SW 버전
        sw = pg.evaluate("""async () => { try { const r = await fetch('sw.js', {cache:'no-store'}); return (await r.text()).match(/s3hap-v[0-9.]+/)[0]; } catch(e) { return 'ERR'; } }""")
        print(W, "sw", sw, "console", errs[:3], "failed", fails[:3], "brokenImg", broken[:3])
        ctx.close()
    b.close()
