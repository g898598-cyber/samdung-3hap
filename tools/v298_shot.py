#!/usr/bin/env python3
"""v2.9.8 라이브·로컬 검수 — 오늘의 요리 달력 명절·제철 식단
사용: python3 tools/v298_shot.py [local|live]
"""
import os, sys
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
_deps = "/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu"
if os.path.isdir(_deps):
    os.environ["LD_LIBRARY_PATH"] = _deps + ":" + os.environ.get("LD_LIBRARY_PATH", "")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = sys.argv[1] if len(sys.argv) > 1 else "local"
OUT = os.path.join(ROOT, "shots_v298")
os.makedirs(OUT, exist_ok=True)
URL = "https://g898598-cyber.github.io/samdung-3hap/" if MODE == "live" else "http://127.0.0.1:8137/"
from playwright.sync_api import sync_playwright

JS_CAL = """() => {
  const t = document.getElementById('xCalTitle');
  const cells = [...document.querySelectorAll('.x-cal__c:not(.is-empty)')].map(c => ({
    d: c.querySelector('b') ? c.querySelector('b').innerText : '',
    hol: c.querySelector('.x-cal__hol') ? c.querySelector('.x-cal__hol').innerText : '',
    dishes: [...c.querySelectorAll('.x-cal__d')].map(x => x.innerText),
  }));
  return { open: !!document.querySelector('#xCalSheet:not([hidden])'), title: t ? t.innerText : '',
    hint: (document.querySelector('.x-cal__hint') || {}).innerText || '', cells };
}"""

def dump_cal(pg, label, want_days=None):
    info = pg.evaluate(JS_CAL)
    print("  [%s] %s | %s" % (label, info["title"], info["hint"]))
    for c in info["cells"]:
        if want_days is None or c["d"] in want_days or c["hol"]:
            print("     %2s %-6s %s" % (c["d"], c["hol"], " / ".join(c["dishes"])))
    return info

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="ko-KR", timezone_id="Asia/Seoul")
    pg = ctx.new_page()
    errs, fails = [], []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    pg.on("response", lambda r: fails.append("%s %s" % (r.status, r.url)) if r.status >= 400 else None)
    pg.goto(URL + "?v=298-" + MODE + "&t=" + str(os.getpid()), wait_until="load", timeout=60000)
    pg.wait_for_timeout(2500)
    pg.screenshot(path=os.path.join(OUT, MODE + "-00-home.png"))
    print("home card:", pg.evaluate("()=>{const c=document.querySelector('.calcard'); return c? c.innerText.replace(/\\n/g,' | ') : null}"))
    print("home date:", pg.evaluate("()=>(document.querySelector('.phe__d')||{}).innerText||''"))

    pg.locator(".calcard").click()
    pg.wait_for_timeout(700)
    info = dump_cal(pg, "2026-12", want_days={"21", "22", "25"})
    pg.screenshot(path=os.path.join(OUT, MODE + "-12-dec2026.png"))

    for target_label, steps in (("2027-01", 1), ("2027-02", 1), ("2027-07", 5), ("2027-09", 2), ("2027-12", 3)):
        for _ in range(steps):
            pg.locator('[data-act="x-cal-next"]').click()
            pg.wait_for_timeout(250)
        info = dump_cal(pg, target_label)
        pg.screenshot(path=os.path.join(OUT, MODE + "-" + target_label + ".png"))

    # 12월(2027-12)에서 동지 '팥죽' 눌러 레시피 → < 뒤로 → 달력 그 달 유지
    print("== 동지 팥죽 클릭 → 레시피 → < 뒤로 ==")
    pg.locator('.x-cal__c[aria-label*="동지"] button.x-cal__d', has_text="팥죽").first.click()
    pg.wait_for_timeout(1300)
    print("  detail:", pg.evaluate("()=>({hash:location.hash, title:(document.querySelector('.rc__title')||{}).innerText||''})"))
    pg.screenshot(path=os.path.join(OUT, MODE + "-detail-patjuk.png"))
    pg.locator('[data-act="back"]').first.click()
    pg.wait_for_timeout(900)
    back = pg.evaluate(JS_CAL)
    print("  after back:", back["open"], back["title"])

    # 2027-01(새해 첫날)로 돌아가 떡국 클릭 후 뒤로 → 1월 달력
    for _ in range(11):
        pg.locator('[data-act="x-cal-prev"]').click()
        pg.wait_for_timeout(120)
    print("== 2027-01 새해 첫날 ==")
    dump_cal(pg, "2027-01-again", want_days={"1", "15"})
    pg.locator('.x-cal__c[aria-label*="새해"] button.x-cal__d', has_text="떡국").first.click()
    pg.wait_for_timeout(1200)
    print("  detail:", pg.evaluate("()=>({hash:location.hash, title:(document.querySelector('.rc__title')||{}).innerText||''})"))
    pg.locator('[data-act="back"]').first.click()
    pg.wait_for_timeout(900)
    back = pg.evaluate(JS_CAL)
    print("  after back:", back["open"], back["title"])

    # 2028-01 설날 (함수 검증)
    print("== date checks ==")
    checks = pg.evaluate("""() => {
      const out = {};
      const f = (y,m,d) => { const x = S3HAP.mealForDate(new Date(y,m-1,d));
        return x ? {hol:x.holiday||'', guk:x.guk&&x.guk.t, main:x.main&&x.main.t, ban:(x.banchan||[]).map(b=>b.t)} : null; };
      [['2026-02-17',2026,2,17],['2026-03-03',2026,3,3],['2026-07-15',2026,7,15],['2026-09-25',2026,9,25],
       ['2026-12-22',2026,12,22],['2027-02-07',2027,2,7],['2027-07-20',2027,7,20],['2027-09-15',2027,9,15],
       ['2027-12-22',2027,12,22],['2028-01-27',2028,1,27],['2028-10-03',2028,10,3],['2028-12-21',2028,12,21],
       ['2026-01-01',2026,1,1],['2026-05-05',2026,5,5],['2026-12-25',2026,12,25],['2027-12-25',2027,12,25]
      ].forEach(a => out[a[0]] = f(a[1],a[2],a[3]));
      return out;
    }""")
    for k, v in checks.items():
        print("  ", k, v)
    # 모든 달력 칸의 버튼이 실제 레시피 id 인지 확인 (12달)
    bad = pg.evaluate("""() => {
      const miss = [];
      for (let m=0;m<12;m++) for (let d=1;d<=31;d++) {
        const x = S3HAP.mealForDate(new Date(2027,m,d));
        if (!x) { miss.push(m+1+'/'+d+' null'); continue; }
        [x.guk,x.main].concat(x.banchan||[]).forEach(o=>{ if (o && o.id && !S3HAP.byId(o.id)) miss.push(m+1+'/'+d+' '+o.id); if (o && !o.id) miss.push(m+1+'/'+d+' noid '+o.t); });
      }
      return miss;
    }""")
    print("missing ids:", bad)
    print("errors:", errs)
    print("fails:", [f for f in fails if "favicon" not in f])
    b.close()
