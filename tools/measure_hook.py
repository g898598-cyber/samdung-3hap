#!/usr/bin/env python3
"""홈 카드 후킹 제목 검증 — 말줄임(…)·카드 밖 넘침·하트 버튼 겹침 0건 확인
   python3 tools/measure_hook.py"""
import http.server, socketserver, threading, functools, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_d = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_d): os.environ["LD_LIBRARY_PATH"] = _d + ":" + os.environ.get("LD_LIBRARY_PATH", "")

def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s

JS = """() => {
  const out = [];
  document.querySelectorAll('.card__hook').forEach(e => {
    const cs = getComputedStyle(e);
    const card = e.closest('.card'), img = e.closest('.card__img');
    const ir = img.getBoundingClientRect(), er = e.getBoundingClientRect();
    const fav = card.querySelector('.card__fav');
    const fr = fav ? fav.getBoundingClientRect() : null;
    const rng = document.createRange(); rng.selectNodeContents(e);
    const lines = [...rng.getClientRects()];
    const first = lines[0] || null;
    const hitFav = !!(fr && first && first.top < fr.bottom && first.bottom > fr.top && first.right > fr.left - 1);
    out.push({
      t: e.textContent, fs: cs.fontSize, color: cs.color,
      clampClip: e.scrollHeight > e.clientHeight + 1,
      lines: lines.length,
      outTop: Math.round((ir.top - er.top) * 10) / 10,
      outBottom: Math.round((er.bottom - ir.bottom) * 10) / 10,
      outRight: first ? Math.round((first.right - ir.right) * 10) / 10 : 0,
      hitFav
    });
  });
  return out;
}"""

def main():
    srv = serve(); port = srv.server_address[1]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w, h in [(360, 800), (390, 844)]:
            for large in (False, True):
                for boost in (1.0, 1.15, 1.3):
                    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                                        is_mobile=True, has_touch=True, locale="ko-KR")
                    pg = ctx.new_page()
                    pg.goto(f"http://127.0.0.1:{port}/#/", wait_until="load")
                    pg.wait_for_timeout(1200)
                    if large:
                        pg.evaluate("() => document.documentElement.classList.add('large')")
                    if boost != 1.0:
                        pg.evaluate("(b) => document.documentElement.style.fontSize = (16*b)+'px'", boost)
                    pg.evaluate("() => window.dispatchEvent(new Event('resize'))")
                    pg.wait_for_timeout(900)
                    rows = pg.evaluate(JS)
                    bad = [r for r in rows if r["clampClip"] or r["outTop"] > 0.5 or r["outBottom"] > 0.5
                           or r["outRight"] > 0.5 or r["hitFav"]]
                    print(f"== {w}x{h} large={large} boost={boost}: 카드 {len(rows)}개, 문제 {len(bad)}건 "
                          f"(색 {rows[0]['color'] if rows else '-'}, 글자 {rows[0]['fs'] if rows else '-'})")
                    for r in bad:
                        print(f"   - {r['t']!r} clip={r['clampClip']} top={r['outTop']} bottom={r['outBottom']} right={r['outRight']} fav={r['hitFav']} lines={r['lines']} fs={r['fs']}")
                    ctx.close()
        b.close()

if __name__ == "__main__":
    main()
