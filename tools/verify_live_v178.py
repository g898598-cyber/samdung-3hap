#!/usr/bin/env python3
"""라이브(깃허브 페이지) 검증 — 홈 카드 노란 제목·말줄임/가림 0건
   python3 tools/verify_live_v178.py"""
import os, json
OUT = "/workspace/work/samdung-3hap-live-v178"; os.makedirs(OUT, exist_ok=True)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d): os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")
BASE = "https://g898598-cyber.github.io/samdung-3hap/"

JS = """() => {
  const out = [];
  document.querySelectorAll('.card__hook').forEach(e => {
    const cs = getComputedStyle(e);
    const img = e.closest('.card__img'), ir = img.getBoundingClientRect(), er = e.getBoundingClientRect();
    const fav = e.closest('.card').querySelector('.card__fav');
    const fr = fav.getBoundingClientRect();
    const rng = document.createRange(); rng.selectNodeContents(e);
    const lines = [...rng.getClientRects()]; const first = lines[0];
    out.push({ t: e.textContent, fs: cs.fontSize, color: cs.color,
      clip: e.scrollHeight > e.clientHeight + 1,
      lines: lines.length,
      outTop: Math.round((ir.top - er.top) * 10) / 10,
      outBottom: Math.round((er.bottom - ir.bottom) * 10) / 10,
      outRight: first ? Math.round((first.right - ir.right) * 10) / 10 : 0,
      fav: !!(first && first.top < fr.bottom && first.bottom > fr.top && first.right > fr.left - 1) });
  });
  return out;
}"""

report = {}
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(360, 800), (390, 844)]:
        for large in (False, True):
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                                is_mobile=True, has_touch=True, locale="ko-KR")
            pg = ctx.new_page()
            pg.goto(BASE, wait_until="load"); pg.wait_for_timeout(2700)
            if large:
                pg.evaluate("() => document.documentElement.classList.add('large')")
                pg.evaluate("() => window.dispatchEvent(new Event('resize'))")
                pg.wait_for_timeout(900)
            rows = pg.evaluate(JS)
            bad = [r for r in rows if r["clip"] or r["outTop"] > 0.5 or r["outBottom"] > 0.5 or r["outRight"] > 0.5 or r["fav"]]
            tag = f"{w}x{h}" + ("_large" if large else "")
            report[tag] = {"cards": len(rows), "bad": len(bad), "color": rows[0]["color"] if rows else None,
                           "fs": rows[0]["fs"] if rows else None,
                           "badList": [r["t"] for r in bad],
                           "sw": pg.evaluate("async()=>{const r=await fetch('sw.js');return (await r.text()).match(/s3hap-v[0-9.]+/)[0];}"),
                           "fitHooks": pg.evaluate("async()=>{const r=await fetch('assets/js/app.js');return (await r.text()).indexOf('function fitHooks')>-1;}")}
            pg.evaluate("() => { const s=document.querySelectorAll('.card')[2]; s.scrollIntoView({block:'start'}); window.scrollBy(0,-90); }")
            pg.wait_for_timeout(600)
            pg.screenshot(path=os.path.join(OUT, f"live_grid_{tag}.png"))
            for rid in ("kimchi-jjigae", "ganjang-chicken"):
                pg.evaluate("""(rid) => { const a=document.querySelector('a.card__img[href="#r/'+rid+'"]'); if(a) a.scrollIntoView({block:'center'}); }""", rid)
                pg.wait_for_timeout(500)
                box = pg.evaluate("""(rid) => { const a=document.querySelector('a.card__img[href="#r/'+rid+'"]');
                    if(!a) return null; const r=a.getBoundingClientRect();
                    return {x:r.left,y:r.top,w:r.width,h:r.height}; }""", rid)
                if box:
                    pg.screenshot(path=os.path.join(OUT, f"live_card_{rid}_{tag}.png"),
                                  clip={"x": box["x"], "y": box["y"], "width": box["w"], "height": box["h"]})
            ctx.close()
    b.close()
print(json.dumps(report, ensure_ascii=False, indent=1))
