#!/usr/bin/env python3
"""v2.7.0 검수 — 390×844(DPR2) 실제 화면 캡처 + 오류/넘침 검사.
   python3 tools/v270_shot.py [--only home,share,...]
"""
import http.server, socketserver, threading, functools, os, sys, json, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

OUT = os.path.join(ROOT, "shots_v270")
os.makedirs(OUT, exist_ok=True)
W, H = 390, 844


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1].split(",")
    httpd = serve()
    base = "http://127.0.0.1:%d" % httpd.server_address[1]
    from playwright.sync_api import sync_playwright

    errors, failed, notes = [], [], []
    shots = []

    def want(k):
        return (only is None) or (k in only)

    with sync_playwright() as p:
        br = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        pg = br.new_context(viewport={"width": W, "height": H}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR",
                            user_agent="Mozilla/5.0 (Linux; Android 13; SM-G991N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Mobile Safari/537.36").new_page()
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        pg.on("requestfailed", lambda r: failed.append(r.url.split("/")[-1] + " :: " + str(r.failure)))

        def go(hash_):
            pg.goto(base + "/index.html?t=" + str(int(time.time() * 1000)) + hash_, wait_until="domcontentloaded")
            pg.wait_for_timeout(1500)

        def shot(name, full=False, clip=None):
            path = os.path.join(OUT, name + ".png")
            pg.screenshot(path=path, full_page=full, clip=clip)
            shots.append(path)

        def overflow_check(label):
            bad = pg.evaluate("""() => {
              const out = [];
              const vw = document.documentElement.clientWidth;
              document.querySelectorAll('#view *').forEach(el => {
                const cs = getComputedStyle(el);
                if (cs.display === 'none' || cs.visibility === 'hidden') return;
                const r = el.getBoundingClientRect();
                if (r.width === 0 || r.height === 0) return;
                if (r.right > vw + 1.5 || r.left < -1.5) {
                  if (cs.position === 'fixed') return;
                  // 가로 스크롤 줄(.x-chips,.x-chrow__rail) 안쪽은 넘쳐도 된다
                  let p = el.parentElement, inRail = false;
                  while (p) { if (p.classList && (p.classList.contains('x-chips') || p.classList.contains('x-chrow__rail') || p.classList.contains('x-fchips') || p.classList.contains('publist'))) { inRail = true; break; } p = p.parentElement; }
                  if (inRail) return;
                  out.push((el.className || el.tagName) + ' [' + Math.round(r.left) + ',' + Math.round(r.right) + '] ' + (el.textContent||'').slice(0,18));
                }
              });
              return out.slice(0, 12);
            }""")
            if bad:
                notes.append(label + " 넘침: " + " | ".join(bad))

        # ── 홈
        go("#home")
        if want("home"):
            shot("01_home")
            overflow_check("홈")
            # 첫 화면에 음식 사진이 보이는지
            vis = pg.evaluate("""() => {
              const img = document.querySelector('.x-ccard__img img') || document.querySelector('.card__img img');
              if (!img) return null;
              const r = img.getBoundingClientRect();
              return {top: Math.round(r.top), bottom: Math.round(r.bottom), vh: innerHeight};
            }""")
            notes.append("첫 화면 음식 카드: " + json.dumps(vis, ensure_ascii=False))
            pg.evaluate("window.scrollTo(0, 520)")
            pg.wait_for_timeout(500)
            shot("02_home_mid")
            pg.evaluate("window.scrollTo(0, 0)")

        # ── 방송채널 목록
        if want("channels"):
            go("#channels")
            shot("03_channels")
            overflow_check("채널목록")
            n = pg.evaluate("document.querySelectorAll('.x-chitem').length")
            notes.append("채널 행 수: %s" % n)

        # ── 채널 하나
        if want("channel"):
            go("#ch/pyeon")
            shot("04_channel_pyeon")
            overflow_check("편스토랑")

        # ── 공유하기
        if want("share"):
            go("#share")
            shot("05_share")
            overflow_check("공유하기")
            pg.evaluate("window.scrollTo(0, 560)")
            pg.wait_for_timeout(400)
            shot("06_share_photos")

        # ── 소통하기
        if want("talk"):
            go("#talk")
            shot("07_talk")
            overflow_check("소통하기")

        # ── AI 척척요리사
        if want("ai"):
            go("#ai")
            shot("08_ai")
            pg.click("text=손님 초대")
            pg.wait_for_timeout(150)
            pg.click("text=코스 추천받기")
            pg.wait_for_timeout(700)
            shot("09_ai_course", full=True)
            overflow_check("AI 코스")

        # ── 플로팅 챗봇
        if want("chat"):
            go("#home")
            pg.click("#xAiFab", force=True)
            pg.wait_for_timeout(400)
            pg.fill("#xChatInput2", "두부로 뭐 해?")
            pg.click("[data-act='x-chat-send2']")
            pg.wait_for_timeout(700)
            shot("10_chat")
            pg.fill("#xChatInput2", "고추장 대신?")
            pg.click("[data-act='x-chat-send2']")
            pg.wait_for_timeout(600)
            shot("11_chat2")

        # ── 레시피 상세 (지코바) + 다운로드
        if want("detail"):
            go("#r/yangnyeom-chicken")
            pg.wait_for_timeout(1200)
            shot("12_detail_chicken_top")
            pg.evaluate("""() => {
              const b = document.querySelector('.bigbtn--dl');
              if (b) b.scrollIntoView({block:'center'});
            }""")
            pg.wait_for_timeout(500)
            shot("13_detail_download_btn")
            overflow_check("상세")
            pg.click(".bigbtn--dl")
            pg.wait_for_timeout(2500)
            shot("14_dl_modal")
            # 캔버스 원본 PNG 저장
            data = pg.evaluate("() => { const c = document.querySelector('#xDlPrev img'); return c ? c.src : null; }")
            if data:
                import base64
                png = os.path.join(OUT, "infographic.png")
                open(png, "wb").write(base64.b64decode(data.split(",")[1]))
                shots.append(png)
                notes.append("인포그래픽: " + png)

        # ── 공개 레시피 다운로드 버튼 존재
        if want("pub"):
            go("#p/fs-3095")
            pg.wait_for_timeout(900)
            has = pg.evaluate("!!document.querySelector('.bigbtn--dl')")
            notes.append("공개레시피 다운로드 버튼: %s" % has)
            shot("15_pub_detail")

        br.close()

    print(json.dumps({"shots": shots, "errors": errors[:20], "failed": failed[:12], "notes": notes},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
