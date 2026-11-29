#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.0 검수 — 390px 카테고리 화면 캡처 + 카드 글자 넘침/줄바꿈 측정.
   python3 tools/v260_shot.py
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

CATS = ['비법소스', '베이커리', '면', '꿀팁', '찌개', '국', '밥', '반찬', '디저트', '파티', '세계요리']
MEASURE = """() => {
  const out = {title:null, badges:[], bad:[], scrollY:null};
  const h2 = document.querySelector('.filterbar__title');
  if (h2) out.title = h2.textContent.trim().replace(/\\s+/g,' ');
  document.querySelectorAll('.card, .card *').forEach(e => {
    const cs = getComputedStyle(e);
    if (e.scrollWidth - e.clientWidth > 1 && cs.overflowX !== 'auto')
      out.bad.push('x:' + (e.className||e.tagName) + ':' + (e.textContent||'').trim().slice(0,20));
  });
  document.querySelectorAll('.card__dish').forEach(e => {
    const cs = getComputedStyle(e);
    out.badges.push({t: e.textContent.trim(), wb: cs.wordBreak, w: Math.round(e.getBoundingClientRect().width),
                     h: Math.round(e.getBoundingClientRect().height), sw: e.scrollWidth, cw: e.clientWidth});
  });
  const card = document.querySelector('.card');
  if (card) { const r = card.getBoundingClientRect(); out.cardW = Math.round(r.width); }
  const n = document.querySelectorAll('.card').length;
  out.cards = n;
  return out;
}"""

res = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    for cat in CATS:
        page.goto('http://127.0.0.1:%d/#home' % port, wait_until='load')
        page.wait_for_timeout(1200)
        sel = 'button[data-act="cat"][data-cat="%s"], a[data-act="cat"][data-cat="%s"]' % (cat, cat)
        page.evaluate("""(c) => {
          const el = document.querySelector('button[data-act="cat"][data-cat="' + c + '"]') ||
                     document.querySelector('a[data-act="cat"][data-cat="' + c + '"]');
          if (el) el.click();
        }""", cat)
        page.wait_for_timeout(1200)
        m = page.evaluate(MEASURE)
        res[cat] = m
        page.screenshot(path=os.path.join(ROOT, 'shots_v260', 'live_%s.png' % cat))
        if cat in ('비법소스', '베이커리', '면', '꿀팁'):
            page.evaluate("window.scrollBy(0, 620)")
            page.wait_for_timeout(500)
            page.screenshot(path=os.path.join(ROOT, 'shots_v260', 'live_%s_scroll.png' % cat))
            page.evaluate("window.scrollTo(0, document.body.scrollHeight - 900)")
            page.wait_for_timeout(500)
            page.screenshot(path=os.path.join(ROOT, 'shots_v260', 'live_%s_bottom.png' % cat))
    b.close()

for k, v in res.items():
    bads = [b for b in v['badges'] if b['wb'] != 'keep-all']
    print('%-6s | %-34s | cards %3d | 폭 %s | 넘침 %d | keep-all 위반 %d' %
          (k, v['title'], v['cards'], v.get('cardW'), len(v['bad']), len(bads)))
    if v['bad']:
        print('    ', v['bad'][:4])
    if bads:
        print('    ', [b['t'] for b in bads][:5])
print('errors', errs)
