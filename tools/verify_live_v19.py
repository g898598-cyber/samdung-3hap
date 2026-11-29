#!/usr/bin/env python3
"""v1.9.0 라이브 검수 — 실제 배포 주소에서 360/390 스크린샷 + 잘림/겹침/말줄임 검사
   python3 tools/verify_live_v19.py
"""
import asyncio, os
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "shots_v19")
BASE = "https://g898598-cyber.github.io/samdung-3hap/index.html"

CHECK = """() => {
  const bad = { overflow: [], ellipsis: [], zero: [] };
  const dw = document.documentElement.clientWidth;
  const txt = sel => Array.from(document.querySelectorAll(sel));
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && (r.right > dw + 1.5 || r.left < -1.5)) {
      const cs = getComputedStyle(el);
      if (cs.position === 'fixed') return;
      bad.overflow.push((el.className || el.tagName) + ':' + Math.round(r.left) + '~' + Math.round(r.right));
    }
    if (el.children.length === 0 && el.textContent && el.textContent.trim() &&
        (el.scrollWidth > el.clientWidth + 1) && getComputedStyle(el).textOverflow === 'ellipsis') {
      bad.ellipsis.push((el.className || el.tagName) + '|' + el.textContent.trim().slice(0, 24));
    }
    if (r.width === 0 && r.height === 0 && el.offsetParent === null && el.textContent && el.textContent.trim().length > 3 && el.tagName !== 'SCRIPT') {
      /* 숨김은 정상 */
    }
  });
  return bad;
}"""


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        for w in (360, 390):
            ctx = await b.new_context(viewport={"width": w, "height": 900}, device_scale_factor=2,
                                      is_mobile=True, has_touch=True, locale="ko-KR")
            pg = await ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
            await pg.goto(BASE + "#home", wait_until="networkidle")
            await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f"{OUT}/live_home_{w}.png")
            print(w, "home", await pg.evaluate(CHECK))

            await pg.click('[data-act="cat"][data-cat="디저트"]')
            await pg.wait_for_timeout(800)
            await pg.screenshot(path=f"{OUT}/live_dessert_{w}.png")
            print(w, "dessert", await pg.evaluate(CHECK))

            await pg.click('[data-act="cat"][data-cat="파티"]')
            await pg.wait_for_timeout(700)
            await pg.click('[data-act="party"][data-party="추석"]')
            await pg.wait_for_timeout(700)
            await pg.screenshot(path=f"{OUT}/live_party_chuseok_{w}.png")
            print(w, "party", await pg.evaluate(CHECK))

            await pg.click('[data-act="cat"][data-cat="꿀팁"]')
            await pg.wait_for_timeout(700)
            await pg.screenshot(path=f"{OUT}/live_tips_{w}.png")
            await pg.click('.tipcard')
            await pg.wait_for_timeout(600)
            await pg.screenshot(path=f"{OUT}/live_tip_sheet_{w}.png")
            await pg.click('#tipCardClose')

            await pg.goto(BASE + "#r/vienna-roll", wait_until="networkidle")
            await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f"{OUT}/live_detail_{w}.png")
            print(w, "detail", await pg.evaluate(CHECK))
            await pg.click('.shortcard')
            await pg.wait_for_timeout(2500)
            await pg.screenshot(path=f"{OUT}/live_short_{w}.png")
            frame = await pg.evaluate("() => { const f = document.querySelector('#shortFrame'); return f ? f.src : null; }")
            print(w, "shortframe", frame)
            await pg.click('#shortClose')

            print(w, "errors", errs[:5])
            await ctx.close()
        await b.close()


asyncio.run(main())
