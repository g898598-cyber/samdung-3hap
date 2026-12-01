import http.server, socketserver, threading, functools, os, time, json
ROOT = "/workspace/work/samdung-3hap-git"
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH","/workspace/.cache/ms-playwright")
os.environ["LD_LIBRARY_PATH"]="/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu:"+os.environ.get("LD_LIBRARY_PATH","")
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
socketserver.TCPServer.allow_reuse_address=True
httpd=socketserver.TCPServer(("127.0.0.1",0),h)
threading.Thread(target=httpd.serve_forever,daemon=True).start()
base="http://127.0.0.1:%d"%httpd.server_address[1]
OUT=ROOT+"/shots_v270"
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for (w,hh,tag) in [(360,680,'small'),(390,844,'std')]:
        pg=b.new_context(viewport={"width":w,"height":hh},device_scale_factor=2,is_mobile=True,has_touch=True,locale="ko-KR").new_page()
        errs=[]
        pg.on("pageerror",lambda e: errs.append(str(e)))
        pg.goto(base+"/index.html?t=%d#home"%int(time.time()*1000),wait_until="domcontentloaded"); pg.wait_for_timeout(1200)
        pg.click("#scaleToggle"); pg.wait_for_timeout(700)
        pg.screenshot(path=OUT+"/22_home_large_%s.png"%tag)
        bad=pg.evaluate("""() => {
          const vw=document.documentElement.clientWidth, out=[];
          document.querySelectorAll('#view *').forEach(el=>{
            const cs=getComputedStyle(el); if(cs.display==='none'||cs.visibility==='hidden')return;
            const r=el.getBoundingClientRect(); if(!r.width||!r.height)return;
            if(r.right>vw+1.5){ let p=el.parentElement,inRail=false;
              while(p){ if(p.classList&&(p.classList.contains('x-chips')||p.classList.contains('x-chrow__rail')||p.classList.contains('x-fchips'))){inRail=true;break;} p=p.parentElement;}
              if(!inRail) out.push((el.className||el.tagName)+' '+Math.round(r.right)); } });
          return out.slice(0,8);
        }""")
        print(tag,'overflow:',bad,'errors:',errs[:3])
        pg.close()
    pg=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True).new_page()
    pg.goto(base+"/index.html?t=%d#home"%int(time.time()*1000),wait_until="domcontentloaded"); pg.wait_for_timeout(1000)
    pg.click("#xAiFab",force=True); pg.wait_for_timeout(400)
    pg.fill("#xChatInput2","10분 요리"); pg.click("[data-act='x-chat-send2']"); pg.wait_for_timeout(700)
    pg.screenshot(path=OUT+"/23_chat_10min.png")
    pg.click(".x-chatrecs a"); pg.wait_for_timeout(1000)
    print("레시피 이동 후 hash:",pg.evaluate("location.hash"),"시트열림:",pg.evaluate("!document.getElementById('xChatSheet').hidden"))
    # 방송채널 검색
    pg.goto(base+"/index.html?t=%d#channels"%int(time.time()*1000),wait_until="domcontentloaded"); pg.wait_for_timeout(1000)
    pg.fill("#xChQ","김치"); pg.wait_for_timeout(700)
    print("검색 결과 채널:",pg.evaluate("Array.from(document.querySelectorAll('.x-chitem__t b')).map(e=>e.textContent)"))
    b.close()
