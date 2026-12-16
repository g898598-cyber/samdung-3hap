#!/usr/bin/env python3
"""v2.9.5 라이브 검수 — 실제 배포 주소를 390x844로 열어 3장 캡처 + 항목 확인"""
import os, json, sys
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
from playwright.sync_api import sync_playwright

BASE = "https://g898598-cyber.github.io/samdung-3hap/"
DL = "/workspace/downloads"
os.makedirs(DL, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BASE, wait_until="load", timeout=90000)
    pg.wait_for_timeout(2600)
    pg.screenshot(path=os.path.join(DL, "삼둥3합_개편_홈화면.png"))

    home = pg.evaluate("""() => ({
      big: [...document.querySelectorAll('.pquick__b')].map(e => e.innerText.replace(/\\n/g,' ').trim()),
      main: (document.querySelector('.pmain')||{}).innerText,
      tabs: [...document.querySelectorAll('.ptab')].map(e => e.innerText.trim()),
      duo: [...document.querySelectorAll('.duo__c')].map(e => ({t:e.innerText.replace(/\\n/g,' ').trim(),
            yt:(e.querySelector('.duo__ph')||{}).href, play: !!e.querySelector('.duo__play')})),
      fab: (document.getElementById('xAiFab')||{}).innerText,
      dark: document.querySelectorAll('.card__pop, .phero__shade').length,
      quick20: [...document.querySelectorAll('.pquick__b, .pmain')].filter(e=>/20분/.test(e.innerText)).length,
      css: [...document.styleSheets].map(s=>s.href).filter(Boolean)
    })""")
    print("HOME", json.dumps(home, ensure_ascii=False, indent=1))

    # 주방 꿀팁
    pg.locator('.pquick__b[data-cat="꿀팁"]').click()
    pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(DL, "삼둥3합_개편_주방꿀팁.png"))
    tips = pg.evaluate("""() => ({cards: document.querySelectorAll('.card--tip').length,
        darkOverlays: document.querySelectorAll('.card--tip .card__pop').length,
        brightness: (()=>{const im=document.querySelector('.card--tip img');
            return im?getComputedStyle(im).filter:null})(),
        first: (document.querySelector('.card--tip')||{}).innerText})""")
    print("TIPS", json.dumps(tips, ensure_ascii=False))

    # 비법소스
    pg.locator('.ptab[data-cat="비법소스"]').click()
    pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(DL, "삼둥3합_개편_비법소스.png"))
    sauce = pg.evaluate("""() => ({cards: document.querySelectorAll('.card--sauce').length,
        names: [...document.querySelectorAll('.sauce__nm')].slice(0,9).map(e=>e.innerText),
        dark: document.querySelectorAll('.card--sauce .card__pop').length})""")
    print("SAUCE", json.dumps(sauce, ensure_ascii=False))

    # 코스 추천 bot 버튼 → AI 코스 화면
    pg.goto(BASE, wait_until="load"); pg.wait_for_timeout(1800)
    pg.locator("#xAiFab").click(force=True); pg.wait_for_timeout(1500)
    print("FAB ->", pg.url, "| heading:", pg.evaluate("()=>(document.querySelector('.x-top h1')||{}).innerText"))
    pg.screenshot(path=os.path.join(DL, "삼둥3합_개편_코스추천.png"))

    # 회귀: 검색·찜 카드에는 소스 글씨가 붙지 않아야 한다
    pg.goto(BASE, wait_until="load"); pg.wait_for_timeout(1800)
    pg.locator('#q').fill("김치"); pg.wait_for_timeout(1200)
    print("SEARCH sauce overlay:", pg.evaluate("()=>document.querySelectorAll('.sauce__nm').length"),
          "cards:", pg.evaluate("()=>document.querySelectorAll('#resultArea .card').length"))
    print("errors:", errs[:5])
    b.close()
