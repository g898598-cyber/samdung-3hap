#!/usr/bin/env python3
"""라이브(v2.7.3) 검수 — 실제 GitHub Pages 화면을 390×844로 캡처하고 오류를 센다.

  python3 tools/v273_live_check.py

· 모든 주요 화면 + AI 사진으로 바꾼 레시피 6개 + 공개 레시피 + 소개
· pageerror / console error / 실패한 요청(4xx·5xx) 을 모아 0건인지 확인
· 가로 넘침(scrollWidth > 390) 0건 확인
"""
import os, time, json
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
os.environ["LD_LIBRARY_PATH"] = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", "")

OUT = "/workspace/documents/play-store-release/review_v2.7.3"
os.makedirs(OUT, exist_ok=True)
BASE = "https://g898598-cyber.github.io/samdung-3hap/"

from playwright.sync_api import sync_playwright

PAGES = [
    ("01_home", "#home"),
    ("02_channels", "#channels"),
    ("03_ch_featured", "#ch/pyeon"),
    ("04_ai_course", "#ai"),
    ("05_share", "#share"),
    ("06_talk", "#talk"),
    ("07_types", "#types"),
    ("08_about", "#about"),
    ("09_detail_jeyuk", "#r/jeyuk"),
    ("10_detail_cream", "#r/cream-wreath-dip"),
    ("11_detail_hummus", "#r/hummus-wreath-toast"),
    ("12_detail_santa", "#r/strawberry-santa"),
    ("13_public_recipe", "#p/fs-3095"),
    ("14_privacy", "privacy.html"),
]

errs, notes, overflow, badreq, shots = [], [], [], [], []

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
    pg.on("console", lambda m: errs.append("console: " + m.text[:160]) if m.type == "error" else None)
    pg.on("requestfailed", lambda r: badreq.append(r.url.split("/")[-1] + " " + str(r.failure)))
    pg.on("response", lambda r: badreq.append("%d %s" % (r.status, r.url.split("/")[-1])) if r.status >= 400 else None)

    for name, h in PAGES:
        url = (BASE + "index.html?x=%d" % int(time.time() * 1000) + h) if h.startswith("#") else (BASE + h)
        pg.goto(url, wait_until="domcontentloaded")
        pg.wait_for_timeout(1900)
        if name == "04_ai_course":
            try:
                pg.click("text=손님 초대", timeout=4000); pg.wait_for_timeout(200)
                pg.click("text=코스 추천받기", timeout=4000); pg.wait_for_timeout(900)
            except Exception as e:
                notes.append("AI 클릭 실패 " + str(e)[:80])
        info = pg.evaluate("""() => ({
            sw: document.documentElement.scrollWidth,
            cw: document.documentElement.clientWidth,
            title: document.title,
            imgs: Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src')),
            txt: (document.body.innerText || '').slice(0, 0)
        })""")
        if info["sw"] > info["cw"] + 1:
            overflow.append("%s scrollWidth=%s clientWidth=%s" % (name, info["sw"], info["cw"]))
        if info["imgs"]:
            badreq.append("%s img 깨짐: %s" % (name, info["imgs"][:3]))
        if name == "01_home":
            body = pg.evaluate("() => document.body.innerText")
            if "1,512" not in body:
                notes.append("홈에 1,512 표기 없음")
            for bad in ("추추 · 어남선생 · 뚝딱이형의 3합", "편스토랑", "최고의 요리비결", "2,298"):
                if bad in body:
                    notes.append("홈에 남은 문구: " + bad)
        path = os.path.join(OUT, name + ".png")
        pg.screenshot(path=path)
        shots.append(path)
    b.close()

print(json.dumps({"shots": len(shots), "errors": errs[:10], "bad_requests": badreq[:10],
                  "overflow": overflow, "notes": notes}, ensure_ascii=False, indent=1))
