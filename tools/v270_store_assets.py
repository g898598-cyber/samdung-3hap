#!/usr/bin/env python3
"""v2.7.0 플레이 스토어 그래픽 — 아이콘 512 · 피처 그래픽 1024×500 · 휴대폰 스크린샷 1080×1920.
   실제 앱 화면(390×844, DPR 2)을 띄워 캡처해 얹는다.
   python3 tools/v270_store_assets.py
"""
import http.server, socketserver, threading, functools, os, time
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "/workspace/documents/play-store-release/assets"
RAW = os.path.join(ROOT, ".tmp_store")
os.makedirs(OUT, exist_ok=True)
os.makedirs(RAW, exist_ok=True)
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

F_TITLE = os.path.join(ROOT, "assets/fonts/Pretendard-ExtraBold.woff2")
F_BOLD = os.path.join(ROOT, "assets/fonts/Pretendard-Bold.woff2")
F_MED = os.path.join(ROOT, "assets/fonts/Pretendard-Medium.woff2")
F_JUA = os.path.join(ROOT, "assets/fonts/jua-400.woff2")

SHOTS = [
    ("01_home", "집밥 2,298가지,\n한 앱에", "추추 · 어남선생 · 뚝딱이형 3합 + 방송·채널 34곳"),
    ("02_ai", "AI 척척요리사가\n코스를 골라 줘요", "메인 → 반찬·국 → 디저트까지 한 번에"),
    ("03_channels", "방송·채널 34곳을\n한 번에", "편스토랑 · 최고의 요리비결 · 자취요리신 … 홈에 고정"),
    ("04_download", "레시피를\n한 장으로 저장", "재료·순서·Tip을 인포그래픽 PNG로"),
    ("05_chat", "궁금하면\n바로 물어보세요", "재료 대체·10분 요리… 어느 화면에서든 AI"),
    ("06_share", "가족·친구와\n같이 봐요", "사진 자랑 · 식단 공유 · 초대 코드"),
    ("07_detail", "한 화면에\n재료와 순서", "1~6인분 자동 계산 · 단계 타이머"),
    ("08_talk", "삼둥이 수다방", "요리 자랑 · 고민 · 이모티콘 32종"),
]


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def capture():
    base = "http://127.0.0.1:%d" % httpd.server_address[1]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch()
        ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                             is_mobile=True, has_touch=True, locale="ko-KR")
        pg = ctx.new_page()

        def go(h, wait=1600):
            pg.goto(base + "/index.html?t=%d%s" % (int(time.time() * 1000), h), wait_until="domcontentloaded")
            pg.wait_for_timeout(wait)

        def shot(name):
            path = os.path.join(RAW, name + ".png")
            pg.screenshot(path=path)
            print("  capture", name)

        go("#home")
        shot("01_home")

        go("#ai")
        pg.click("text=손님 초대"); pg.wait_for_timeout(200)
        pg.click("text=코스 추천받기"); pg.wait_for_timeout(900)
        pg.evaluate("""() => { const c=document.querySelector('.x-course'); if(c) window.scrollTo(0, c.getBoundingClientRect().top+window.scrollY-80); }""")
        pg.wait_for_timeout(600)
        shot("02_ai")

        go("#channels")
        shot("03_channels")

        go("#p/fs-3095", 1800)
        pg.click(".bigbtn--dl"); pg.wait_for_timeout(2600)
        shot("04_download")

        go("#home")
        pg.click("#xAiFab", force=True); pg.wait_for_timeout(500)
        pg.fill("#xChatInput2", "두부로 뭐 해?"); pg.click("[data-act='x-chat-send2']"); pg.wait_for_timeout(900)
        shot("05_chat")
        pg.click("[data-act='x-chat-close']"); pg.wait_for_timeout(400)

        go("#share")
        shot("06_share")

        go("#r/jeyuk", 2000)
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(400)
        shot("07_detail")

        go("#talk")
        shot("08_talk")
        br.close()


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def compose():
    W, H = 1080, 1920
    for i, (name, title, sub) in enumerate(SHOTS, 1):
        src = Image.open(os.path.join(RAW, name + ".png")).convert("RGB")  # 780x1688
        canvas = Image.new("RGB", (W, H), (255, 250, 244))
        d = ImageDraw.Draw(canvas)
        # 부드러운 배경 띠
        d.rectangle([0, 0, W, 470], fill=(255, 243, 234))
        d.rectangle([0, 470, W, 486], fill=(241, 89, 42))
        logo = Image.open(os.path.join(ROOT, "assets/images/icon-192.png")).convert("RGBA").resize((92, 92))
        canvas.paste(logo, (76, 60), logo)
        d.text((186, 78), "삼둥3합", font=font(F_TITLE, 46), fill=(42, 26, 16))
        d.text((186, 128), "레시피천국", font=font(F_BOLD, 26), fill=(201, 66, 26))
        y = 196
        for line in title.split("\n"):
            d.text((76, y), line, font=font(F_TITLE, 62), fill=(32, 24, 18))
            y += 74
        d.text((76, y + 6), sub, font=font(F_MED, 27), fill=(120, 104, 92))
        # 앱 화면 (비율 유지, 폭 908)
        tw = 908
        th = int(src.height * tw / src.width)
        if th > H - 520:
            th = H - 520
            tw = int(src.width * th / src.height)
        im = src.resize((tw, th), Image.LANCZOS)
        x = (W - tw) // 2
        yy = H - th - 40
        # 그림자
        sh = Image.new("RGBA", (tw + 40, th + 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([20, 24, tw + 20, th + 20], 34, fill=(120, 80, 50, 60))
        canvas.paste(sh, (x - 20, yy - 16), sh)
        mask = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw, th], 30, fill=255)
        canvas.paste(im, (x, yy), mask)
        out = os.path.join(OUT, "screenshot_%02d_%s.png" % (i, name))
        canvas.save(out, "PNG", optimize=True)
        print("  shot", out)


def feature():
    W, H = 1024, 500
    canvas = Image.new("RGB", (W, H), (255, 244, 235))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, 470, H], fill=(241, 89, 42))
    logo = Image.open(os.path.join(ROOT, "assets/images/icon-192.png")).convert("RGBA").resize((120, 120))
    canvas.paste(logo, (52, 52), logo)
    d.text((52, 196), "삼둥3합", font=font(F_TITLE, 60), fill=(255, 255, 255))
    d.text((52, 268), "레시피천국", font=font(F_JUA, 40), fill=(255, 226, 180))
    d.text((52, 330), "오늘 뭐 먹지? 이걸로 끝!", font=font(F_BOLD, 30), fill=(255, 255, 255))
    d.text((52, 378), "집밥 2,298 · 방송채널 34곳 · AI 코스", font=font(F_MED, 24), fill=(255, 214, 190))
    # 오른쪽: 음식 사진 3장이 세로로 꽉 차게
    photos = ["jeyuk.jpg", "kimchi-jjigae.jpg", "yangnyeom-chicken.jpg"]
    x = 470
    cw = (W - 470) // 3 + 2
    for i, p in enumerate(photos):
        try:
            im = Image.open(os.path.join(ROOT, "assets/images", p)).convert("RGB")
            # 세로로 긴 칸에 맞춰 가운데 크롭
            tw, th = cw, H
            k = max(tw / im.width, th / im.height)
            im = im.resize((max(tw, int(im.width * k)), max(th, int(im.height * k))), Image.LANCZOS)
            l = (im.width - tw) // 2
            t = (im.height - th) // 2
            im = im.crop((l, t, l + tw, t + th))
            canvas.paste(im, (x, 0))
        except Exception:
            pass
        x += cw
    # 오른쪽 위 어두운 막을 살짝 (글씨가 없으니 아주 약하게)
    ov = Image.new("RGBA", (W - 470, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle([0, 0, W - 470, H], fill=(20, 8, 4, 26))
    canvas.paste(Image.alpha_composite(canvas.crop((470, 0, W, H)).convert("RGBA"), ov).convert("RGB"), (470, 0))
    out = os.path.join(OUT, "feature_graphic_1024x500.png")
    canvas.save(out, "PNG", optimize=True)
    print("  feature", out)


def icon():
    src = Image.open(os.path.join(ROOT, "assets/images/icon-512.png")).convert("RGB")
    src.resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, "icon_512.png"), "PNG", optimize=True)
    print("  icon 512")


if __name__ == "__main__":
    httpd = serve()
    print("capture…")
    capture()
    print("compose…")
    compose()
    feature()
    icon()
    print("done →", OUT)
