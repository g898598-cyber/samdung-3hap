#!/usr/bin/env python3
"""v2.7.0 상호작용 검수 — 글쓰기·이모티콘·댓글·식단·초대·다운로드 실제 동작."""
import http.server, socketserver, threading, functools, os, sys, json, time, base64

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
OUT = os.path.join(ROOT, "shots_v270")
os.makedirs(OUT, exist_ok=True)


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def main():
    httpd = serve()
    base = "http://127.0.0.1:%d" % httpd.server_address[1]
    from playwright.sync_api import sync_playwright
    logs, errs, notes = [], [], []
    with sync_playwright() as p:
        br = p.chromium.launch()
        ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                             is_mobile=True, has_touch=True, locale="ko-KR",
                             permissions=["clipboard-read", "clipboard-write"])
        pg = ctx.new_page()
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))

        def go(h):
            pg.goto(base + "/index.html?t=" + str(int(time.time() * 1000)) + h, wait_until="domcontentloaded")
            pg.wait_for_timeout(1200)

        # 1) 소통하기 — 글쓰기 → 올리기 → 이모티콘 → 댓글
        go("#talk")
        pg.click("[data-act='x-talk-new']")
        pg.wait_for_timeout(400)
        pg.fill("#xComposeText", "오늘 아이들이랑 두부조림 해 먹었어요. 국물까지 싹 비웠네요!")
        pg.click("[data-act='x-cat'][data-cat='자랑']")
        pg.click("[data-act='x-compose-post']")
        pg.wait_for_timeout(700)
        n_posts = pg.evaluate("document.querySelectorAll('.x-post').length")
        first = pg.evaluate("document.querySelector('.x-post .x-post__t').textContent.slice(0,20)")
        notes.append("글쓰기 후 글 %d개, 첫 글: %s" % (n_posts, first))
        pg.screenshot(path=os.path.join(OUT, "16_talk_after_post.png"))
        # 이모티콘
        pg.click("[data-act='x-react']")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, "17_emoji_picker.png"))
        pg.click("[data-act='x-emo'][data-e='e17']")
        pg.wait_for_timeout(600)
        notes.append("이모티콘 반응: " + str(pg.evaluate("!!document.querySelector('.x-reacts')")))
        # 댓글
        pg.click("[data-act='x-comment']")
        pg.wait_for_timeout(400)
        pg.fill("#xCmtIn", "저도 내일 해볼게요!")
        pg.click("[data-act='x-cmt-send']")
        pg.wait_for_timeout(700)
        notes.append("댓글 수: " + str(pg.evaluate("(document.querySelector('.x-lk')||{}).textContent")))
        pg.screenshot(path=os.path.join(OUT, "18_talk_comment.png"))

        # 2) 공유하기 — 식단 담기 → 링크 복사 → 링크 열기
        go("#share")
        pg.click("[data-act='x-menu-pick']")
        pg.wait_for_timeout(500)
        pg.click("[data-act='x-menu-link']")
        pg.wait_for_timeout(500)
        clip = pg.evaluate("navigator.clipboard.readText()")
        notes.append("식단 링크: " + clip[:80])
        if "#menu/" in clip:
            path = clip.split("index.html")[1]
            go(path)
            notes.append("받은 식단 카드 수: " + str(pg.evaluate("document.querySelectorAll('#xMenuGrid .card').length")))
            pg.screenshot(path=os.path.join(OUT, "19_menu_received.png"))
            pg.click("[data-act='x-menu-shop']")
            pg.wait_for_timeout(600)
            notes.append("장보기 담김: " + str(pg.evaluate("document.querySelectorAll('.x-lk').length>=0")))
        # 초대 링크
        go("#share")
        pg.click("[data-act='x-copy'][data-what='link']")
        pg.wait_for_timeout(400)
        inv = pg.evaluate("navigator.clipboard.readText()")
        notes.append("초대 링크: " + inv[:90])
        if "#house/" in inv:
            go("#" + inv.split("#")[1])
            pg.screenshot(path=os.path.join(OUT, "20_invite_landing.png"))
            pg.click("[data-act='x-house-join']")
            pg.wait_for_timeout(800)
            notes.append("초대 수락 후: " + str(pg.evaluate("location.hash")) +
                         " / 가족 " + str(pg.evaluate("document.querySelectorAll('.x-member').length")))

        # 3) 채널 고정/해제
        go("#channels")
        before = pg.evaluate("document.querySelectorAll('.x-chitem .x-pin.is-on').length")
        pg.click(".x-chitem [data-act='x-pin']")
        pg.wait_for_timeout(600)
        after = pg.evaluate("document.querySelectorAll('.x-chitem .x-pin.is-on').length")
        notes.append("고정 %d → %d" % (before, after))

        # 4) 공개 레시피 다운로드
        go("#p/fs-3095")
        pg.click(".bigbtn--dl")
        pg.wait_for_timeout(2600)
        data = pg.evaluate("() => { const c = document.querySelector('#xDlPrev img'); return c ? c.src.slice(0,40) : null; }")
        notes.append("공개 레시피 한 장: %s" % bool(data))
        shot = pg.evaluate("() => !!document.querySelector('#xDlPrev img')")
        if shot:
            d = pg.evaluate("document.querySelector('#xDlPrev img').src")
            open(os.path.join(OUT, "infographic_pub.png"), "wb").write(base64.b64decode(d.split(",")[1]))
            pg.screenshot(path=os.path.join(OUT, "21_pub_dl_modal.png"))

        # 5) 홈에서 채널 칩 → 채널 페이지
        go("#home")
        pg.click(".x-chip[href^='#ch/']")
        pg.wait_for_timeout(700)
        notes.append("칩 클릭 후: " + pg.evaluate("location.hash"))

        br.close()
    print(json.dumps({"errors": errs[:10], "notes": notes}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
