"""라이브(v2.7.0) 검수 — 실제 GitHub Pages 화면을 390×844로 캡처."""
import os, time, json, sys
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH","/workspace/.cache/ms-playwright")
os.environ["LD_LIBRARY_PATH"]="/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu:"+os.environ.get("LD_LIBRARY_PATH","")
OUT="/workspace/documents/play-store-release/review_v2.7.0"
os.makedirs(OUT, exist_ok=True)
BASE="https://g898598-cyber.github.io/samdung-3hap/"
from playwright.sync_api import sync_playwright
errs=[]; shots=[]; notes=[]
PAGES=[("01_home","#home"),("02_channels","#channels"),("03_ch_featured","#ch/pyeon"),
       ("04_ai_course","#ai"),("05_share","#share"),("06_talk","#talk")]
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True,locale="ko-KR")
    pg=ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    pg.on("console", lambda m: errs.append("console:"+m.text[:160]) if m.type=="error" else None)
    for name,h in PAGES:
        pg.goto(BASE+"index.html?x=%d%s"%(int(time.time()*1000),h), wait_until="domcontentloaded")
        pg.wait_for_timeout(1800)
        if name=="04_ai_course":
            try:
                pg.click("text=손님 초대", timeout=4000); pg.wait_for_timeout(200)
                pg.click("text=코스 추천받기", timeout=4000); pg.wait_for_timeout(1000)
                pg.evaluate("()=>{const c=document.querySelector('.x-course'); if(c) window.scrollTo(0,c.getBoundingClientRect().top+window.scrollY-90);}")
                pg.wait_for_timeout(500)
            except Exception as e:
                notes.append("AI 클릭 실패 "+str(e)[:80])
        path=os.path.join(OUT,name+".png"); pg.screenshot(path=path); shots.append(path)
    # 상세 + 다운로드
    pg.goto(BASE+"index.html?x=%d#r/yangnyeom-chicken"%int(time.time()*1000), wait_until="domcontentloaded")
    pg.wait_for_timeout(2200)
    pg.screenshot(path=os.path.join(OUT,"07_detail.png")); shots.append(os.path.join(OUT,"07_detail.png"))
    try:
        pg.evaluate("()=>{const b=document.querySelector('.bigbtn--dl'); if(b) b.scrollIntoView({block:'center'});}")
        pg.wait_for_timeout(400)
        pg.click(".bigbtn--dl", timeout=6000); pg.wait_for_timeout(2600)
        pg.screenshot(path=os.path.join(OUT,"08_download_modal.png")); shots.append(os.path.join(OUT,"08_download_modal.png"))
        src=pg.evaluate("()=>{const c=document.querySelector('#xDlPrev img'); return c? c.src : null;}")
        if src:
            import base64
            open(os.path.join(OUT,"09_infographic.png"),"wb").write(base64.b64decode(src.split(",")[1]))
            shots.append(os.path.join(OUT,"09_infographic.png"))
    except Exception as e:
        notes.append("다운로드 실패 "+str(e)[:80])
    # 챗봇
    pg.goto(BASE+"index.html?x=%d#home"%int(time.time()*1000), wait_until="domcontentloaded"); pg.wait_for_timeout(1600)
    try:
        pg.click("#xAiFab", force=True); pg.wait_for_timeout(500)
        pg.fill("#xChatInput2","두부로 뭐 해?"); pg.click("[data-act='x-chat-send2']"); pg.wait_for_timeout(1000)
        pg.screenshot(path=os.path.join(OUT,"10_chatbot.png")); shots.append(os.path.join(OUT,"10_chatbot.png"))
    except Exception as e:
        notes.append("챗봇 실패 "+str(e)[:80])
    b.close()
print(json.dumps({"shots":shots,"errors":errs[:8],"notes":notes}, ensure_ascii=False, indent=1))
