#!/usr/bin/env python3
"""라이브 검수 (390×844 DPR2)
   python3 tools/check_live_v13.py
   - 홈/상세(제육볶음)/재료/조리순서 스크린샷
   - 콘솔 오류·실패 요청·깨진 이미지 집계
"""
import json, os, sys

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

URL = "https://g898598-cyber.github.io/samdung-3hap/"
OUT = "/workspace/work/shots"

from playwright.sync_api import sync_playwright


def main():
    os.makedirs(OUT, exist_ok=True)
    errors, failed, res = [], [], {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        pg = ctx.new_page()
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        pg.on("requestfailed", lambda r: failed.append(r.url))

        pg.goto(URL, wait_until="load")
        pg.wait_for_timeout(1500)
        pg.screenshot(path=f"{OUT}/live13_home.png")

        # 아래로 스크롤해 카드 사진 더 확인
        pg.evaluate("window.scrollTo(0, 900)")
        pg.wait_for_timeout(900)
        pg.screenshot(path=f"{OUT}/live13_home_scroll.png")

        # 상세
        pg.goto(URL + "#r/jeyuk", wait_until="load")
        pg.wait_for_timeout(1400)
        pg.screenshot(path=f"{OUT}/live13_detail.png")
        res["detail_doc"] = pg.evaluate("document.documentElement.scrollHeight")
        res["ing_h"] = pg.evaluate("()=>{const e=document.querySelector('.ing4');const r=e.getBoundingClientRect();const p=document.querySelector('.dsec').getBoundingClientRect();return Math.round(p.height)}")
        res["step_h"] = pg.evaluate("()=>Math.round(document.querySelector('.dsec--steps').getBoundingClientRect().height)")
        res["ing_cols"] = pg.evaluate("()=>getComputedStyle(document.querySelector('.ing4')).gridTemplateColumns")
        res["ing_icons"] = pg.evaluate("()=>[...document.querySelectorAll('.ingi')].map(e=>e.textContent)")
        res["photos"] = pg.evaluate("""()=>{
            const out=[];
            document.querySelectorAll('img').forEach(i=>out.push({src:i.currentSrc||i.src, ok:i.complete&&i.naturalWidth>0, w:i.naturalWidth}));
            return out;
        }""")
        pg.evaluate("()=>{const e=document.querySelector('.dmore'); e.open=true;}")
        pg.wait_for_timeout(400)
        pg.screenshot(path=f"{OUT}/live13_detail_more.png", full_page=True)
        res["photo_credit"] = pg.evaluate("()=>{const e=document.querySelector('.photo-cr');return e?e.textContent:null}")

        # 홈 카드 100선 이미지 전수 확인
        pg.goto(URL, wait_until="load")
        pg.wait_for_timeout(1000)
        bad = pg.evaluate("""async ()=>{
            const d = window.APP_DATA || (window.APP && window.APP.data);
            return null;
        }""")
        b.close()

    print(json.dumps({k: v for k, v in res.items() if k != "photos"}, ensure_ascii=False, indent=1))
    bad = [x for x in res["photos"] if not x["ok"]]
    print("broken images:", len(bad), bad[:5])
    print("console errors:", len(errors), errors[:5])
    print("failed requests:", len(failed), failed[:5])


if __name__ == "__main__":
    main()
