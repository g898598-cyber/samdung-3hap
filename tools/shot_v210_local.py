#!/usr/bin/env python3
"""v2.1.0 로컬 검수 — 홈 정렬(최신순)·상세 상단 광고 없는 미리보기·9:16 미리보기 시트.
   python3 tools/shot_v210_local.py
"""
import http.server, socketserver, threading, functools, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "shots_v210")
os.makedirs(OUT, exist_ok=True)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d):
    os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")

import asyncio
from playwright.async_api import async_playwright


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


async def run(port, w, tag):
    base = "http://127.0.0.1:%d/index.html" % port
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": w, "height": 900}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale="ko-KR")
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)

        await pg.goto(base + "#home", wait_until="networkidle")
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=f"{OUT}/{tag}_home.png")
        out["brand"] = await pg.evaluate("()=>document.querySelector('.brand__word').innerText")
        out["title"] = await pg.title()

        # 정렬 시트
        await pg.click('[data-act="sort"]')
        await pg.wait_for_timeout(500)
        out["sortSheetOpen"] = await pg.evaluate("()=>!document.querySelector('#sortSheet').hidden")
        out["sortOptions"] = await pg.evaluate("()=>[...document.querySelectorAll('.sortopt__b b')].map(e=>e.textContent)")
        await pg.screenshot(path=f"{OUT}/{tag}_sortsheet.png")
        await pg.click('.sortopt[data-sort="최신 순"]')
        await pg.wait_for_timeout(900)
        out["sortNow"] = await pg.evaluate("()=>document.querySelector('[data-act=sort]').textContent.trim()")
        out["firstCards"] = await pg.evaluate("()=>[...document.querySelectorAll('#resultArea .card')].slice(0,8).map(c=>c.querySelector('.card__dish')?c.querySelector('.card__dish').textContent:c.querySelector('img').alt)")
        await pg.screenshot(path=f"{OUT}/{tag}_sort_new.png")

        # 상세 — 최신순 1번 카드(인스타 릴스 레시피)
        await pg.click("#resultArea .card__img")
        await pg.wait_for_timeout(1400)
        out["detailHash"] = await pg.evaluate("()=>location.hash")
        out["heroIframes"] = await pg.evaluate("()=>document.querySelectorAll('[data-hero] iframe').length")
        out["pageIframes"] = await pg.evaluate("()=>document.querySelectorAll('iframe').length")
        out["heroTag"] = await pg.evaluate("()=>document.querySelector('.hmedia__tag') && document.querySelector('.hmedia__tag').textContent")
        out["heroSteps"] = await pg.evaluate("()=>[...document.querySelectorAll('.hmedia__step')].map(e=>e.textContent.trim())")
        out["heroOn"] = await pg.evaluate("()=>{const e=document.querySelector('.hmedia__step.is-on');return e?e.textContent.trim():null}")
        await pg.screenshot(path=f"{OUT}/{tag}_detail_top.png")
        await pg.wait_for_timeout(2900)
        out["heroOn2"] = await pg.evaluate("()=>{const e=document.querySelector('.hmedia__step.is-on');return e?e.textContent.trim():null}")

        # 미리보기 시트
        await pg.click('[data-act="preview"]')
        await pg.wait_for_timeout(900)
        out["previewOpen"] = await pg.evaluate("()=>!document.querySelector('#previewSheet').hidden")
        out["previewTitle"] = await pg.evaluate("()=>document.querySelector('#previewTitle').textContent")
        out["previewStepT"] = await pg.evaluate("()=>document.querySelector('#storyT').textContent")
        out["previewIframes"] = await pg.evaluate("()=>document.querySelectorAll('#previewSheet iframe').length")
        await pg.screenshot(path=f"{OUT}/{tag}_preview.png")
        await pg.click('#storyNext')
        await pg.wait_for_timeout(600)
        out["previewStep2"] = await pg.evaluate("()=>document.querySelector('#storyT').textContent")
        await pg.screenshot(path=f"{OUT}/{tag}_preview2.png")
        await pg.click('#previewClose')

        # 유튜브 숏폼 레시피 상세(새로 열기 = 공유 링크와 같은 경로)
        await pg.goto(base + "#r/jeyuk", wait_until="domcontentloaded")
        await pg.reload(wait_until="networkidle")
        await pg.wait_for_timeout(1400)
        out["jeyukIframes"] = await pg.evaluate("()=>document.querySelectorAll('iframe').length")
        out["jeyukHero"] = await pg.evaluate("()=>{const e=document.querySelector('.hmedia__step.is-on');return e?e.textContent.trim():null}")
        await pg.screenshot(path=f"{OUT}/{tag}_detail_jeyuk.png")

        # 넘침·말줄임 검사
        out["overflow"] = await pg.evaluate("""()=>{
          const bad=[]; const W=document.documentElement.clientWidth;
          document.querySelectorAll('#view *').forEach(e=>{const r=e.getBoundingClientRect();
            if(r.width>0 && r.right>W+1.5) bad.push(e.className||e.tagName);});
          return bad.slice(0,8);}""")
        out["errors"] = errs[:8]
        await b.close()
    print(tag, out)


def main():
    s = serve()
    port = s.server_address[1]
    for w, tag in ((390, "m390"), (360, "m360")):
        asyncio.run(run(port, w, tag))
    s.shutdown()


if __name__ == "__main__":
    sys.exit(main())
