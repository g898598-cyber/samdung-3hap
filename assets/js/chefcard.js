/* ══════════════════════════════════════════════════════════════
   삼둥3합 · chefcard.js — 한 장 레시피 v4 (2026-12-21 확정)
   전상숙 님 확정 시안 (`시안_삼둥3합_지코바치킨_손글씨최종_20261221.png`)
     · 흰 카드 1장 안에 `재료` · `양념` · `조리 순서` 딱 3칸
     · 재료·양념은 ` · `로 이어 흐르게, 큰술→T · 작은술→t
     · 숫자만 빨강(#CD2D2D), 단위는 검정 · 괄호 약칭만 작은 회색(#78716C)
     · 조리 순서 글씨체 GowunDodum (중간 굵기)
   화면(app.js)과 다운로드 PNG(extras.js)가 같은 model() 을 쓴다.
   데이터: data/combo_cards.json (v4) → APP_DATA.comboCards (tools/build_combo_cards.py)
   ══════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  var INK = '#0D0D0D';
  var RED = '#CD2D2D';
  var ORANGE = '#C2410C';
  var NOTE = '#78716C';
  var NUM_RE = /(\d+\/\d+|\d+(?:\.\d+)?(?:\s*[~∼-]\s*\d+(?:\.\d+)?)?)/g;
  var COUNT_UNITS = ['개', '모', '대', '쪽', '장', '마리', '봉', '캔', '알', '토막', '뿌리', '컵', '인분', '줄기', '팩', 'L', '공기', '줌', '통', '줄', '톨'];
  var FRACTIONS = [[0.25, '1/4'], [1 / 3, '1/3'], [0.5, '1/2'], [2 / 3, '2/3'], [0.75, '3/4']];

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }

  /* ── 수량 표기: 큰술→T, 작은술→t 는 데이터 단계에서 이미 바뀌어 있다 ── */
  function fmtNum(v, unit) {
    var u = unit || '';
    if (u === 'g' || u === 'ml' || u === 'mL') {
      var n = v >= 100 ? Math.round(v / 10) * 10 : Math.max(5, Math.round(v / 5) * 5);
      return String(n);
    }
    if (u === 'T' || u === 't') {
      var m = Math.round(v * 2) / 2;
      if (m < 0.5) return '';
      return Number.isInteger(m) ? String(m) : m.toFixed(1);
    }
    if (COUNT_UNITS.indexOf(u) > -1) {
      if (Math.abs(v - Math.round(v)) < 1e-8) return String(Math.round(v));
      if (v > 0 && v < 1) {
        var fraction = FRACTIONS.find(function (f) { return Math.abs(v - f[0]) < 1e-8; });
        if (fraction) return fraction[1];
      }
      return String(Math.round(v * 100) / 100);
    }
    if (Math.abs(v - Math.round(v)) < 0.08) return String(Math.round(v));
    return String(Math.round(v * 10) / 10);
  }

  /* 수량(q)과 단위(u)를 인분(servings)에 맞춰 {num, unit} 로 */
  function scaleQty(q, u, base, sv) {
    var unit = u || '';
    if (q == null || q === '') {
      if (unit === '약간' || unit === '적당량' || unit === '조금' || unit === '넉넉히') return { num: '', unit: unit };
      return { num: '', unit: unit };
    }
    var f = (sv && base && sv !== base) ? sv / base : 1;
    if (typeof q === 'string') {
      var s = q;
      if (f !== 1) {
        s = s.replace(/\d+(?:\.\d+)?/g, function (x) { return String(Math.round(Number(x) * f * 10) / 10); });
      }
      return { num: s, unit: unit };
    }
    var v = q * f;
    if (unit === 'T' || unit === 't') {
      var n = fmtNum(v, unit);
      if (n === '') return { num: '', unit: '약간' };
      return { num: n, unit: unit };
    }
    var num = fmtNum(v, unit);
    return { num: num, unit: unit };
  }

  // Verified IDs only: do not inherit legacy rounding (e.g. 2.5ml -> 5ml).
  function verifiedQty(item, base, sv) {
    var unit = ({'큰술':'T','작은술':'t'})[item.u] || item.u || '';
    if (item.q == null) return {num:'',unit:unit};
    var n = item.q * sv / base;
    return {num:String(Math.round(n * 1000)/1000),unit:unit};
  }
  function listOf(arr, base, sv, qtyText) {
    return (arr || []).map(function (it) {
      var q = it.verifiedQuantity ? verifiedQty(it, base, sv) : scaleQty(it.q, it.u, base, sv);
      return { n: it.n || '', num: q.num, unit: q.unit, note: it.note || '' };
    });
  }

  /* 이 요리의 비법 3개 — 상세 아래 '3합 비법' 박스(app.js)가 쓴다 (기존 그대로 유지) */
  function powers(r) {
    var old = (window.APP_DATA && window.APP_DATA.chefCards && window.APP_DATA.chefCards.cards) || {};
    var oc = old[r.id];
    if (!oc || !oc.cards) return [];
    return oc.cards.map(function (c) {
      var tips = c.tips || [];
      return {
        v: tips[0] ? tips[0].t : '',
        kv: tips[0] ? (tips[0].k || []) : [],
        d: tips[1] ? tips[1].t : '',
        kd: tips[1] ? (tips[1].k || []) : []
      };
    });
  }

  function db() {
    return (window.APP_DATA && window.APP_DATA.comboCards && window.APP_DATA.comboCards.cards) || {};
  }

  function model(r, servings) {
    var cc = db()[r.id];
    if (!cc) return null;
    var base = cc.base || r.baseServings || 2;
    var sv = servings || base;
    var ings = cc.ing || [];
    var sauce = cc.sauce || [];
    if (!ings.length && !sauce.length && r.ingredients) {
      /* 옛 데이터 호환 — recipes.json 재료에서 그대로 */
      var conv = function (x) {
        var u = x.u === '큰술' ? 'T' : (x.u === '작은술' ? 't' : x.u);
        return { n: x.n, q: x.q, u: u, note: '' };
      };
      ings = (r.ingredients.main || []).map(conv);
      sauce = (r.ingredients.sauce || []).map(conv);
    }
    var time = cc.time || r.time || 20;
    var diff = cc.diff || r.difficulty || '쉬움';
    var timeLabel = r.verifiedReview && r.verifiedReview.timeLabel ? r.verifiedReview.timeLabel : time + '분';
    var sub = '총 ' + timeLabel + ' · ' + sv + '인분' + (cc.top ? ' · 인기 조회수 TOP ' + cc.top : ' · 난이도 ' + diff);
    return {
      title: cc.title || r.dish || String(r.name || '').replace(/^.*!\s*/, ''),
      time: time, diff: diff, top: cc.top || 0, sub: sub,
      photo: r.image || '', base: base, servings: sv,
      ing: listOf(ings, base, sv),
      sauce: listOf(sauce, base, sv),
      steps: cc.steps || []
    };
  }

  /* ── HTML 토큰 ───────────────────────────────────────────── */
  function qtyHTML(num, unit) {
    var out = '';
    if (num) out += '<b class="rc__num">' + esc(num) + '</b>';
    if (unit) out += '<span class="rc__unit">' + esc(unit) + '</span>';
    return out;
  }
  function noteHTML(note) {
    return note ? '<em class="rc__note">(' + esc(note) + ')</em>' : '';
  }
  function textHTML(text) {
    /* 괄호 → 작은 회색, 숫자 → 빨강, 나머지 → 검정 */
    var out = '', parts = String(text == null ? '' : text).split(/(\([^)]*\))/);
    parts.forEach(function (pt) {
      if (!pt) return;
      if (pt.charAt(0) === '(' && pt.charAt(pt.length - 1) === ')') {
        out += '<em class="rc__note">' + esc(pt) + '</em>';
        return;
      }
      var last = 0, m;
      NUM_RE.lastIndex = 0;
      while ((m = NUM_RE.exec(pt))) {
        if (m.index > last) out += esc(pt.slice(last, m.index));
        out += '<b class="rc__num">' + esc(m[0]) + '</b>';
        last = m.index + m[0].length;
      }
      if (last < pt.length) out += esc(pt.slice(last));
    });
    return out;
  }
  function lineHTML(items) {
    if (!items.length) return '';
    return items.map(function (it) {
      return '<span class="rc__ing">' + esc(it.n) +
        ((it.num || it.unit) ? ' ' + qtyHTML(it.num, it.unit) : '') +
        noteHTML(it.note) + '</span>';
    }).join('<i class="rc__dot">·</i>');
  }

  /* 대표님 2027-01-01 확정: 양은 정확히 환산할 수 있을 때만 종이컵/T/t. */
  function compactQty(it) {
    var n = Number(it.num), u = it.unit;
    if (it.num === '' || !Number.isFinite(n) || n <= 0 || !['ml', 'mL', 'L'].includes(u)) return null;
    if (u === 'L') n *= 1000;
    if (Math.abs(n - Math.round(n)) > 1e-8) return null;
    var c = Math.floor(n / 180), rem = n - c * 180;
    if (c && !rem) return c + '컵';
    if (c && rem % 15 === 0) return c + '컵+' + (rem / 15) + 'T';
    if (c && rem <= 10 && rem % 5 === 0) return c + '컵+' + (rem / 5) + 't';
    if (!c && n >= 15 && n % 15 === 0) return (n / 15) + 'T';
    if (!c && n <= 10 && n % 5 === 0) return (n / 5) + 't';
    return null; // 억지로 반올림하거나 복잡한 분량을 만들지 않는다.
  }
  function layout(m) {
    var opt = [], pick = function (items) {
      return items.filter(function (it) {
        if (!/\(\s*선택\s*\)|\(\s*생략\s*가능\s*\)|(?:^|[· ])생략\s*가능\s*$/.test(it.n)) return true;
        opt.push(Object.assign({}, it, {n:it.n.replace(/\s*\(\s*(?:선택|생략\s*가능)\s*\)\s*/g, '').replace(/\s*·?\s*생략\s*가능\s*$/, '').trim()}));
        return false;
      });
    };
    return {ing:pick(m.ing),sauce:pick(m.sauce),optional:opt};
  }
  function rankPoints(r) {
    if (!r.verifiedTop3 || r.verifiedTop3.length !== 3) return [];
    var cc = window.APP_DATA && window.APP_DATA.chefCards && window.APP_DATA.chefCards.cards[r.id];
    if (!cc || !cc.cards) return [];
    var seen = Object.create(null);
    return cc.cards.filter(function(c){return c.k==='top2'||c.k==='top3';}).flatMap(function(c){
      return (c.tips||[]).map(function(t){return t.t;}).filter(function(t){if(!t||t==='별도 추가 비법 없음'||seen[t])return false;seen[t]=true;return true;});
    });
  }
  function compactLineHTML(items) {
    return items.map(function(it){
      var c=compactQty(it);
      return '<span class="rc__ing">'+esc(it.n)+((it.num||it.unit)?' '+(c?textHTML(c):qtyHTML(it.num,it.unit)):'')+noteHTML(it.note)+'</span>';
    }).join('<i class="rc__dot">·</i>');
  }
  function sheetHTML(r, servings, _qtyText, servControl) {
    var m = model(r, servings);
    if (!m) return '';
    var sample = r.id === "tteokguk";
    var steps = m.steps.map(function (s, i) {
      return '<li class="rc__st"><span class="rc__n">' + (i + 1) + '.</span>' +
        '<p class="rc__t">' + ('<span class="rc__steptext">' + textHTML(s.t) + '</span>') + '</p></li>';
    }).join('');
    var l = layout(m), points = rankPoints(r);
    function sampleRows(items, groups) {
      var rows;
      if (sample) {
        var used = Object.create(null);
        rows = groups.map(function(ids){return ids.map(function(i){used[i]=true;return items[i];}).filter(Boolean);}).filter(function(row){return row.length;});
        items.forEach(function(it,i){if(!used[i])rows.push([it]);});
      } else {
        // 한 행에 작은 재료 둘까지. 긴 이름이나 분량을 잘라내지 않는다.
        rows = [];
        function size(it) {return (it.n + ' ' +(compactQty(it)||it.num+it.unit)+(it.note?'('+it.note+')':'')).length;}
        for(var i=0;i<items.length;i++) {
          var a=items[i],b=items[i+1];
          if(b && size(a)<=8 && size(b)<=8 && size(a)+size(b)<=15){rows.push([a,b]);i++;}
          else rows.push([a]);
        }
      }
      return rows.map(function(row){return '<span class="rc__row">'+compactLineHTML(row)+'</span>';}).join('');
    }
    var sec = '<div class="rc__sec rc__ingredients">' +
      (servControl ? '<div class="rc__lab--servings rc__servrow">' + servControl + '</div>' : '') +
      '<div class="rc__cols">' +
        '<div class="rc__col"><h3 class="rc__lab">재료</h3><p class="rc__line">' + (sampleRows(l.ing, [[0],[1],[2,3],[4],[5,6]]) || '<span class="rc__empty">없음</span>') + '</p></div>' +
        '<div class="rc__col"><h3 class="rc__lab">양념</h3><p class="rc__line">' + (sampleRows(l.sauce, [[0],[1],[2,3],[4,5]]) || '<span class="rc__empty">없음</span>') + '</p></div>' +
      '</div>' +
      (l.optional.length ? '<div class="rc__optional"><span class="rc__optlabel">선택</span><p class="rc__line">' + compactLineHTML(l.optional) + '</p></div>' : '') +
      '</div>';
    if (m.steps.length) sec += '<div class="rc__sec"><h3 class="rc__lab">조리 순서</h3><ol class="rc__steps">' + steps + '</ol></div>';
    if (points.length) sec += '<div class="rc__pointbox"><h3>3합포인트</h3><ul>' + points.map(function(t){return '<li>'+textHTML(t)+'</li>';}).join('') + '</ul></div>';
    sec += '<p class="rc__measure">종이컵 1컵=180ml · 1T=15ml · 1t=5ml</p>';
    return '<section class="tc3 rc rc--master rc--compact" id="secCard" aria-label="한 장 레시피">' +
      '<div class="rc__head">' +
        '<div class="rc__txt">' +
          '<h2 class="rc__title"><span class="rc__brand">삼둥3합</span><i>·</i><em>' + esc(m.title) + '</em></h2>' +
          '<p class="rc__sub">' + esc(m.sub) + '</p>' +
        '</div>' +
        (m.photo ? '<span class="rc__ph"><img src="' + esc(m.photo) + '" alt="" loading="lazy" decoding="async"></span>' : '') +
      '</div>' +
      '<div class="rc__card">' + sec + '</div>' +
      '<p class="rc__foot">삼둥3합 한 장 레시피</p>' +
    '</section>';
  }

  window.S3CH = {
    INK: INK, RED: RED, ORANGE: ORANGE, NOTE: NOTE, NOTE_HEX: NOTE,
    esc: esc, scaleQty: scaleQty, verifiedQty: verifiedQty, textHTML: textHTML, model: model, powers: powers, sheetHTML: sheetHTML, compactQty: compactQty, layout: layout, rankPoints: rankPoints
  };
})();
