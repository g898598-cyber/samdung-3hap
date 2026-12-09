/* ══════════════════════════════════════════════════════════════
   삼둥3합 · chefcard.js — 3인 통합 한 장 레시피 (v5)
   전상숙 님 2026-12-09 확정 디자인 (#42625 · #42641 · #42653 · #42664)
     · 01 추추 · 02 뚝딱이 · 03 어남요리 세 카드를 한 장에
     · 진한 색 #C2410C / #047857 / #1E40AF, 제목 아래 '팁' 배지 + 팁 2개
     · '만드는 법' 라벨 없이 1~5단계, 컴팩트 2단 재료·양념
     · 글씨는 진한 검정(#0D0D0D) + 굵게, 핵심 단어·양·시간·불 세기는 빨강(#DC2626)
   화면(app.js)과 다운로드 PNG(extras.js)가 같은 model() 을 쓴다.
   ══════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  var INK = '#0D0D0D';
  var INK_SUB = '#3A3A3A';
  var RED = '#DC2626';
  var ACC = [
    { ac: '#C2410C', tint: '#FFF2E8', deep: '#9A3412' },
    { ac: '#047857', tint: '#E7F7EF', deep: '#065F46' },
    { ac: '#1E40AF', tint: '#EAF2FE', deep: '#1E3A8A' }
  ];

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }

  function pad(n) { return (n < 10 ? '0' : '') + n; }

  /* 글자 → [{t, hl}]  ·  keys 의 단어를 앞에서부터 차례대로 한 번씩만 빨갛게 */
  function segs(text, keys) {
    text = String(text == null ? '' : text);
    var marks = [];
    (keys || []).forEach(function (k) {
      if (!k) return;
      var from = 0, at;
      while ((at = text.indexOf(k, from)) > -1) {
        if (marks.some(function (m) { return !(at + k.length <= m[0] || at >= m[1]); })) { from = at + 1; continue; }
        marks.push([at, at + k.length]);
        from = at + k.length;
      }
    });
    marks.sort(function (a, b) { return a[0] - b[0]; });
    var out = [], i = 0;
    marks.forEach(function (m) {
      if (m[0] > i) out.push({ t: text.slice(i, m[0]), hl: false });
      out.push({ t: text.slice(m[0], m[1]), hl: true });
      i = m[1];
    });
    if (i < text.length) out.push({ t: text.slice(i), hl: false });
    return out;
  }

  /* 재료 — 인분에 맞춰 양을 계산한다. 양념이 모두 큰술이면 '모두 큰술' 표기 */
  function ingredients(r, servings, qtyText) {
    var base = r.baseServings || 2;
    var q = function (x) {
      if (qtyText) return qtyText(x, base, servings);
      return x.q == null ? (x.u || '약간') : (x.q + (x.u || ''));
    };
    var main = (r.ingredients && r.ingredients.main ? r.ingredients.main : []).map(function (x) {
      return [x.n, q(x)];
    });
    var sauce = (r.ingredients && r.ingredients.sauce ? r.ingredients.sauce : []).map(function (x) {
      return [x.n, q(x)];
    });
    var units = (r.ingredients && r.ingredients.sauce ? r.ingredients.sauce : []).map(function (x) { return x.u; });
    var allSpoon = units.length > 0 && units.every(function (u) { return u === '큰술'; });
    var allSmall = units.length > 0 && units.every(function (u) { return u === '작은술'; });
    return {
      main: main, sauce: sauce,
      unitNote: allSpoon ? '모두 큰술' : (allSmall ? '모두 작은술' : '')
    };
  }

  function model(r, servings, qtyText) {
    var db = (window.APP_DATA && window.APP_DATA.chefCards && window.APP_DATA.chefCards.cards) || {};
    var cc = db[r.id];
    if (!cc) return null;
    var ing = ingredients(r, servings || r.baseServings || 2, qtyText);
    var cards = (cc.cards || []).map(function (c, i) {
      return {
        no: pad(i + 1), accent: i,
        key: c.k, name: c.name, sub: c.sub, time: c.time,
        tips: c.tips || [], steps: c.steps || [], ing: ing
      };
    });
    return {
      title: r.dish || String(r.name || '').replace(/^.*!\s*/, ''),
      lead: cc.lead || '같은 한 접시, 세 사람의 방식이 이렇게 달라요',
      photo: r.image || '',
      servings: servings || r.baseServings || 2,
      cards: cards
    };
  }

  /* ── 화면용 HTML ─────────────────────────────────────────── */
  function segHTML(text, keys) {
    return segs(text, keys).map(function (s) {
      var t = esc(s.t).replace(/\n/g, '<br>');
      return s.hl ? '<b class="hl">' + t + '</b>' : t;
    }).join('');
  }

  function ingListHTML(items, accent) {
    if (!items.length) return '';
    return '<ul class="tch__ings">' + items.map(function (it) {
      return '<li><span>' + esc(it[0]) + '</span><b style="color:' + ACC[accent].deep + '">' + esc(it[1]) + '</b></li>';
    }).join('') + '</ul>';
  }

  function cardHTML(c) {
    var a = ACC[c.accent] || ACC[0];
    var st = ' style="--ac:' + a.ac + ';--tint:' + a.tint + ';--deep:' + a.deep + '"';
    var tips = c.tips.map(function (t) { return segHTML(t.t, t.k); }).join(' <i class="tch__dot"></i> ');
    var steps = c.steps.map(function (s, i) {
      return '<li><span class="tch__n">' + (i + 1) + '</span><p>' + segHTML(s.t, s.k) + '</p></li>';
    }).join('');
    return '<section class="tch"' + st + '>' +
      '<div class="tch__head">' +
        '<span class="tch__no">' + c.no + '</span>' +
        '<div class="tch__who"><b>' + esc(c.name) + '</b><i>' + esc(c.sub) + '</i></div>' +
        '<span class="tch__time">약 ' + esc(String(c.time).replace(/^약\s*/, '')) + '</span>' +
      '</div>' +
      '<div class="tch__tip"><em>팁</em><span>' + tips + '</span></div>' +
      '<div class="tch__body">' +
        '<div class="tch__ing">' +
          (c.ing.main.length ? '<span class="tch__lab">재료</span>' + ingListHTML(c.ing.main, c.accent) : '') +
          (c.ing.sauce.length ? '<span class="tch__lab">양념</span>' + (c.ing.unitNote ? '<span class="tch__unit">' + esc(c.ing.unitNote) + '</span>' : '') + ingListHTML(c.ing.sauce, c.accent) : '') +
        '</div>' +
        '<ol class="tch__steps">' + steps + '</ol>' +
      '</div>' +
    '</section>';
  }

  function sheetHTML(r, servings, qtyText) {
    var m = model(r, servings, qtyText);
    if (!m || !m.cards.length) return '';
    return '<section class="tchsheet" id="secCard" aria-label="3인 통합 한 장 레시피">' +
      '<div class="tchsheet__top">' +
        '<div class="tchsheet__txt">' +
          '<p class="tchsheet__eyebrow"><i></i>삼둥3합 · 한 장 레시피</p>' +
          '<h2>' + esc(m.title) + ' <em>3가지</em></h2>' +
          '<p class="tchsheet__lead">' + esc(m.lead) + '</p>' +
        '</div>' +
        (m.photo ? '<span class="tchsheet__photo"><img src="' + esc(m.photo) + '" alt="" loading="lazy"></span>' : '') +
      '</div>' +
      '<div class="tchsheet__cards">' + m.cards.map(cardHTML).join('') + '</div>' +
      '<p class="tchsheet__foot">시간은 재료 준비와 도구에 따라 달라져요 · ' + m.servings + '인분 기준</p>' +
    '</section>';
  }

  window.S3CH = {
    INK: INK, INK_SUB: INK_SUB, RED: RED, ACC: ACC,
    esc: esc, segs: segs, model: model, sheetHTML: sheetHTML, cardHTML: cardHTML
  };
})();
