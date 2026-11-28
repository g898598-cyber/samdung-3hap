#!/usr/bin/env python3
"""v1.7.9 라이브(깃허브 페이지) 검수 — 360×800 / 390×844 실측
   python3 tools/verify_live_v179.py [outdir]"""
import os, sys, json, time

OUT = sys.argv[1] if len(sys.argv) > 1 else "/workspace/apps/samdung-3hap/live_v179"
os.makedirs(OUT, exist_ok=True)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d):
    os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")
BASE = "https://g898598-cyber.github.io/samdung-3hap/"
CB = str(int(time.time()))

MEASURE = """() => {
  const q = s => { const e=document.querySelector(s); if(!e) return null;
    const r=e.getBoundingClientRect(); return {top:Math.round(r.top), left:Math.round(r.left),
      w:Math.round(r.width), h:Math.round(r.height), bottom:Math.round(r.bottom)}; };
  const btns = [...document.querySelectorAll('.dtop2__acts .dact')].map(e => {
    const r = e.getBoundingClientRect(), b = e.querySelector('b'), br = b.getBoundingClientRect();
    return { text: b.textContent.trim(), tag: e.tagName, h: Math.round(r.height), w: Math.round(r.width),
      href: e.getAttribute('href'), target: e.getAttribute('target'), rel: e.getAttribute('rel'),
      color: getComputedStyle(e).backgroundImage.slice(0, 40),
      clipY: b.scrollHeight > b.clientHeight + 1, clipX: b.scrollWidth > b.clientWidth + 1 };
  });
  const ing = [...document.querySelectorAll('.dsec--ing .ingc')];
  const rows = [...new Set(ing.map(e => Math.round(e.getBoundingClientRect().top)))].length;
  const ingc = ing[0] ? getComputedStyle(ing[0]) : null;
  const imgs = [...document.images].map(i => ({ src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0 }));
  const st = document.querySelector('.dsec--steps');
  return { pic: q('.dtop2__pic'), acts: q('.dtop2__acts'), btns: btns,
    ingCount: ing.length, ingRows: rows, ingFont: ingc ? ingc.fontSize : null,
    ingFontFamily: ingc ? ingc.fontFamily.split(',')[0] : null,
    stepsTop: st ? Math.round(st.getBoundingClientRect().top) : null,
    sw: (document.querySelector('meta[name=theme-color]') || {}).content,
    brokenImgs: imgs.filter(i => !i.ok).map(i => i.src),
    imgCount: imgs.length };
}"""


def run(size, tag):
    from playwright.sync_api import sync_playwright
    res = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        pg = ctx.new_page()
        errs, failed = [], []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        pg.on("requestfailed", lambda r: failed.append(r.url + " :: " + str(r.failure)))

        pg.goto(f"{BASE}?cb={CB}#r/jeyuk", wait_until="load")
        pg.wait_for_timeout(2200)
        pg.screenshot(path=os.path.join(OUT, f"live_{tag}_detail_top.png"))
        res["measure"] = pg.evaluate(MEASURE)

        pg.click(".dtop2__acts .dact--tip")
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(OUT, f"live_{tag}_tip_sheet.png"))
        res["sheet"] = pg.evaluate("""() => {
          const s = document.getElementById('tipSheet');
          return { open: s ? !s.hidden : null,
            who: (document.getElementById('tipSheetWho')||{}).textContent,
            txt: ((document.getElementById('tipSheetTxt')||{}).textContent||'').slice(0, 40),
            pills: [...document.querySelectorAll('#tipSheetPeople .person')].map(p => p.textContent.trim()) }; }""")
        pg.click("#tipSheetClose")
        pg.wait_for_timeout(300)

        # 최저가 → 새 창 인포크링크
        try:
            with ctx.expect_page(timeout=9000) as pi:
                pg.click(".dtop2__acts .dact--deal")
            np = pi.value
            res["deal_popup"] = np.url
            np.close()
        except Exception as e:
            res["deal_popup"] = "FAILED: " + str(e)[:120]

        res["errors"] = errs
        res["failedRequests"] = failed
        b.close()
    return res


if __name__ == "__main__":
    out = {"390": run((390, 844), "390"), "360": run((360, 800), "360")}
    with open(os.path.join(OUT, "measure.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
