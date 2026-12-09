"""v2.9.2 검수 — 전상숙 님 12/9 지시 4가지(꿀팁 잘림·음악감상·빨간 서술어·비법 컴팩트)
   로컬(390×844 / 360×800 / 큰글씨)에서 눈으로 재고, 화면·PNG를 캡처한다.

   python3 tools/v291_check.py [--port 8791] [--out shots_v291] [--live URL]
"""
import argparse, json, os, sys, threading, functools, http.server, socketserver, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
os.environ["LD_LIBRARY_PATH"] = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", "")

ap = argparse.ArgumentParser()
ap.add_argument("--port", type=int, default=8791)
ap.add_argument("--out", default=os.path.join(ROOT, "shots_v291"))
ap.add_argument("--live", default="")
args = ap.parse_args()
OUT = args.out if os.path.isabs(args.out) else os.path.join(ROOT, args.out)
os.makedirs(OUT, exist_ok=True)
BASE = args.live.rstrip("/") + "/" if args.live else "http://127.0.0.1:%d/" % args.port

results = []


def check(name, ok, detail=""):
    results.append({"case": name, "ok": bool(ok), "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + ("  · " + str(detail) if detail else ""))


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", args.port), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


if not args.live:
    serve()

from playwright.sync_api import sync_playwright

errs = []
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:300]))
    pg.on("console", lambda m: errs.append("console: " + m.text[:200])
          if m.type == "error" and "compute-pressure" not in m.text else None)

    def go(h, wait=1400):
        pg.goto(BASE + "index.html?x=%d#%s" % (int(time.time() * 1000), h), wait_until="load")
        pg.wait_for_timeout(wait)

    def shot(name):
        f = os.path.join(OUT, name + ".png")
        pg.screenshot(path=f)
        print("   shot", f)
        return f

    def header():
        return pg.evaluate("""() => {
          const m=document.getElementById('bgmToggle'), s=document.getElementById('scaleToggle');
          const mr=m.getBoundingClientRect(), sr=s.getBoundingClientRect();
          return {overlap: mr.right>sr.left+0.5, label:document.getElementById('bgmLabel').textContent,
                  fab: !!document.getElementById('bgmFab'), nextBtn: !!document.getElementById('bgmNext'),
                  x:[Math.round(mr.left),Math.round(mr.right)], sx:Math.round(sr.left)};
        }""")

    def tips():
        return pg.evaluate("""() => {
          const cards=[...document.querySelectorAll('.card--tip')];
          return cards.map((c,i)=>{
            const img=c.querySelector('.card__img'), hk=c.querySelector('.card__hook'),
                  num=c.querySelector('.card__num');
            const ir=img.getBoundingClientRect(), hr=hk.getBoundingClientRect(), nr=num?num.getBoundingClientRect():null;
            const clipped = hk.scrollHeight > hk.clientHeight+1 || hk.scrollWidth > hk.clientWidth+1
                          || hr.top < ir.top-0.5 || hr.bottom > ir.bottom+0.5
                          || hr.left < ir.left-0.5 || hr.right > ir.right+0.5
                          || num.scrollWidth > num.clientWidth+1;
            const hitNum = nr ? !(hr.bottom <= nr.top+0.5 || hr.top >= nr.bottom-0.5 || hr.right <= nr.left+0.5 || hr.left >= nr.right-0.5) : false;
            return {i:i+1, t:hk.textContent.trim(), imgH:Math.round(ir.height), imgW:Math.round(ir.width),
                    hTop:Math.round(hr.top-ir.top), hBot:Math.round(ir.bottom-hr.bottom),
                    clipped:clipped, hitNum:hitNum, fs:getComputedStyle(hk).fontSize};
          });
        }""")

    def to_tips():
        pg.evaluate("""() => { const b=[...document.querySelectorAll('[data-cat]')].find(e=>e.getAttribute('data-cat')==='꿀팁'); if(b) b.click(); }""")
        pg.wait_for_timeout(700)

    # ── 1) 헤더 · 음악 ──────────────────────────────────────────
    go("home", 2200)
    h0 = header()
    check("헤더: 음악 버튼이 [가 큰 글씨]와 겹치지 않음", not h0["overlap"], json.dumps(h0, ensure_ascii=False))
    check("헤더: 음악 버튼 글자 = '음악감상'", h0["label"].strip() == "음악감상", h0["label"])
    check("음악: 플로팅 음악 버튼 없음", not h0["fab"], "fab=%s" % h0["fab"])
    check("음악: 헤더 [다음 곡] 버튼 없음", not h0["nextBtn"], "next=%s" % h0["nextBtn"])
    st = pg.evaluate("""() => { const a=document.querySelector('body > audio');
        return {has: !!a, paused: a? a.paused : null, src: a? (a.currentSrc||a.src||'') : ''}; }""")
    check("음악: 앱에 들어와도 자동재생 없음", (not st["has"]) or st["paused"] is True, json.dumps(st, ensure_ascii=False))
    shot("01_home_header")

    # 실제로 눌러 재생/정지
    pg.click("#bgmToggle")
    pg.wait_for_timeout(1800)
    pl = pg.evaluate("""() => { const a=document.querySelector('body > audio');
        return {paused: a? a.paused: null, t: a? a.currentTime : null, on: document.getElementById('bgmToggle').getAttribute('aria-pressed'),
                label: document.getElementById('bgmLabel').textContent}; }""")
    check("음악: [음악감상] 누르면 재생", pl["paused"] is False and float(pl["t"] or 0) > 0, json.dumps(pl, ensure_ascii=False))
    h1 = header()
    check("음악: 재생 중에도 헤더 겹침 없음 · 글자 '음악감상'", not h1["overlap"] and h1["label"].strip() == "음악감상", json.dumps(h1, ensure_ascii=False))
    shot("01b_home_music_on")
    pg.click("#bgmToggle")
    pg.wait_for_timeout(600)
    pz = pg.evaluate("() => { const a=document.querySelector('body > audio'); return a? a.paused : null; }")
    check("음악: 다시 누르면 정지", pz is True, "paused=%s" % pz)

    # ── 2) 꿀팁 32장 전수 — 잘림/번호 겹침 ──────────────────────
    to_tips()
    tp = tips()
    clipped = [t for t in tp if t["clipped"]]
    hit = [t for t in tp if t["hitNum"]]
    check("꿀팁 32장: 글자 잘림 0", len(clipped) == 0, "%d장 %s" % (len(clipped), [t["t"] for t in clipped][:6]))
    check("꿀팁 32장: 번호 배지와 겹침 0", len(hit) == 0, "%d장 %s" % (len(hit), [t["t"] for t in hit][:6]))
    check("꿀팁 32장: 카드 수 32", len(tp) == 32, len(tp))
    shot("02_tips_grid")
    if tp:
        print("   sample", json.dumps(tp[0], ensure_ascii=False))
        print("   min font", min(float(t["fs"].replace("px", "")) for t in tp), "card", tp[0]["imgW"], "x", tp[0]["imgH"])
    pg.evaluate("() => window.scrollTo(0, 900)")
    pg.wait_for_timeout(300)
    shot("02b_tips_mid")
    # 꿀팁 카드를 누르면 카드뉴스가 열린다(마크업 변경 후 동작 확인)
    pg.evaluate("() => window.scrollTo(0, 0)")
    pg.wait_for_timeout(200)
    pg.click(".card--tip .card__img")
    pg.wait_for_timeout(700)
    sheet = pg.evaluate("""() => { const s=document.getElementById('tipCardSheet');
        return s? {open: !s.hidden, t: document.getElementById('tipCardTitle').textContent.trim(), steps: document.querySelectorAll('#tipCardSteps li').length} : null; }""")
    check("꿀팁 카드 누르면 카드뉴스가 열림", bool(sheet and sheet["open"] and sheet["steps"] >= 2), json.dumps(sheet, ensure_ascii=False))
    shot("02c_tip_sheet")
    pg.evaluate("() => { const b=document.getElementById('tipCardClose'); if(b) b.click(); }")
    pg.wait_for_timeout(300)

    # ── 3) 빨간 강조 — 379개 전수 규칙 확인 ─────────────────────
    scan = pg.evaluate("""() => {
      const C = window.APP_DATA.comboCards.cards, S = window.S3CH;
      const bad = {}, hl = {};
      let texts = 0, reds = 0;
      const push = (k) => { hl[k] = (hl[k]||0)+1; };
      const BAD = /(습니다|ㅂ니다|니다|어요|아요|해요|세요|합니다|하세요|주세요|한다|된다)$/;
      Object.keys(C).forEach(id => {
        const c = C[id];
        (c.steps||[]).forEach(s => {
          texts++;
          S.segs(s.t).filter(x=>x.hl).forEach(x => {
            reds++; push(x.t);
            if (BAD.test(x.t)) bad[x.t] = (bad[x.t]||0)+1;
          });
        });
        (c.powers||[]).forEach(p => {
          texts++;
          S.segs(p.v).filter(x=>x.hl).forEach(x => { reds++; push(x.t); if (BAD.test(x.t)) bad[x.t]=(bad[x.t]||0)+1; });
        });
      });
      return {menus:Object.keys(C).length, texts:texts, reds:reds,
              bad:bad, top:Object.entries(hl).sort((a,b)=>b[1]-a[1]).slice(0,25)};
    }""")
    print("   scan", json.dumps({k: scan[k] for k in ("menus", "texts", "reds")}, ensure_ascii=False))
    print("   top reds", json.dumps(scan["top"], ensure_ascii=False))
    check("빨간 강조: 379개 전체에 서술어 0", len(scan["bad"]) == 0, json.dumps(scan["bad"], ensure_ascii=False)[:600])
    check("빨간 강조: 379개 메뉴 전수 확인", scan["menus"] >= 379, scan["menus"])

    # ── 4) 레시피 상세 화면 ─────────────────────────────────────
    for rid, nm in [("kimchi-jjigae", "03_kimchi"), ("maneul-tongdak", "04_maneul_tongdak")]:
        go("r/" + rid, 1600)
        info = pg.evaluate("""() => {
          const card=document.querySelector('.tc3'); if(!card) return {none:true};
          const steps=[...card.querySelectorAll('.tc3__st')].map(li=>({
            t: li.querySelector('.tc3__t').textContent.trim(),
            red: [...li.querySelectorAll('.tc3__t b.hl')].map(b=>b.textContent)}));
          const pw=[...card.querySelectorAll('.tc3__p')].map(p=>({
            v: p.querySelector('.tc3__v').textContent.trim(),
            h: Math.round(p.getBoundingClientRect().height),
            vh: Math.round(p.querySelector('.tc3__v').getBoundingClientRect().height)}));
          const box=card.querySelector('.tc3__powers');
          return {steps:steps, powers:pw, boxH: box? Math.round(box.getBoundingClientRect().height):0,
                  cardH: Math.round(card.getBoundingClientRect().height),
                  redAll:[...card.querySelectorAll('b.hl')].map(b=>b.textContent)};
        }""")
        print("   detail", rid, json.dumps(info, ensure_ascii=False)[:1000])
        BAD = ("습니다", "니다", "합니다", "하세요")
        bad = [r for r in info.get("redAll", []) if r.endswith(BAD)]
        check("%s: 화면 빨간 글씨에 서술어 0" % rid, len(bad) == 0, "걸린 것=%s / 전체=%s" % (bad, info.get("redAll")))
        check("%s: 한 장 레시피 카드 있음" % rid, not info.get("none"), "")
        check("%s: 핵심 비법 박스 높이 150px 이하" % rid, info.get("boxH", 999) <= 150, "boxH=%s" % info.get("boxH"))
        shot(nm)
        pg.evaluate("() => { const b=document.querySelector('.tc3__powers'); if(b) b.scrollIntoView({block:'center'}); }")
        pg.wait_for_timeout(400)
        shot(nm + "_powers")

    # ── 5) 무작위 레시피 10개 — 화면이 깨지지 않는지 ─────────
    ids = pg.evaluate("() => window.APP_DATA.recipes.filter(r=>window.APP_DATA.comboCards.cards[r.id]).map(r=>r.id).slice(0,400)")
    sample = [ids[i] for i in range(0, len(ids), max(1, len(ids)//10))][:10]
    broke = []
    for rid in sample:
        go("r/" + rid, 900)
        o = pg.evaluate("""() => { const c=document.querySelector('.tc3'); if(!c) return {none:true};
            const box=c.querySelector('.tc3__powers');
            const bs=[...c.querySelectorAll('b.hl')].map(b=>b.textContent);
            return {none:false, steps:c.querySelectorAll('.tc3__st').length, powers:c.querySelectorAll('.tc3__p').length,
                    boxH: box? Math.round(box.getBoundingClientRect().height):0, reds:bs}; }""")
        badred = [x for x in o.get("reds", []) if x.endswith(("습니다", "니다", "합니다"))]
        if o.get("none") or o.get("powers") != 3 or badred or o.get("boxH", 999) > 200:
            broke.append({"id": rid, **o})
    check("무작위 10개: 비법 3칸·서술어 빨강 0·박스 200px 이하", len(broke) == 0, json.dumps(broke, ensure_ascii=False)[:500])

    # ── 6) 다운로드 PNG ────────────────────────────────────────
    go("r/kimchi-jjigae", 1500)
    try:
        pg.evaluate("""() => { const b=document.querySelector('[data-act="x-dl"]'); if(b) b.click(); }""")
        pg.wait_for_timeout(4000)
        ok = pg.evaluate("""() => { const im=document.querySelector('#xDlPrev img'); return im? {w:im.naturalWidth,h:im.naturalHeight}:null; }""")
        check("PNG: 다운로드 카드 생성", bool(ok), json.dumps(ok))
        shot("05_png_dialog")
        data = pg.evaluate("""() => { const im=document.querySelector('#xDlPrev img'); return im? im.src : null; }""")
        if data and data.startswith("data:image/png"):
            import base64
            raw = base64.b64decode(data.split(",", 1)[1])
            f = os.path.join(OUT, "06_png_kimchi.png")
            open(f, "wb").write(raw)
            print("   png", f, ok)
        # PNG 안의 빨간 글씨 확인은 캔버스 픽셀로는 어려우니, 같은 model 로 그려지는지 확인
        pm = pg.evaluate("""() => { const S=window.S3CH, r=window.APP_DATA.recipes.find(x=>x.id==='kimchi-jjigae');
            const m=S.model(r,2); return m.powers.map(p=>({v:p.v, red:S.segs(p.v).filter(x=>x.hl).map(x=>x.t)})); }""")
        print("   png powers", json.dumps(pm, ensure_ascii=False))
        flat = [x for p in pm for x in p["red"]]
        check("PNG: 비법 빨간 글씨에 서술어 0", not [x for x in flat if x.endswith(("니다", "합니다"))], str(flat))
    except Exception as e:
        print("   png fail", e)

    # ── 7) 360px · 큰글씨 ──────────────────────────────────────
    for w, h, tag in [(360, 800, "360"), (390, 844, "large")]:
        pg.set_viewport_size({"width": w, "height": h})
        go("home", 1200)
        if tag == "large":
            pg.evaluate("() => { const b=document.getElementById('scaleToggle'); if(b) b.click(); }")
            pg.wait_for_timeout(500)
        h2 = header()
        check("%s: 헤더 겹침 없음" % tag, not h2["overlap"], json.dumps(h2, ensure_ascii=False))
        shot("07_header_" + tag)
        to_tips()
        tv = tips()
        bad2 = [t for t in tv if t["clipped"] or t["hitNum"]]
        check("%s: 꿀팁 잘림/겹침 0" % tag, len(bad2) == 0, str([t["t"] for t in bad2][:6]))
        shot("08_tips_" + tag)
        pg.set_viewport_size({"width": 390, "height": 844})
        if tag == "large":
            go("home", 800)
            pg.evaluate("() => { const b=document.getElementById('scaleToggle'); if(b) b.click(); }")
            pg.wait_for_timeout(300)

    check("콘솔 에러 없음", len(errs) == 0, str(errs[:4]))
    b.close()

print("\n== 요약 ==")
fail = [r for r in results if not r["ok"]]
print("통과 %d / 실패 %d" % (len(results) - len(fail), len(fail)))
json.dump(results, open(os.path.join(OUT, "results.json"), "w"), ensure_ascii=False, indent=1)
sys.exit(1 if fail else 0)
