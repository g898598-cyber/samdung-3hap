#!/usr/bin/env python3
"""v1.7.10 검수 — 재료는 핵심 주재료만 그림(□ 깨짐 0)·나머지 글씨만·손글씨 확대
   360×800 / 390×844 (DPR2) 로컬 렌더 + 콘솔 오류 0 확인
   python3 tools/verify_v1710.py [outdir]
"""
import http.server, socketserver, threading, functools, os, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else "shots_v1710"
os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d):
    os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


MEASURE = """() => {
  const ing = [...document.querySelectorAll('.dsec--ing .ingc')];
  const rows = [...new Set(ing.map(e => Math.round(e.getBoundingClientRect().top)))].length;
  const c0 = ing[0] ? getComputedStyle(ing[0]) : null;
  const icons = ing.filter(e => e.querySelector('.ingi')).map(e => ({
    name: (e.querySelector('.ingt') || {}).textContent,
    icon: e.querySelector('.ingi').textContent.trim(),
    svg: !!e.querySelector('.ingi svg'),
    w: Math.round(e.querySelector('.ingi').getBoundingClientRect().width)
  }));
  const steps = [...document.querySelectorAll('.st__d')];
  const stepIcons = [...document.querySelectorAll('.st__d .si')].map(e => ({
    icon: e.textContent.trim(), svg: !!e.querySelector('svg')
  }));
  const box = document.querySelector('.ing4');
  const br = box ? box.getBoundingClientRect() : null;
  const bad = /[\\u2B1C\\u2B1B\\u25A1\\u25FB\\u25FC\\uFFFD]/;
  const ingText = ing.map(e => e.textContent).join(' ') + ' ' + steps.map(e => e.textContent).join(' ');
  return {
    ingCount: ing.length, ingRows: rows,
    ingFont: c0 ? c0.fontSize : null,
    ingFamily: c0 ? c0.fontFamily.split(',')[0] : null,
    ingBox: br ? { w: Math.round(br.width), h: Math.round(br.height) } : null,
    iconCount: icons.length, icons: icons,
    stepIconCount: stepIcons.length, stepIcons: stepIcons,
    brokenGlyph: bad.test(ingText) ? ingText.match(new RegExp('.{0,12}' + bad.source + '.{0,12}'))[0] : null
  };
}"""


def run(size, tag, rid):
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
        pg.goto(f"{BASE}#r/{rid}", wait_until="load")
        pg.wait_for_timeout(2200)
        pg.screenshot(path=os.path.join(OUT, f"v1710_{tag}_{rid}_top.png"))
        pg.evaluate("() => { const e=document.querySelector('.dsec--ing'); e.scrollIntoView({block:'start'}); }")
        pg.wait_for_timeout(350)
        pg.screenshot(path=os.path.join(OUT, f"v1710_{tag}_{rid}_ing.png"))
        res = pg.evaluate(MEASURE)
        pg.evaluate("() => { const e=document.querySelector('.dsec--steps'); e.scrollIntoView({block:'start'}); }")
        pg.wait_for_timeout(350)
        pg.screenshot(path=os.path.join(OUT, f"v1710_{tag}_{rid}_steps.png"))
        res["errors"] = errs
        res["failedRequests"] = failed
        b.close()
    return res


if __name__ == "__main__":
    srv = serve()
    BASE = f"http://127.0.0.1:{srv.server_address[1]}/"
    globals()["BASE"] = BASE
    out = {}
    for rid in ("kimchi-jjigae", "jeyuk"):
        for size, tag in (((360, 800), "360"), ((390, 844), "390")):
            out[f"{tag}/{rid}"] = run(size, tag, rid)
    with open(os.path.join(OUT, "measure.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    for k, v in out.items():
        print(k, json.dumps({kk: vv for kk, vv in v.items() if kk != "icons"}, ensure_ascii=False))
        print("   icons:", ", ".join(f"{i['name']}={'SVG' if i['svg'] else i['icon']}" for i in v["icons"]))
        print("   step :", ", ".join(("SVG" if i["svg"] else i["icon"]) for i in v["stepIcons"]))
