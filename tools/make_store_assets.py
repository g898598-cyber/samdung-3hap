#!/usr/bin/env python3
"""구글 플레이스토어 등록용 그래픽 에셋 생성.

  python3 tools/make_store_assets.py

결과 → /workspace/documents/play-store-release/assets/
  icon_512.png                   512x512  (32-bit PNG, 풀블리드)
  feature_graphic_1024x500.png   1024x500 (로고·실제 음식 사진·핵심 카피)
  screenshot_01_home.png …       1080x1920 (상단 카피 배너 + 실제 앱 화면)

앱 화면은 실제 앱(v1.3)을 360 CSS px 폭 · DPR 2.5 로 띄워 900x1520 픽셀로 캡처한 뒤,
1080x1920 캔버스에 그대로 얹는다(재확대 없음).
"""
import http.server, socketserver, threading, functools, os, sys, shutil, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = "/workspace/documents/play-store-release/assets"
RAW_DIR = "/workspace/.tmp/store_raw"  # 실제 파일은 앱 루트 .store_tmp/raw 에 둔다(서버가 서빙)
TMP_DIR = os.path.join(ROOT, ".store_tmp")
TITLE_FONT = "assets/fonts/Pretendard-ExtraBold.woff2"
BOLD_FONT = "assets/fonts/Pretendard-Bold.woff2"
MED_FONT = "assets/fonts/Pretendard-Medium.woff2"

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

CSS_W, CSS_H, DPR = 390, 658, 2.5          # → 975 x 1645 px (912 폭으로 축소해 얹는다)
SHOTS = [
    # (파일명, 배너 제목, 배너 부제, 앱 캡처 이름)
    ("screenshot_01_home.png", "집밥 2,020가지,<br>한 앱에", "추추 · 어남선생 · 뚝딱이형 · 옥주부의 3합 레시피", "home"),
    ("screenshot_02_servings.png", "1~6인분,<br>누르면 바로 계산", "요리명 옆 인분 버튼 하나로 재료 양이 바뀝니다", "detail"),
    ("screenshot_03_timer.png", "단계마다<br>타이머 한 번에", "조리 순서의 시계를 누르면 그 단계 시간이 바로 시작", "steps"),
    ("screenshot_04_search.png", "없는 요리도<br>4인 영상으로", "찾는 요리가 없으면 추추·어남선생·뚝딱이형 원본영상으로", "search"),
    ("screenshot_05_shopping.png", "장보기 목록<br>한 번에 정리", "담은 재료를 레시피별로 모아 체크하며 장 보세요", "shop"),
    ("screenshot_06_large_text.png", "큰 글씨 모드로<br>더 편하게", "부모님도 읽기 편한 큰 글씨 화면", "large"),
]


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


NO_BLUR = """
document.addEventListener('DOMContentLoaded', () => {
  const st = document.createElement('style');
  st.textContent = '#appbar,#tabbar,.shop-bar{backdrop-filter:none!important;-webkit-backdrop-filter:none!important}';
  document.head.appendChild(st);
});
"""


def capture_app(page, base):
    """실제 앱 화면 → 975x1645 PNG (헤드리스에서 흐림 배경이 남는 것을 막는다)"""
    page.add_init_script(NO_BLUR)
    page.goto(base + "/index.html#home", wait_until="load")
    page.wait_for_timeout(1200)

    def settle_scroll(js, n=2):
        for _ in range(n):
            page.evaluate(js)
            page.wait_for_timeout(600)

    def shot(name):
        path = os.path.join(RAW_DIR, name + ".png")
        page.screenshot(path=path)
        from PIL import Image
        im = Image.open(path)
        print("  capture", name, im.size)
        return path

    page.wait_for_selector(".card", timeout=15000)
    shot("home")


    # 상세(제육볶음) — 인분/재료 4칸
    page.goto(base + "/index.html#r/jeyuk", wait_until="load")
    page.wait_for_timeout(1200)
    page.evaluate("window.scrollTo(0,0)")
    page.wait_for_timeout(300)
    shot("detail")

    # 조리 순서
    settle_scroll("""() => {
        const s = document.querySelector('.dsec--steps');
        const h = document.querySelector('.dtop');
        const hh = h ? h.getBoundingClientRect().height : 64;
        if (s) window.scrollTo(0, s.getBoundingClientRect().top + window.scrollY - hh - 10);
        return window.scrollY;
    }""")
    shot("steps")

    # 장보기: 세 레시피 재료 담기
    for rid in ["jeyuk", "kimchi-jjigae", "doenjang-jjigae"]:
        page.goto(base + "/index.html#r/" + rid, wait_until="load")
        page.wait_for_timeout(900)
        try:
            page.locator('[data-act="add-shop"]').first.click(timeout=5000)
            page.wait_for_timeout(400)
        except Exception as e:
            print("  shop add 실패", rid, str(e)[:120])
    page.goto(base + "/index.html#shop", wait_until="load")
    page.wait_for_timeout(2600)   # '장보기에 담았어요' 토스트가 사라질 때까지
    settle_scroll("() => { window.scrollTo(0,0); return window.scrollY; }")
    # 두 항목 체크 표시
    for i in range(2):
        try:
            page.locator('[data-act="shop-toggle"]').nth(i).click()
            page.wait_for_timeout(200)
        except Exception:
            pass
    shot("shop")

    # 검색 — 없는 요리(감바스) → 4인 원본영상 카드
    page.goto(base + "/index.html#home", wait_until="load")
    page.wait_for_timeout(1200)
    f = page.locator("#searchBox")
    f.click()
    f.type("감바스", delay=60)
    page.wait_for_timeout(1000)
    shot("search")

    # 큰 글씨 모드 — 홈에서 켜고 상세 화면을 큰 글씨로
    page.goto(base + "/index.html#home", wait_until="load")
    page.wait_for_timeout(1000)
    page.click("#scaleToggle")
    page.wait_for_timeout(3200)
    page.goto(base + "/index.html#r/kimchi-jjigae", wait_until="load")
    page.wait_for_timeout(1500)
    settle_scroll("() => { window.scrollTo(0,0); return window.scrollY; }")
    shot("large")


def write_screenshot_html(name, title, sub, img_rel):
    html = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<style>
@font-face{{font-family:PT;src:url('/{TITLE_FONT}') format('woff2');font-weight:800}}
@font-face{{font-family:PT;src:url('/{BOLD_FONT}') format('woff2');font-weight:700}}
@font-face{{font-family:PT;src:url('/{MED_FONT}') format('woff2');font-weight:500}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden}}
body{{font-family:PT,'Noto Sans KR',sans-serif;-webkit-font-smoothing:antialiased;
  background:linear-gradient(168deg,#FFF3EA 0%,#FDF7F2 38%,#F7F5F1 62%,#FDEDE3 100%);position:relative}}
.glow{{position:absolute;left:-220px;top:-260px;width:900px;height:900px;border-radius:50%;
  background:radial-gradient(circle,rgba(241,89,42,.20),rgba(241,89,42,0) 66%)}}
.glow2{{position:absolute;right:-260px;bottom:-180px;width:820px;height:820px;border-radius:50%;
  background:radial-gradient(circle,rgba(241,89,42,.13),rgba(241,89,42,0) 68%)}}
.brand{{position:absolute;left:84px;top:78px;display:flex;align-items:center;gap:18px}}
.brand img{{width:76px;height:76px;border-radius:22px;box-shadow:0 8px 22px rgba(200,66,20,.28)}}
.brand span{{font-weight:800;font-size:40px;letter-spacing:-.03em;color:#221C17}}
.brand span em{{font-style:normal;color:#F1592A}}
.title{{position:absolute;left:84px;top:192px;width:912px;font-weight:800;font-size:66px;line-height:1.24;
  letter-spacing:-.035em;color:#221C17}}
.sub{{position:absolute;left:86px;top:392px;width:912px;font-weight:500;font-size:33px;line-height:1.42;
  color:#6E6155;letter-spacing:-.02em}}
.phone{{position:absolute;left:84px;top:500px;width:912px;height:1532px;border-radius:44px;overflow:hidden;
  background:#F7F5F1;border:1px solid rgba(34,28,23,.10);
  box-shadow:0 30px 70px rgba(80,40,20,.20),0 6px 16px rgba(80,40,20,.10)}}
.phone img{{display:block;width:912px;height:auto}}
.rule{{position:absolute;left:84px;top:378px;width:96px;height:8px;border-radius:4px;background:#F1592A}}
</style></head><body>
<div class="glow"></div><div class="glow2"></div>
<div class="brand"><img src="/assets/images/icon-192.png"><span>삼둥이의<em>3합</em></span></div>
<div class="title">{title}</div><div class="rule"></div>
<div class="sub">{sub}</div>
<div class="phone"><img src="{img_rel}"></div>
</body></html>"""
    p = os.path.join(TMP_DIR, name.replace(".png", ".html"))
    with open(p, "w") as f:
        f.write(html)
    return p


def write_feature_html():
    html = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<style>
@font-face{{font-family:PT;src:url('/{TITLE_FONT}') format('woff2');font-weight:800}}
@font-face{{font-family:PT;src:url('/{BOLD_FONT}') format('woff2');font-weight:700}}
@font-face{{font-family:PT;src:url('/{MED_FONT}') format('woff2');font-weight:500}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1024px;height:500px;overflow:hidden}}
body{{font-family:PT,'Noto Sans KR',sans-serif;position:relative;background:#1B120C;-webkit-font-smoothing:antialiased}}
.photo{{position:absolute;left:566px;top:0;width:458px;height:500px;
  background:url('/assets/images/jeyuk.jpg') center/cover no-repeat}}
.fade{{position:absolute;left:566px;top:0;width:300px;height:500px;
  background:linear-gradient(90deg,#1B120C 0%,rgba(27,18,12,.92) 34%,rgba(27,18,12,.55) 66%,rgba(27,18,12,0) 100%)}}
.glow{{position:absolute;left:-160px;top:-180px;width:700px;height:700px;border-radius:50%;
  background:radial-gradient(circle,rgba(241,89,42,.22),rgba(241,89,42,0) 68%)}}
.row{{position:absolute;left:52px;top:40px;display:flex;align-items:center;gap:14px}}
.row img{{width:54px;height:54px;border-radius:15px;box-shadow:0 8px 22px rgba(0,0,0,.4)}}
.row .wm{{font-weight:800;font-size:30px;color:#fff;letter-spacing:-.03em}}
.row .wm em{{font-style:normal;color:#FF8A4C}}
h1{{position:absolute;left:50px;top:116px;font-weight:800;font-size:56px;line-height:1.2;letter-spacing:-.045em;color:#fff}}
h1 b{{color:#FF9257}}
.sub{{position:absolute;left:53px;top:262px;font-weight:500;font-size:20px;color:#E9DDD3;letter-spacing:-.02em}}
.chips{{position:absolute;left:53px;top:308px;display:flex;gap:9px}}
.chip{{font-weight:700;font-size:16px;color:#FFD9C6;border:1.5px solid rgba(255,138,76,.5);
  background:rgba(241,89,42,.15);border-radius:999px;padding:9px 15px;letter-spacing:-.01em}}
.bar{{position:absolute;left:53px;top:398px;width:112px;height:7px;border-radius:4px;background:#F1592A}}
</style></head><body>
<div class="glow"></div>
<div class="photo"></div><div class="fade"></div>
<div class="row"><img src="/assets/images/icon-192.png"><div class="wm">삼둥이의<em>3합</em></div></div>
<h1>집밥 <b>2,020가지</b>,<br>세 사람의 3합 레시피</h1>
<div class="sub">추추 · 어남선생 · 뚝딱이형 · 옥주부</div>
<div class="chips"><div class="chip">1~6인분 자동 계산</div><div class="chip">단계별 타이머</div><div class="chip">장보기 목록</div></div>
<div class="bar"></div>
</body></html>"""
    p = os.path.join(TMP_DIR, "feature_graphic.html")
    with open(p, "w") as f:
        f.write(html)
    return p


def make_icon():
    """앱 아이콘(그릇+김)만 떼어 풀블리드 512 PNG로 다시 그린다.
    원본의 둥근 모서리·흰 여백은 플레이스토어가 직접 깎으므로 넣지 않는다."""
    from PIL import Image, ImageDraw, ImageFilter
    src = Image.open(os.path.join(ROOT, "assets/images/icon-512.png")).convert("RGB")
    w, h = src.size
    px = src.load()
    # 1) 흰색 마스크 (그릇·김)
    white = Image.new("L", (w, h), 0)
    wp = white.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r > 170 and g > 170 and b > 170:
                wp[x, y] = 255
    # 2) 모서리에서 이어진 흰색(배경) 지우기
    for corner in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if wp[corner] == 255:
            ImageDraw.floodfill(white, corner, 0, thresh=38)
    bbox = white.getbbox()
    art = white.crop(bbox)
    # 3) 오렌지 바탕 + 가운데 흰 그림
    W = 512
    bg = Image.new("RGB", (W, W))
    top, bot = (243, 97, 45), (232, 78, 32)
    d = ImageDraw.Draw(bg)
    for y in range(W):
        t = y / (W - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    scale = 0.86
    nw = int(art.width * scale)
    nh = int(art.height * scale)
    art = art.resize((nw, nh), Image.LANCZOS)
    mask = Image.new("L", (W, W), 0)
    mask.paste(art, ((W - nw) // 2, (W - nh) // 2))
    mask = mask.filter(ImageFilter.SMOOTH)
    out = bg.copy()
    white_layer = Image.new("RGB", (W, W), (255, 255, 255))
    out.paste(white_layer, (0, 0), mask)
    out = out.convert("RGBA")
    pth = os.path.join(OUT_DIR, "icon_512.png")
    out.save(pth, "PNG", optimize=True)
    print("  icon", out.size, out.mode, os.path.getsize(pth) // 1024, "KB")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    global RAW_DIR
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(TMP_DIR, exist_ok=True)
    RAW_DIR = os.path.join(TMP_DIR, "raw")
    os.makedirs(RAW_DIR, exist_ok=True)
    httpd = serve()
    base = "http://127.0.0.1:%d" % httpd.server_address[1]

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": CSS_W, "height": CSS_H}, device_scale_factor=DPR,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        page = ctx.new_page()
        errs = []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append(str(e)))
        print("앱 화면 캡처…")
        capture_app(page, base)
        print("  콘솔 오류:", errs or "없음")
        ctx.close()

        # 1080x1920 스크린샷
        print("스토어 스크린샷 합성…")
        ctx2 = b.new_context(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg = ctx2.new_page()
        for fname, title, sub, cap in SHOTS:
            rel = "/.store_tmp/raw/" + cap + ".png"
            html = write_screenshot_html(fname, title, sub, rel)
            pg.goto(base + "/.store_tmp/" + os.path.basename(html), wait_until="networkidle")
            pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(OUT_DIR, fname))
            print("  ", fname)
        # 피처 그래픽
        fh = write_feature_html()
        pg.set_viewport_size({"width": 1024, "height": 500})
        pg.goto(base + "/.store_tmp/" + os.path.basename(fh), wait_until="networkidle")
        pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT_DIR, "feature_graphic_1024x500.png"))
        print("   feature_graphic_1024x500.png")
        b.close()
    httpd.shutdown()

    make_icon()
    for f in sorted(os.listdir(OUT_DIR)):
        fp = os.path.join(OUT_DIR, f)
        from PIL import Image
        im = Image.open(fp)
        print(f, im.size, im.mode, round(os.path.getsize(fp) / 1024), "KB")


if __name__ == "__main__":
    sys.exit(main())
