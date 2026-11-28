#!/usr/bin/env python3
"""v1.7.9 검수 — 상세 상단 사진 높이(170px)·슬림 4버튼·인포크 최저가·재료 글씨 확대·3합 비법 시트
   360×800 / 390×844 (DPR2) 로컬 렌더 + 콘솔 오류 0 확인
   python3 tools/verify_v179.py [outdir]"""
import http.server, socketserver, threading, functools, os, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else "shots_v179"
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
  const box = s => { const e=document.querySelector(s); if(!e) return null;
    const r=e.getBoundingClientRect(); return {top:Math.round(r.top), left:Math.round(r.left),
      w:Math.round(r.width), h:Math.round(r.height), bottom:Math.round(r.bottom)}; };
  const btns = [...document.querySelectorAll('.dtop2__acts .dact')].map(e => {
    const r = e.getBoundingClientRect(), b = e.querySelector('b'), br = b.getBoundingClientRect();
    return { text: b.textContent.trim(), tag: e.tagName, h: Math.round(r.height), w: Math.round(r.width),
      href: e.getAttribute('href'), target: e.getAttribute('target'), rel: e.getAttribute('rel'),
      clipY: b.scrollHeight > b.clientHeight + 1, clipX: b.scrollWidth > b.clientWidth + 1,
      bOutTop: Math.round((br.top - r.top) * 10) / 10, bOutBottom: Math.round((br.bottom - r.bottom) * 10) / 10 };
  });
  const ing = [...document.querySelectorAll('.dsec--ing .ingc')];
  const rows = [...new Set(ing.map(e => Math.round(e.getBoundingClientRect().top)))].length;
  const ingc = ing[0] ? getComputedStyle(ing[0]) : null;
  const st = document.querySelector('.dsec--steps');
  const pic = document.querySelector('.dtop2__pic');
  const pr = pic ? pic.getBoundingClientRect() : null;
  const ir = pic ? pic.querySelector('img').getBoundingClientRect() : null;
  return {
    pic: box('.dtop2__pic'), acts: box('.dtop2__acts'), btns: btns,
    picImgCover: ir && pr ? { iw: Math.round(ir.width), ih: Math.round(ir.height) } : null,
    gaps: (() => { const a = btns; const out = [];
      const els = [...document.querySelectorAll('.dtop2__acts .dact')];
      for (let i = 1; i < els.length; i++) {
        const p = els[i-1].getBoundingClientRect(), c = els[i].getBoundingClientRect();
        out.push(Math.round(c.top - p.bottom));
      } return out; })(),
    ingCount: ing.length, ingRows: rows,
    ingFont: ingc ? ingc.fontSize : null, ingFontFamily: ingc ? ingc.fontFamily : null,
    ingQty: ing[0] ? ing[0].querySelector('b').textContent.trim() : null,
    steps: box('.dsec--steps'), stepsTop: st ? Math.round(st.getBoundingClientRect().top) : null,
    docScroll: document.documentElement.scrollHeight
  };
}"""

SHOT_JS = """() => {
  const s = document.getElementById('tipSheet');
  return { open: s ? !s.hidden : null,
    title: (document.getElementById('tipSheetTitle') || {}).textContent,
    who: (document.getElementById('tipSheetWho') || {}).textContent,
    txt: (document.getElementById('tipSheetTxt') || {}).textContent,
    pills: [...document.querySelectorAll('#tipSheetPeople .person')].map(p => p.textContent.trim() + (p.classList.contains('is-on') ? '*' : '')),
    panelH: s ? Math.round(s.querySelector('.sheet__panel').getBoundingClientRect().height) : 0 };
}"""


def run(size, tag):
    from playwright.sync_api import sync_playwright
    res = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        base = f"http://127.0.0.1:{PORT}/"

        pg.goto(base + "#r/jeyuk", wait_until="load")
        pg.wait_for_timeout(1200)
        pg.screenshot(path=os.path.join(ROOT, OUT, f"{tag}_detail_top.png"))
        res["measure"] = pg.evaluate(MEASURE)

        # 3합 비법 시트
        pg.click(".dtop2__acts .dact--tip")
        pg.wait_for_timeout(420)
        res["sheet_open"] = pg.evaluate(SHOT_JS)
        pg.screenshot(path=os.path.join(ROOT, OUT, f"{tag}_tip_sheet.png"))
        # 사람 바꾸기
        pg.click("#tipSheetPeople .person:nth-child(2)")
        pg.wait_for_timeout(260)
        res["sheet_switch"] = pg.evaluate(SHOT_JS)
        res["section_sync"] = pg.evaluate("""() => {
          const on = document.querySelector('#view .dsec--tips .person.is-on');
          const who = document.querySelector('#view .dsec--tips .tipbox__who');
          return { on: on ? on.textContent.trim() : null, who: who ? who.textContent.trim() : null };
        }""")
        pg.screenshot(path=os.path.join(ROOT, OUT, f"{tag}_tip_sheet_b.png"))
        pg.click("#tipSheetClose")
        pg.wait_for_timeout(200)
        res["sheet_closed"] = pg.evaluate("() => document.getElementById('tipSheet').hidden")

        # 원본영상 / 추천 상품 스크롤 확인
        pg.click(".dtop2__acts .dact--video")
        pg.wait_for_timeout(900)
        res["jump_videos"] = pg.evaluate("() => { const e=document.getElementById('secVideos'); const r=e.getBoundingClientRect(); return {top:Math.round(r.top)}; }")
        pg.evaluate("() => window.scrollTo(0,0)")
        pg.wait_for_timeout(200)
        pg.click(".dtop2__acts .dact--shop")
        pg.wait_for_timeout(900)
        res["jump_shop"] = pg.evaluate("() => { const e=document.getElementById('secShop'); const r=e.getBoundingClientRect(); return {top:Math.round(r.top)}; }")
        pg.screenshot(path=os.path.join(ROOT, OUT, f"{tag}_jump_shop.png"))

        # 큰 글씨 모드 (별도 컨텍스트에서 localStorage 로 켠다 — 상세 화면엔 ‘큰 글씨’ 버튼이 없다)
        ctx2 = b.new_context(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2,
                             is_mobile=True, has_touch=True, locale="ko-KR")
        ctx2.add_init_script("try{localStorage.setItem('s3hap.v1', JSON.stringify({scale:'large'}))}catch(e){}")
        pg2 = ctx2.new_page()
        pg2.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg2.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        pg2.goto(base + "#r/jeyuk", wait_until="load")
        pg2.wait_for_timeout(1200)
        pg2.screenshot(path=os.path.join(ROOT, OUT, f"{tag}_detail_large.png"))
        res["large"] = pg2.evaluate(MEASURE)
        pg2.click(".dtop2__acts .dact--tip")
        pg2.wait_for_timeout(400)
        pg2.screenshot(path=os.path.join(ROOT, OUT, f"{tag}_tip_sheet_large.png"))
        ctx2.close()

        # 홈(다른 화면 손대지 않았는지)
        pg.goto(base + "#home", wait_until="load")
        pg.wait_for_timeout(900)
        pg.screenshot(path=os.path.join(ROOT, OUT, f"{tag}_home.png"))

        res["errors"] = errs
        b.close()
    return res


if __name__ == "__main__":
    srv = serve()
    PORT = srv.server_address[1]
    out = {"390": run((390, 844), "390"), "360": run((360, 800), "360")}
    print(json.dumps(out, ensure_ascii=False, indent=1))
