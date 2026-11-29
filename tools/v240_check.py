#!/usr/bin/env python3
"""v2.4.0 검수 — 카드 썸네일 글자가 잘리거나 겹치는 곳이 있는지 전수 측정 + 스크롤 스크린샷."""
import http.server, os, socketserver, sys, threading, functools, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
OUT = os.path.join(ROOT, "shots_v240")


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


MEASURE = """() => {
  const out = [];
  document.querySelectorAll('.card').forEach(c => {
    const img = c.querySelector('.card__img');
    const hook = c.querySelector('.card__hook');
    const dish = c.querySelector('.card__dish');
    if (!img || !hook) return;
    const ir = img.getBoundingClientRect();
    const hr = hook.getBoundingClientRect();
    const dr = dish ? dish.getBoundingClientRect() : null;
    const name = (c.querySelector('.card__meta')||{}).textContent || '';
    const problems = [];
    if (hr.left < ir.left - 1 || hr.right > ir.right + 1) problems.push('hook-h');
    if (hr.top < ir.top - 1 || hr.bottom > ir.bottom + 1) problems.push('hook-v');
    if (dr && (dr.right > ir.right + 1 || dr.left < ir.left - 1)) problems.push('dish-h');
    if (dr && hr.bottom > dr.top + 1) problems.push('overlap');
    if (problems.length) out.push({t: hook.textContent, p: problems, h: Math.round(hr.height), m: name.slice(0,30)});
  });
  return out;
}"""


def main():
    W = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 390
    httpd = serve()
    port = httpd.server_address[1]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": W, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{port}/index.html#home", wait_until="load")
        page.wait_for_timeout(1200)
        bad_all = {}
        for cat in ["전체", "메인요리", "면", "꿀팁", "비법소스", "밥", "반찬", "디저트"]:
            page.click(f'[data-act="cat"][data-cat="{cat}"]')
            page.wait_for_timeout(500)
            # 화면을 끝까지 훑어 lazy 이미지를 모두 불러오게 한다
            for _ in range(12):
                page.mouse.wheel(0, 700)
                page.wait_for_timeout(120)
            page.wait_for_timeout(400)
            bad = page.evaluate(MEASURE)
            if bad:
                bad_all[cat] = bad
            print(cat, "문제 카드:", len(bad), bad[:4])
        print("TOTAL", json.dumps(bad_all, ensure_ascii=False)[:800])

        # 메인요리 그리드 — 새로 넣은 요리가 보이도록 스크롤하며 3장
        page.evaluate("window.scrollTo(0,0)")
        page.click('[data-act="cat"][data-cat="메인요리"]')
        page.wait_for_timeout(600)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        for i, y in enumerate([1500, 2600, 3700]):
            page.evaluate(f"window.scrollTo(0,{y})")
            page.wait_for_timeout(700)
            page.screenshot(path=f"{OUT}/{W}_main_scroll{i}.png")
        # 면 카테고리
        page.click('[data-act="cat"][data-cat="면"]')
        page.wait_for_timeout(600)
        page.evaluate("window.scrollTo(0, 700)")
        page.wait_for_timeout(700)
        page.screenshot(path=f"{OUT}/{W}_myeon.png")
        ctx.close()
        b.close()


if __name__ == "__main__":
    main()
