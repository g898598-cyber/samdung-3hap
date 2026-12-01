"""v2.7.1 로컬 검수 — 레포지터리를 그대로 http 로 띄워 390×844 에서 확인한다.
   · 홈 상단 / 레시피 3열 그리드 / 방송채널 / 채널 한 곳 / 채널 관리
   · JS 오류 0건, 카드 제목 잘림, 가로 넘침 검사
"""
import os, sys, threading, functools, http.server, socketserver, json, time
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
os.environ["LD_LIBRARY_PATH"] = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", "")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/v271_local"
os.makedirs(OUT, exist_ok=True)

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass
Handler = functools.partial(Q, directory=ROOT)
srv = socketserver.TCPServer(("127.0.0.1", 0), Handler)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:%d/" % port

from playwright.sync_api import sync_playwright

errs, notes, shots = [], [], []
JS_CHECK = """
() => {
  const out = {clipped: [], wide: [], grid: 0, cols: '', cards: 0};
  const nx = document.documentElement.scrollWidth, vw = window.innerWidth;
  if (nx > vw + 1) out.wide.push('doc ' + nx + '>' + vw);
  document.querySelectorAll('.card__name').forEach((el, i) => {
    if (el.scrollHeight > el.clientHeight + 1) out.clipped.push(el.textContent.trim());
  });
  const g = document.querySelector('#resultArea .grid');
  if (g) {
    out.grid = 1;
    out.cols = getComputedStyle(g).gridTemplateColumns;
    out.cards = g.querySelectorAll('.card').length;
  }
  return out;
}
"""
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
    pg.on("console", lambda m: errs.append("console: " + m.text[:160]) if m.type == "error" else None)

    def open_hash(h, wait=1500):
        pg.goto(BASE + "index.html?x=%d#%s" % (int(time.time() * 1000), h), wait_until="load")
        pg.wait_for_timeout(wait)

    # 01 홈 상단
    open_hash("home", 1800)
    pg.screenshot(path=os.path.join(OUT, "01_home.png"))
    r1 = pg.evaluate(JS_CHECK)
    # 02 홈을 스크롤해 3열 그리드
    pg.evaluate("()=>{const g=document.querySelector('#resultArea .grid'); if(g) window.scrollTo(0, g.getBoundingClientRect().top+window.scrollY-96);}")
    pg.wait_for_timeout(700)
    pg.screenshot(path=os.path.join(OUT, "02_home_grid.png"))

    # 03 방송채널
    open_hash("channels", 1800)
    pg.screenshot(path=os.path.join(OUT, "03_channels.png"))
    # 04 채널 한 곳
    open_hash("ch/pyeon", 1600)
    pg.screenshot(path=os.path.join(OUT, "04_channel_pyeon.png"))
    # 05 채널 관리
    open_hash("chlist", 1500)
    pg.screenshot(path=os.path.join(OUT, "05_chlist.png"))
    # 06 요리 종류(카드형이 아닌 화면 확인)
    open_hash("types", 1400)
    pg.screenshot(path=os.path.join(OUT, "06_types.png"))
    # 07 카테고리 클릭 후 그리드
    open_hash("home", 1500)
    try:
        pg.click("[data-act='cat'][data-cat='찌개']", timeout=4000)
        pg.wait_for_timeout(900)
        pg.evaluate("()=>{const g=document.querySelector('#resultArea .grid'); if(g) window.scrollTo(0, g.getBoundingClientRect().top+window.scrollY-96);}")
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(OUT, "07_cat_jjigae.png"))
        r2 = pg.evaluate(JS_CHECK)
    except Exception as e:
        notes.append("카테고리 클릭 실패 " + str(e)[:80])
        r2 = {}
    b.close()
srv.shutdown()
print(json.dumps({"shots": sorted(os.listdir(OUT)), "home_check": r1, "cat_check": r2,
                  "errors": errs[:10], "notes": notes}, ensure_ascii=False, indent=1))
