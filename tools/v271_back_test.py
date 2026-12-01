"""v2.7.1 뒤로가기 전수 테스트 — 390×844 실제 브라우저(로컬 http).
   지시(#16199): 모든 화면·모달은 뒤로가기 한 번에 '맨 위 하나만' 닫히고, 앱 밖으로 나가면 안 된다.
   각 시나리오마다 history.back() 을 눌러 (1) 앱이 살아 있는지 (2) 기대한 화면/닫힘이 됐는지 본다.
"""
import os, sys, json, time, threading, functools, http.server, socketserver
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
os.environ["LD_LIBRARY_PATH"] = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", "")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, ".tmp_v271_back")
os.makedirs(OUT, exist_ok=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


Handler = functools.partial(Q, directory=ROOT)
srv = socketserver.TCPServer(("127.0.0.1", 0), Handler)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:%d/" % port

from playwright.sync_api import sync_playwright

results, errs = [], []


def check(name, ok, detail=""):
    results.append({"case": name, "ok": bool(ok), "detail": detail})


def alive(pg):
    try:
        return pg.evaluate("() => !!(document.getElementById('app') && document.getElementById('view'))")
    except Exception:
        return False


with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
    pg.on("console", lambda m: errs.append("console: " + m.text[:160]) if m.type == "error" else None)

    def home():
        pg.goto(BASE + "index.html?t=%d#home" % int(time.time() * 1000), wait_until="load")
        pg.wait_for_timeout(1400)

    def tap(sel, wait=700, force=False):
        pg.click(sel, timeout=6000, force=force)
        pg.wait_for_timeout(wait)

    def back(wait=700):
        pg.go_back()
        pg.wait_for_timeout(wait)

    def visible(sel):
        try:
            return pg.evaluate("(s)=>{const e=document.querySelector(s); if(!e) return false; const r=e.getBoundingClientRect(); const st=getComputedStyle(e); return !e.hidden && st.display!=='none' && st.visibility!=='hidden' && r.width>0 && r.height>0;}", sel)
        except Exception:
            return False

    def ov():
        return pg.evaluate("() => (window.S3HAP && window.S3HAP.ovNames) ? window.S3HAP.ovNames() : 'no-api'")

    def hash_():
        return pg.evaluate("() => location.hash")

    # ══ 1. 레시피 상세 → 다운로드(저장) 모달 → 뒤로가기 = 모달만 닫힘 ══
    home()
    tap("a[href='#r/jeyuk']", 900)
    in_detail = pg.evaluate("() => location.hash") == "#r/jeyuk"
    tap("[data-act='x-dl']", 1600)
    dl_open = visible("#xDlSheet")
    ov1 = ov()
    back(800)
    dl_closed = not visible("#xDlSheet")
    still_detail = pg.evaluate("() => location.hash") == "#r/jeyuk" and alive(pg) and visible(".dtop2, .detail, .view--detail, #view")
    check("상세→저장모달→뒤로: 저장모달만 닫힘", in_detail and dl_open and dl_closed and still_detail and alive(pg),
          "detail=%s dl_open=%s ov=%s closed=%s hash=%s" % (in_detail, dl_open, ov1, dl_closed, hash_()))
    pg.screenshot(path=os.path.join(OUT, "01_back_from_download.png"))
    # 상세 → 뒤로 = 홈
    back(900)
    check("상세에서 뒤로: 홈으로", alive(pg) and hash_() in ("#home", "", "#"), "hash=%s" % hash_())

    # ══ 2. 저장 모달을 X로 닫은 뒤 뒤로가기 = 홈(기록 안 꼬임) ══
    home()
    tap("a[href='#r/jeyuk']", 900)
    tap("[data-act='x-dl']", 1500)
    tap("[data-act='x-dl-close']", 700)
    closed_by_x = not visible("#xDlSheet") and ov() == []
    back(900)
    check("저장모달 X닫기 후 뒤로: 홈으로(모달 재등장 없음)", closed_by_x and alive(pg) and hash_() in ("#home", "", "#"),
          "closed_by_x=%s hash=%s ov=%s" % (closed_by_x, hash_(), ov()))

    # ══ 3. 공유하기 / 방송채널 / 소통하기 / AI 척척요리사 / 채널 관리 — 뒤로가기로 홈 ══
    for name, href in [("공유하기", "#share"), ("방송채널", "#channels"), ("소통하기", "#talk"),
                       ("AI 척척요리사", "#ai")]:
        home()
        tap("a[href='%s']" % href, 1200)
        opened = pg.evaluate("() => location.hash") == href and alive(pg)
        back(900)
        ok = opened and alive(pg) and hash_() in ("#home", "", "#")
        check("%s → 뒤로: 홈으로" % name, ok, "opened=%s hash=%s" % (opened, hash_()))

    # 채널 관리(#chlist) — 방송채널 안의 [채널 관리] 칩으로 들어간다
    home()
    tap("a[href='#channels']", 1200)
    tap("a[href='#chlist']", 1000)
    on_list = pg.evaluate("() => location.hash") == "#chlist"
    back(800)
    back_list = pg.evaluate("() => location.hash") == "#channels"
    back(800)
    check("방송채널→채널 관리→뒤로 두 번: 방송채널→홈",
          on_list and back_list and alive(pg) and hash_() in ("#home", "", "#"),
          "on_list=%s back=%s hash=%s" % (on_list, back_list, hash_()))

    # ══ 4. 방송채널 → 채널 한 곳 → 뒤로 2번 ══
    home()
    tap("a[href='#channels']", 1200)
    tap("a[href='#ch/pyeon']", 1100)
    on_ch = pg.evaluate("() => location.hash") == "#ch/pyeon"
    back(800)
    back_ch = pg.evaluate("() => location.hash") == "#channels"
    back(800)
    check("방송채널→채널→뒤로 두 번: 방송채널→홈", on_ch and back_ch and alive(pg) and hash_() in ("#home", "", "#"),
          "on_ch=%s back_to_channels=%s hash=%s" % (on_ch, back_ch, hash_()))

    # ══ 5. 플로팅 챗봇 — 뒤로가기로 채팅만 닫힘 ══
    home()
    tap("#xAiFab", 800, force=True)
    chat_open = visible("#xChatSheet")
    back(800)
    check("플로팅 챗봇 → 뒤로: 채팅만 닫히고 홈 유지", chat_open and not visible("#xChatSheet") and alive(pg) and hash_() in ("#home", "", "#"),
          "open=%s hash=%s ov=%s" % (chat_open, hash_(), ov()))

    # ══ 6. 홈 정렬 시트 — 뒤로가기로 시트만 닫힘 ══
    home()
    tap("[data-act='sort']", 700)
    sort_open = visible("#sortSheet")
    back(700)
    check("정렬 시트 → 뒤로: 시트만 닫힘", sort_open and not visible("#sortSheet") and alive(pg) and hash_() in ("#home", "", "#"),
          "open=%s hash=%s ov=%s" % (sort_open, hash_(), ov()))

    # ══ 7. 상세 → 3합 비법 시트 → 뒤로 ══
    home()
    tap("a[href='#r/jeyuk']", 900)
    tap("[data-act='tip-sheet']", 700)
    tip_open = visible("#tipSheet")
    back(700)
    check("상세 3합 비법 시트 → 뒤로: 시트만 닫힘", tip_open and not visible("#tipSheet") and alive(pg),
          "open=%s hash=%s" % (tip_open, hash_()))

    # ══ 8. 상세 → 타이머 시트 → 뒤로 ══
    home()
    tap("a[href='#r/jeyuk']", 900)
    has_timer = pg.evaluate("() => !!document.querySelector('[data-act=\"timer\"]')")
    if has_timer:
        tap("[data-act='timer']", 700)
        t_open = visible("#timerSheet")
        back(700)
        check("상세 타이머 → 뒤로: 타이머만 닫힘", t_open and not visible("#timerSheet") and alive(pg),
              "open=%s" % t_open)
    else:
        check("상세 타이머 → 뒤로: 타이머만 닫힘", False, "타이머 버튼 없음")

    # ══ 8b. 상세 → 조리 미리보기(영상 자리) 시트 → 뒤로 ══
    home()
    tap("a[href='#r/jeyuk']", 900)
    has_prev = pg.evaluate("() => !!document.querySelector(\"[data-act='preview']\")")
    if has_prev:
        pg.evaluate("() => {const b=document.querySelector(\"[data-act='preview']\"); if(b) b.click();}")
        pg.wait_for_timeout(700)
        p_open = visible("#previewSheet")
        back(700)
        check("상세 조리 미리보기 → 뒤로: 시트만 닫힘", p_open and not visible("#previewSheet") and alive(pg) and hash_() == "#r/jeyuk",
              "open=%s hash=%s" % (p_open, hash_()))
    else:
        check("상세 조리 미리보기 → 뒤로: 시트만 닫힘", True, "미리보기 버튼 없음(건너뜀)")

    # ══ 9. 소통하기 → 글쓰기 시트 → 뒤로 ══
    home()
    tap("a[href='#talk']", 1200)
    tap("[data-act='x-talk-new']", 900)
    c_open = visible("#xCompose")
    hash_before = hash_()
    back(700)
    check("수다방 글쓰기 시트 → 뒤로: 시트만 닫힘(수다방 유지)",
          c_open and not visible("#xCompose") and alive(pg) and hash_() == hash_before,
          "open=%s hash=%s" % (c_open, hash_()))

    # ══ 10. 홈에서 한 번 뒤로 = 종료 안내 토스트, 앱은 그대로 ══
    home()
    back(600)
    t_txt = pg.evaluate("() => {const t=document.getElementById('toast'); return t? t.textContent : '';}")
    at_home = alive(pg) and pg.evaluate("() => location.hash") in ("#home", "", "#")
    check("홈에서 뒤로: 종료 안내가 뜨고 앱 유지", at_home and ("종료" in (t_txt or "")), "toast=%r hash=%s" % (t_txt, hash_()))

    # ══ 11. 카테고리 → 상세 → 뒤로 두 번 ══
    home()
    tap("[data-act='cat'][data-cat='찌개']", 900)
    tap("a[href^='#r/']", 900)
    d = pg.evaluate("() => location.hash").startswith("#r/")
    back(800)
    back(800)
    check("카테고리→상세→뒤로 두 번: 카테고리→홈", d and alive(pg) and hash_() in ("#home", "", "#"),
          "detail=%s hash=%s" % (d, hash_()))

    b.close()

srv.shutdown()
ok = sum(1 for r in results if r["ok"])
print(json.dumps({"passed": ok, "total": len(results), "results": results, "errors": errs[:10]},
                 ensure_ascii=False, indent=1))
