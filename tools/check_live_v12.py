#!/usr/bin/env python3
"""라이브 사이트 검수 — 390×844 모바일 뷰포트로 실제 gh-pages 화면을 확인한다."""
import os, sys

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

BASE = "https://g898598-cyber.github.io/samdung-3hap/"
OUT = "/workspace/apps/samdung-3hap"


def main():
    from playwright.sync_api import sync_playwright
    errors, bad = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        page = ctx.new_page()
        page.on("console", lambda m: errors.append("console " + m.type + ": " + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        page.goto(BASE, wait_until="networkidle")
        page.wait_for_timeout(2000)

        def shot(name):
            page.screenshot(path=os.path.join(OUT, "live_%s.png" % name))

        def state(label):
            d = page.evaluate("""() => ({
              title: document.title,
              sh: document.documentElement.scrollHeight,
              vh: innerHeight,
              fam: getComputedStyle(document.querySelector('.ingc') || document.body).fontFamily,
              bad: Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0).map(i => i.src),
              txt: (document.querySelector('#view') || document.body).innerText.slice(0, 120).replace(/\\n/g, ' / ')
            })""")
            bad.extend(d["bad"])
            print("%-14s %s · scrollHeight %d / %d %s · 폰트 %s" % (
                label, d["title"], d["sh"], d["vh"], "OK" if d["sh"] <= d["vh"] else "스크롤", d["fam"].split(",")[0]))
            print("   ", d["txt"])
            return d

        shot("home"); state("home")

        page.evaluate("() => location.hash = '#r/jeyuk'"); page.wait_for_timeout(900)
        shot("detail_jeyuk"); state("detail_jeyuk")

        page.evaluate("() => location.hash = '#r/kimchi-jjigae'"); page.wait_for_timeout(800)
        shot("detail_kimchi"); state("detail_kimchi")

        # 3합 비법 패널(옥주부 참고 표기 확인)
        page.evaluate("() => { const d = document.querySelectorAll('.dchip'); if (d[1]) d[1].open = true; }")
        page.wait_for_timeout(500)
        shot("detail_tips")
        names = page.evaluate("() => Array.from(document.querySelectorAll('.dchip .person')).map(e => e.innerText.trim())")
        ref = page.evaluate("() => Array.from(document.querySelectorAll('.tipbox--ref .tipbox__who')).map(e => e.innerText.trim())")
        print("3합 비법 인원:", names, "· 참고:", ref)
        page.evaluate("() => { document.querySelectorAll('.dchip').forEach(d => d.open = false); }")

        for pid, label in [("tm-53373", "pub_eggroll"), ("tm-52952", "pub_lomein"), ("fs-3095", "pub_danbobak")]:
            page.evaluate("(h) => location.hash = h", "#p/" + pid)
            page.wait_for_timeout(1200)
            shot(label); state(label)

        b.close()
    print("\n콘솔 오류:", len(errors))
    for e in errors[:10]:
        print("  ", e)
    print("깨진 이미지:", len(bad))
    for i in bad[:6]:
        print("  ", i)


if __name__ == "__main__":
    main()
