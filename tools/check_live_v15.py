#!/usr/bin/env python3
"""라이브(github.io) v1.5 검수 스크린샷 · 390x844 DPR2"""
import os, sys
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")

BASE = "https://g898598-cyber.github.io/samdung-3hap/"
SHOTS = [
  ("#home", "live_v15_home.png", False, [], None),
  ("#home", "live_v15_home_cards.png", False, [], ".section-head"),
  ("#r/dubu-jorim", "live_v15_dubu_2.png", True, [], ".dsec--steps"),
  ("#r/dubu-jorim", "live_v15_dubu_4.png", True, ['[data-act="serv"][data-d="1"]']*2, ".dsec--steps"),
  ("#r/kimchi-jjigae", "live_v15_kimchi_2.png", True, [], ".dsec"),
  ("#r/kimchi-jjigae", "live_v15_kimchi_4.png", True, ['[data-act="serv"][data-d="1"]']*2, ".dsec"),
  ("#p/fs-981", "live_v15_pub_chicken.png", False, [], ".dsec"),
  ("#home", "live_v15_cat_meat.png", False, ['[data-cat="고기"]'], ".section-head"),
  ("#home", "live_v15_search.png", False, ['[data-act="chicken"]'], ".section-head"),
  ("#r/yangnyeom-chicken", "live_v15_chicken_detail.png", True, [], None),
  ("#r/jeyuk", "live_v15_shop.png", False, ['[data-act="add-shop"]'], None),
]
def main():
    from playwright.sync_api import sync_playwright
    only = sys.argv[1] if len(sys.argv) > 1 else None
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale="ko-KR")
        page = ctx.new_page()
        errs=[]
        page.on("console", lambda m: errs.append(m.type+": "+m.text) if m.type=="error" else None)
        page.on("pageerror", lambda e: errs.append("pageerror: "+str(e)))
        for route,out,full,taps,scroll in SHOTS:
            if only and only not in out: continue
            url = BASE + "?t=" + str(os.getpid()) + route
            page.goto(url, wait_until="load")
            page.wait_for_timeout(1600)
            for t in taps:
                page.click(t); page.wait_for_timeout(250)
            if scroll and not full:
                page.evaluate("(sel)=>{const e=document.querySelector(sel); if(e) window.scrollTo(0, e.getBoundingClientRect().top+scrollY-40);}", scroll)
                page.wait_for_timeout(300)
            if full:
                page.evaluate("()=>window.scrollTo(0,0)")
                page.wait_for_timeout(200)
            path=os.path.join("/workspace/apps/samdung-3hap", out)
            page.screenshot(path=path, full_page=full)
            print("saved", out, "errors", errs[:3]); errs.clear()
        b.close()
main()
