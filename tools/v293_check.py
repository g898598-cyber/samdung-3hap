#!/usr/bin/env python3
"""v2.9.3 검수 — 에어프라이어 계란빵·원팬 오무라이스 화면(390x844) 확인"""
import http.server, socketserver, threading, functools, os, json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH","/workspace/.cache/ms-playwright")
_deps="/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps): os.environ["LD_LIBRARY_PATH"]=_deps+":"+os.environ.get("LD_LIBRARY_PATH","")
OUT=os.path.join(ROOT,"shots_v293"); os.makedirs(OUT,exist_ok=True)

def serve():
    h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
    socketserver.TCPServer.allow_reuse_address=True
    s=socketserver.TCPServer(("127.0.0.1",0),h)
    threading.Thread(target=s.serve_forever,daemon=True).start(); return s

srv=serve(); port=srv.server_address[1]; base=f"http://127.0.0.1:{port}/"
from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True,locale="ko-KR")
    def newpage(route):
        pg=ctx.new_page()
        pg.on("console", lambda m: errs.append(m.type+": "+m.text) if m.type=="error" else None)
        pg.on("pageerror", lambda e: errs.append("pageerror: "+str(e)))
        pg.goto(base+"#"+route.lstrip("#"), wait_until="load"); pg.wait_for_timeout(1100)
        return pg

    pg=newpage(""); pg.screenshot(path=os.path.join(OUT,"home.png")); print("home title:",pg.title()); pg.close()

    pg=newpage("search")
    try:
        inp=pg.locator("input[type=search], #q, .search input").first
        inp.fill("계란빵"); inp.press("Enter"); pg.wait_for_timeout(1000)
        pg.screenshot(path=os.path.join(OUT,"search-ppang.png"))
        print("search hit:", pg.locator("text=에어프라이어 계란빵").count()>0)
    except Exception as e: print("search err",e)
    pg.close()

    for rid,tag in (("airfryer-gyeranppang","ppang"),("one-pan-omurice","omu")):
        pg=newpage("r/"+rid)
        pg.screenshot(path=os.path.join(OUT,f"detail-{tag}-top.png"))
        pg.screenshot(path=os.path.join(OUT,f"detail-{tag}-full.png"), full_page=True)
        info=pg.evaluate("""()=>{
          const t=document.querySelector('.tc3__title'); const p=document.querySelectorAll('.tc3__steps li');
          const pw=document.querySelectorAll('.tc3__p'); const cr=document.querySelector('.tc3__cr');
          return {title:t?t.innerText.replace(/\\n/g,' '):null, steps:p.length, powers:pw.length,
                  powersText:[...document.querySelectorAll('.tc3__p')].map(e=>e.innerText.replace(/\\n/g,' ')),
                  credit:cr?cr.innerText:null};
        }""")
        print(tag, json.dumps(info,ensure_ascii=False))
        pg.evaluate("()=>{const e=document.querySelector('.tc3__foot'); if(e) e.scrollIntoView({block:'end'});}")
        pg.wait_for_timeout(400); pg.screenshot(path=os.path.join(OUT,f"detail-{tag}-bottom.png"))
        pg.close()

    # 홈 → 카드 클릭 → 상세 → 뒤로
    pg=newpage("")
    pg.locator(".card__body").first.click(); pg.wait_for_timeout(800)
    u1=pg.url; pg.screenshot(path=os.path.join(OUT,"nav-detail.png"))
    pg.locator(".dtop .circle-btn").first.click(); pg.wait_for_timeout(700)
    print("nav:",u1,"->",pg.url)
    pg.screenshot(path=os.path.join(OUT,"back-to-home.png")); pg.close()
    b.close()
srv.shutdown()
print("errors:", errs[:8])
