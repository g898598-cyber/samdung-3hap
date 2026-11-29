#!/usr/bin/env python3
"""v2.1.0 라이브 검수 — 390px·360px 실기기 크기로 라이브 화면을 찍고 확인한다.

  python3 tools/verify_live_v210.py
결과: shots_v210/live_*.png
"""
import os, sys, asyncio

BASE = "https://g898598-cyber.github.io/samdung-3hap/index.html"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shots_v210")
os.makedirs(OUT, exist_ok=True)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d):
    os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")

from playwright.async_api import async_playwright


async def run(w, tag):
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": w, "height": 900}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale="ko-KR")
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)

        await pg.goto(BASE + "#home", wait_until="networkidle")
        await pg.wait_for_timeout(1500)
        out["brand"] = await pg.evaluate("()=>document.querySelector('.brand__word').innerText")
        out["title"] = await pg.title()
        out["ogSite"] = await pg.evaluate("()=>document.querySelector('meta[property=\"og:site_name\"]').content")
        out["ogImage"] = await pg.evaluate("()=>document.querySelector('meta[property=\"og:image\"]').content")
        out["appTitle"] = await pg.evaluate("()=>document.querySelector('meta[name=\"apple-mobile-web-app-title\"]').content")
        await pg.screenshot(path=f"{OUT}/live_home_{tag}.png")

        # 정렬 시트 → 최신 순
        await pg.click('[data-act="sort"]')
        await pg.wait_for_timeout(600)
        out["sortOptions"] = await pg.evaluate("()=>[...document.querySelectorAll('.sortopt__b b')].map(e=>e.textContent)")
        await pg.screenshot(path=f"{OUT}/live_sort_{tag}.png")
        await pg.click('.sortopt[data-sort="최신 순"]')
        await pg.wait_for_timeout(1000)
        out["sortNow"] = await pg.evaluate("()=>document.querySelector('[data-act=sort]').textContent.trim()")
        out["firstCards"] = await pg.evaluate("()=>[...document.querySelectorAll('#resultArea .card')].slice(0,6).map(c=>c.querySelector('img').alt)")
        await pg.screenshot(path=f"{OUT}/live_sort_new_{tag}.png")

        # 최신순 1번 = 인스타 릴스 레시피 상세
        await pg.click("#resultArea .card__img")
        await pg.wait_for_timeout(1600)
        out["detail"] = await pg.evaluate("()=>location.hash")
        out["heroIframe"] = await pg.evaluate("()=>document.querySelectorAll('[data-hero] iframe').length")
        out["totalIframes"] = await pg.evaluate("()=>document.querySelectorAll('iframe').length")
        out["iframeSrcs"] = await pg.evaluate("()=>[...document.querySelectorAll('iframe')].map(f=>f.getAttribute('src'))")
        out["heroTag"] = await pg.evaluate("()=>document.querySelector('.hmedia__tag').textContent")
        out["heroSteps"] = await pg.evaluate("()=>[...document.querySelectorAll('.hmedia__step')].map(e=>e.textContent.trim())")
        await pg.screenshot(path=f"{OUT}/live_detail_{tag}.png")
        await pg.wait_for_timeout(2800)
        out["heroOn2"] = await pg.evaluate("()=>{const e=document.querySelector('.hmedia__step.is-on');return e?e.textContent.trim():null}")

        # 광고 없는 미리보기 시트
        await pg.click('[data-act="preview"]')
        await pg.wait_for_timeout(1000)
        out["previewOpen"] = await pg.evaluate("()=>!document.querySelector('#previewSheet').hidden")
        out["previewIframes"] = await pg.evaluate("()=>document.querySelectorAll('#previewSheet iframe').length")
        await pg.screenshot(path=f"{OUT}/live_preview_{tag}.png")
        await pg.click('#storyNext')
        await pg.wait_for_timeout(700)
        out["previewStep2"] = await pg.evaluate("()=>document.querySelector('#storyT').textContent")
        await pg.screenshot(path=f"{OUT}/live_preview2_{tag}.png")
        await pg.click('#previewClose')

        # 넘침·말줄임 검사 (홈)
        await pg.goto(BASE + "#home", wait_until="networkidle")
        await pg.wait_for_timeout(900)
        out["overflow"] = await pg.evaluate("""()=>{
          const bad=[]; const W=document.documentElement.clientWidth;
          document.querySelectorAll('#view *').forEach(e=>{const r=e.getBoundingClientRect();
            if(r.width>0 && r.right>W+1.5) bad.push(e.className||e.tagName);});
          return bad.slice(0,8);}""")
        out["errors"] = errs[:6]
        await b.close()
    print(tag, out)


async def main():
    for w, tag in ((390, "390"), (360, "360")):
        await run(w, tag)


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
