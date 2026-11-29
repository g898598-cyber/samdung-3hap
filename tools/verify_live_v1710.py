#!/usr/bin/env python3
"""v1.7.10 라이브(깃허브 페이지) 검수 — 360×800 / 390×844 실측
   · 재료 그림은 핵심 주재료만(레시피당 ≤4) · 양념은 글씨만 · □ 깨짐 0
   · 재료 손글씨 19.5px · 콘솔 에러 0
   python3 tools/verify_live_v1710.py [outdir]
"""
import os, sys, json, time

OUT = sys.argv[1] if len(sys.argv) > 1 else "/workspace/apps/samdung-3hap/live_v1710"
os.makedirs(OUT, exist_ok=True)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d):
    os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")
BASE = "https://g898598-cyber.github.io/samdung-3hap/"
CB = str(int(time.time()))

MEASURE = """() => {
  const ing = [...document.querySelectorAll('.dsec--ing .ingc')];
  const rows = [...new Set(ing.map(e => Math.round(e.getBoundingClientRect().top)))].length;
  const c0 = ing[0] ? getComputedStyle(ing[0]) : null;
  const icons = ing.filter(e => e.querySelector('.ingi')).map(e => ({
    name: (e.querySelector('.ingt') || {}).textContent,
    icon: e.querySelector('.ingi').textContent.trim(),
    svg: !!e.querySelector('.ingi svg')
  }));
  const steps = [...document.querySelectorAll('.st__d')];
  const bad = /[\\u2B1C\\u2B1B\\u25A1\\u25FB\\u25FC\\uFFFD]/;
  const txt = ing.map(e => e.textContent).join(' ') + ' ' + steps.map(e => e.textContent).join(' ');
  const sw = document.querySelector('.ing4');
  return {
    ingCount: ing.length, ingRows: rows,
    ingFont: c0 ? c0.fontSize : null, ingFamily: c0 ? c0.fontFamily.split(',')[0] : null,
    iconCount: icons.length, icons: icons,
    stepIconCount: document.querySelectorAll('.st__d .si').length,
    brokenGlyph: bad.test(txt) ? txt.match(new RegExp('.{0,12}' + bad.source + '.{0,12}'))[0] : null,
    overflowX: sw ? sw.scrollWidth - sw.clientWidth : null,
    swVersion: null
  };
}"""


def run(size, tag, rid):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        pg = ctx.new_page()
        errs, failed = [], []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        pg.on("requestfailed", lambda r: failed.append(r.url + " :: " + str(r.failure)))
        pg.goto(f"{BASE}?cb={CB}#r/{rid}", wait_until="load")
        pg.wait_for_timeout(2600)
        pg.screenshot(path=os.path.join(OUT, f"live_{tag}_{rid}_top.png"))
        pg.evaluate("() => document.querySelector('.dsec--ing').scrollIntoView({block:'start'})")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, f"live_{tag}_{rid}_ing.png"))
        res = pg.evaluate(MEASURE)
        res["errors"] = errs
        res["failedRequests"] = failed
        b.close()
    return res


if __name__ == "__main__":
    out = {}
    for rid in ("kimchi-jjigae", "jeyuk"):
        for size, tag in (((360, 800), "360"), ((390, 844), "390")):
            out[f"{tag}/{rid}"] = run(size, tag, rid)
    with open(os.path.join(OUT, "measure.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    for k, v in out.items():
        print(k, json.dumps({kk: vv for kk, vv in v.items() if kk != "icons"}, ensure_ascii=False))
        print("   icons:", ", ".join(f"{i['name']}={'SVG' if i['svg'] else i['icon']}" for i in v["icons"]))
