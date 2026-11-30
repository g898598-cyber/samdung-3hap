#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.0 검수 2 — 첫 화면 음식 노출 · 사진 출처 · 검색 · 인분 연동.
   python3 tools/v260_check2.py
"""
import functools
import http.server
import json
import os
import socketserver
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/workspace/.cache/ms-playwright')
_deps = '/workspace/.local/chromedeps/usr/lib/x86_64-linux-gnu'
if os.path.isdir(_deps):
    os.environ['LD_LIBRARY_PATH'] = _deps + ':' + os.environ.get('LD_LIBRARY_PATH', '')

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 0), handler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
port = httpd.server_address[1]

from playwright.sync_api import sync_playwright

out = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(390, 844), (390, 700)]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto('http://127.0.0.1:%d/#home' % port, wait_until='load')
        page.wait_for_timeout(1500)
        m = page.evaluate("""() => {
          const card = document.querySelector('.card');
          const img = card ? card.querySelector('img') : null;
          const r = img ? img.getBoundingClientRect() : null;
          return {cardTop: r ? Math.round(r.top) : null, imgBottom: r ? Math.round(r.bottom) : null,
                  imgW: r ? Math.round(r.width) : null, complete: img ? img.complete : null,
                  natural: img ? img.naturalWidth + 'x' + img.naturalHeight : null,
                  vh: window.innerHeight,
                  count: (document.querySelector('.filterbar__title')||{}).textContent};
        }""")
        m['errors'] = errs
        out['home_%dx%d' % (w, h)] = m
        page.screenshot(path=os.path.join(ROOT, 'shots_v260', 'home_%d.png' % w))
        ctx.close()

    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    # 사진 출처
    page.goto('http://127.0.0.1:%d/#about' % port, wait_until='load')
    page.wait_for_timeout(1500)
    about = page.evaluate("""() => {
      const t = document.body.innerText;
      const items = document.querySelectorAll('#view li, #view .credit-row, #view tr');
      return {text: t.slice(0, 400), rows: items.length,
              hasNew: t.indexOf('크루아상') > -1 || t.indexOf('겹겹이') > -1,
              hasTips: t.indexOf('주방 꿀팁') > -1};
    }""")
    out['about'] = about
    page.screenshot(path=os.path.join(ROOT, 'shots_v260', 'about.png'))
    # 검색
    page.goto('http://127.0.0.1:%d/#home' % port, wait_until='load')
    page.wait_for_timeout(1200)
    page.evaluate("""() => { const i = document.querySelector('#q, input[type=search], .search input');
        if (i) { i.value = '크루아상'; i.dispatchEvent(new Event('input', {bubbles:true})); i.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true})); } }""")
    page.wait_for_timeout(1200)
    out['search'] = page.evaluate("""() => {
      const h = document.querySelector('.filterbar__title');
      const n = document.querySelectorAll('.card').length;
      const first = document.querySelector('.card__dish');
      return {title: h ? h.textContent.trim().replace(/\\s+/g,' ') : null, cards: n,
              first: first ? first.textContent.trim() : null};
    }""")
    page.screenshot(path=os.path.join(ROOT, 'shots_v260', 'search.png'))
    # 인분 연동 (신규 요리)
    page.goto('http://127.0.0.1:%d/#home' % port, wait_until='load')
    page.wait_for_timeout(1200)
    page.evaluate("() => { const a = document.querySelector('a[href=\"#r/kkanpung-sauce\"]'); if (a) a.click(); }")
    page.wait_for_timeout(1000)
    before = page.evaluate("""() => {
      const s = document.querySelector('.serv, #serving, .dtop__serv');
      const ings = Array.from(document.querySelectorAll('.ing2 .ingc, .ingc')).slice(0,3).map(e=>e.textContent.trim());
      return {text: s ? s.textContent.replace(/\\s+/g,' ').trim() : null, ings: ings};
    }""")
    page.evaluate("""() => {
      document.querySelectorAll('[data-act="serv-plus"], .serv__plus, button[aria-label*="인분"]').forEach(b=>b.click());
    }""")
    page.wait_for_timeout(600)
    after = page.evaluate("""() => {
      const s = document.querySelector('.serv, #serving, .dtop__serv');
      const ings = Array.from(document.querySelectorAll('.ing2 .ingc, .ingc')).slice(0,3).map(e=>e.textContent.trim());
      return {text: s ? s.textContent.replace(/\\s+/g,' ').trim() : null, ings: ings};
    }""")
    out['serving'] = {'before': before, 'after': after}
    b.close()

print(json.dumps(out, ensure_ascii=False, indent=1))
